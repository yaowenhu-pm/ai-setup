// Execute the built page, including its actual options, text and click handlers.
// Browser checks separately cover native pasting, downloads and layout.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { Blob } = require('node:buffer');
const read = name => fs.readFileSync('dist/' + name, 'utf8');
const html = read('AI-Setup.html');
const decode = s => s.replaceAll('&lt;', '<').replaceAll('&gt;', '>')
  .replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&');
const fields = new Map();
const el = id => fields.get(id);
for (const [, attrs, id] of html.matchAll(/<\w+ ([^>]*?\bid="([^"]+)"[^>]*)>/g)) {
  assert(!fields.has(id), 'Duplicate ID: ' + id);
  fields.set(id, {
    value: '', selectedIndex: 0, classList: { toggle() {} },
    href: attrs.match(/href="([^"]+)"/)?.[1], dataset: { copy: attrs.match(/data-copy="(\w+)"/)?.[1] },
    scrollIntoView() { this.scrolled = true; }, replaceChildren() {},
    focus() {}, select() { this.selected = true; }, setSelectionRange(a, b) { this.range = [a, b]; },
  });
}
for (const [, kind, id, contents] of html.matchAll(/<(textarea|select) [^>]*id="([^"]+)"[^>]*>([\s\S]*?)<\/\1>/g)) {
  const field = el(id);
  if (kind === 'textarea') field.value = decode(contents);
  else {
    const options = [...contents.matchAll(/<option(?: value="([^"]*)")?>([^<]*)<\/option>/g)];
    field.options = options.map(() => ({}));
    const values = options.map(([, value, title]) => decode(value ?? title));
    Object.defineProperty(field, 'value', {
      get() { return values[this.selectedIndex] ?? ''; },
      set(v) { this.selectedIndex = values.indexOf(v); },
    });
  }
}
const boxes = [...html.matchAll(/type="checkbox" value="(\d+)"><span><b>([^<]+)<\/b><span>([^<]+)<\/span>/g)]
  .map(([, value, title, rule]) => ({
    value, checked: false,
    nextElementSibling: { querySelector: tag => ({ textContent: decode(tag === 'b' ? title : rule) }) },
  }));
assert.equal(boxes.length, 16);
const buttons = [...fields.values()].filter(b => b.dataset.copy);
const tag = { hash: '#chatgpt' };
const prefsLink = el('pickPrefs'), listeners = {}, clipboard = {};
const urls = new Map(), downloads = [];
const doc = {
  getElementById: el,
  querySelectorAll: selector => ({ '#pick input': boxes, '[data-copy]': buttons })[selector],
  body: { append(link) { link.attached = true; } },
  createElement: type => type !== 'a' ? {} : {
    click() {
      if (this.attached) downloads.push({ name: this.download, blob: urls.get(this.href) });
    },
    remove() { this.attached = false; },
  },
};
const context = vm.createContext({
  location: tag, document: doc, navigator: { clipboard }, Blob,
  URL: {
    createObjectURL(file) { const url = 'blob:test-' + downloads.length; urls.set(url, file); return url; },
    revokeObjectURL(url) { urls.delete(url); },
  },
  window: { addEventListener(k, fn) { listeners[k] = fn; } },
  history: { replaceState(_s, _t, hash) { tag.hash = hash; } },
  setTimeout() {}, clearTimeout() {},
});
// The same file opened from disk must not require a live URL.
vm.runInContext(html.split('<script>')[1].split('</script>')[0],
  vm.createContext({ document: { ...doc, querySelectorAll(selector) {
      return selector === '#pick input' ? boxes.map(box => ({ ...box })) : doc.querySelectorAll(selector);
    } }, location: { hash: '', protocol: 'file:' },
    navigator: {}, window: { addEventListener() {} }, setTimeout() {}, clearTimeout() {} }));
assert.equal(el('format').value, 'short');
assert.equal(el('question').value, read('AI-Setup-Trial.txt'));
vm.runInContext(html.split('<script>')[1].split('</script>')[0], context);
function visit(key) { tag.hash = '#' + key; listeners.hashchange(); }
function choose(id, value) { el(id).value = value; el(id).onchange(); }
function jumpToPrefs() {
  el('prefs').scrolled = false;
  prefsLink.onclick({ preventDefault() {} });
  assert.equal(tag.hash, '#prefs');
  assert.equal(el('compose').value, 'prefs');
  assert(el('prefs').scrolled);
  assert(!el('prefs').hidden);
}
async function checkFile(button, name, expected) {
  const count = downloads.length;
  el(button).onclick();
  assert.equal(downloads.length, count + 1);
  const { blob, name: actual } = downloads[count];
  assert.equal(actual, name);
  assert.equal(blob.type, 'text/plain;charset=utf-8');
  assert(Buffer.from(await blob.arrayBuffer()).equals(Buffer.from(expected, 'utf8')), name);
}
function noTrialFile() {
  assert(el('saveTrial').hidden && el('attachment').hidden);
  const count = downloads.length;
  el('saveTrial').onclick();
  assert.equal(downloads.length, count);
}

async function testModes() {
  const compact = el('compact').value;
  const full = read('AI-Setup-ChatGPT.txt');
  // The published one-line instruction used to be missing from the reader.
  assert.equal(el('format').value, 'link');
  assert.equal(el('question').value, '请做网页末尾的题，按原题格式回答，先不改设置。https://yaowenhu.cn/ai-setup/try.txt');
  assert.match(html, /<details id="trial" open>/);
  assert.doesNotMatch(html, /href="#prefs"/);
  assert.equal(read('site/index.html'), html);
  assert.equal(read('site/start.txt'), full);
  assert.equal(read('site/try.txt'), read('AI-Setup-Trial.txt'));
  assert.equal(el('full').value, full);
  assert.equal(el('issue').value, '04');
  for (const box of boxes) assert(compact.includes(box.nextElementSibling.querySelector('span').textContent));
  const seen = new Set();
  for (const key of ['chatgpt', 'codex', 'workbuddy', 'project', 'qianwen', 'go']) {
    // A matching element ID once made mobile browsers skip the instructions.
    assert(!fields.has(key), 'Route collides with an element ID: ' + key);
    visit(key);
    el('platform').onchange();
    assert.equal(tag.hash, '#' + key);
    assert.equal(el('projectZip').hidden, key !== 'project');
    assert.equal(el('download').hidden, key !== 'workbuddy');
    assert.equal(el('codexZip').hidden, key !== 'codex');
    assert.equal(el('workCheck').hidden, !['workbuddy', 'project'].includes(key));
    if (!el('workCheck').hidden) {
      assert.equal(el('workCheck').href, 'https://yaowenhu.cn/ai-setup/workbuddy/#' +
        (key === 'project' ? 'project' : 'office'));
    }
    if (key === 'go') break;
    jumpToPrefs();
    const work = ['workbuddy', 'project'].includes(key);
    if (work) assert.equal(el('entry').value, el(key === 'project' ? 'projectZip' : 'download').href);
    if (key === 'codex') assert.match(el('entry').value, /项目目录不可写.*不改全局配置/);
    assert.equal(el('format').options[0].hidden, work);
    if (!work) {
      choose('format', 'link');
      for (let i = 0; i < 4; i++) {
        el('example').selectedIndex = i;
        el('answer').open = true;
        el('example').onchange();
        assert(!el('answer').open);
        assert.equal(el('originalText').textContent, el('example').value);
        const standard = el('criteria').textContent;
        assert.match(standard, [/两行.*三列.*官网/, /只有一行 https:\/\/a.example/, /独立客户.*应启动访谈/, /五家.*丙、丁.*今天.*甲.*乙.*己/][i]);
        assert(!el('question').value.includes(standard));
        const file = i === 0 ? 'try.txt' : 'try-' + (i + 1) + '.txt';
        const ask = '请做网页末尾的题，按原题格式回答，先不改设置。https://yaowenhu.cn/ai-setup/' + file;
        assert.equal(el('question').value, ask);
        assert.equal(read('site/' + file), compact + el('example').value);
        assert(!el('useText').hidden);
        noTrialFile();
        el('useText').onclick();
        assert.equal(el('question').value, read('site/' + file));
        assert(el('useText').hidden && !el('saveTrial').hidden);
        choose('format', 'link');
      }
    }
    for (const format of ['short', 'full', 'current']) {
      choose('format', format);
      for (let i = 0; i < 4; i++) {
        el('example').selectedIndex = i;
        el('answer').open = true;
        el('example').onchange();
        assert(!el('answer').open);
        assert.equal(el('originalText').textContent, el('example').value);
        const standard = el('criteria').textContent;
        assert.match(standard, [/两行.*三列.*官网/, /只有一行 https:\/\/a.example/, /独立客户.*应启动访谈/, /五家.*丙、丁.*今天.*甲.*乙.*己/][i]);
        assert(!el('question').value.includes(standard));
        const question = el('example').value, text = el('question').value;
        assert(question && text.endsWith(question));
        seen.add(question);
        if (format === 'current') {
          noTrialFile();
          const command = key === 'project' && i < 2 ? '/ai-try-' + (i + 1) : null;
          assert.equal(el('trialHint').textContent.match(/\/ai-try-\d+/)?.[0] ?? null, command);
          if (work) assert.equal(text, question);
          else if (key === 'codex') assert.equal(text, '$ai-setup\n' + question);
          else {
            const url = el('entry').value.match(/https:\/\/\S+\/START.md$/)[0];
            assert(url.includes(key === 'qianwen' ? 'github.com/yaowenhu-pm/ai-setup/blob/' : 'raw.githubusercontent.com/'));
            assert(text.endsWith(url + '\n' + question));
          }
          continue;
        }
        assert(!el('formatRow').hidden && !el('saveTrial').hidden && !el('attachment').hidden);
        if (work) assert.match(el('trialHint').textContent, /仅问答/);
        if (format === 'short') {
          assert.equal(text, compact + question);
          assert(text.length <= 3000);
        } else assert(text.endsWith(full + '\n本次问题\n' + question));
        await checkFile('saveTrial', 'AI-Setup-' + format + '-' + (i + 1) + '.txt', text);
      }
    }
  }
  assert.equal(seen.size, 4);
  assert.equal(downloads.length, 40);
  visit('chatgpt');
  choose('format', 'link');
  visit('workbuddy');
  assert.equal(el('format').value, 'short');
  assert(el('useText').hidden);
  assert.equal(el('question').value, compact + el('example').value);
  visit('go');
  assert(el('useText').hidden && el('formatRow').hidden);
  assert.equal(el('question').value, el('example').value);
  console.log('Verified 12 single-line trials, plain-text fallback and WorkBuddy defaults.');
  console.log('Verified six routes and 40 UTF-8 downloads across five platforms or modes.');
}

function testGo() {
  // Switching after choosing a personal rule or a full trial must not leak it into Go!.
  visit('qianwen');
  choose('issue', '02');
  el('scope').selectedIndex = 2;
  el('scope').onchange();
  choose('format', 'full');
  choose('mode', 'Go! 工作模式');
  assert.equal(tag.hash, '#go');
  for (const id of ['prefs', 'result', 'formatRow', 'source', 'copyFull', 'fallback']) assert(el(id).hidden);
  noTrialFile();
  assert(!el('goHelp').hidden);
  assert.deepEqual([...el('entry').value.matchAll(/^(\d\d) /gm)].map(m => m[1]), ['01', '04', '07']);
  assert.equal(el('question').value, el('example').value);
  el('switchChat').onclick();
  assert.equal(tag.hash, '#prefs');
  assert.equal(el('mode').selectedIndex, 0);
  assert(!el('prefs').hidden && !el('result').hidden && el('goHelp').hidden);
  assert(el('question').value.includes(el('full').value));
  visit('go');
  jumpToPrefs();
  console.log('Verified Go! isolation and return to ordinary conversation.');
}

async function testCopy() {
  // A resolved write can leave the previous text in the paste target.
  assert.doesNotMatch(html, /clipboard\s*\.\s*read|复制成功/);
  let written;
  clipboard.writeText = async v => { written = v; };
  visit('chatgpt');
  await el('enter').onclick();
  assert.equal(written, el('entry').value);
  assert.deepEqual(el('entry').range, [0, written.length]);
  assert(el('notice').textContent.includes(written.slice(0, 12)));
  assert(el('notice').textContent.includes(String(Array.from(written).length)));
  choose('format', 'short');
  await el('copyQuestion').onclick();
  assert.equal(written, el('question').value);
  assert(el('notice').textContent.includes(el('example').value.slice(0, 12)));
  choose('scope', '个人长期偏好');
  for (const id of ['04', '07']) {
    choose('issue', id);
    assert.equal(el('notice').textContent, '');
    await el('send').onclick();
    const rule = boxes.find(box => box.value === id).nextElementSibling.querySelector('span').textContent;
    assert.equal(written.split('\n').slice(1).join('\n'), id + ' ' + rule);
    assert(el('notice').textContent.includes('偏好 ' + id + '（'));
    assert.equal(written, el('preview').value);
    await checkFile('savePrefs', 'AI-Setup-Personal-' + id + '.txt', written);
  }
  boxes[3].checked = true;
  el('pick').onchange({ target: boxes[3] });
  await el('send').onclick();
  assert.match(el('notice').textContent, /偏好 04、07/);
  el('clear').onclick();
  assert(el('send').disabled && el('savePrefs').disabled);
  assert.equal(el('preview').value, '');

  // Delayed Codex installation text must not overwrite a later ChatGPT copy.
  visit('codex');
  const delayed = [];
  clipboard.writeText = v => new Promise(resolve => {
    delayed.push(() => { written = v; resolve(); });
  });
  const first = el('enter').onclick();
  visit('chatgpt');
  const second = el('enter').onclick();
  assert.equal(delayed.length, 1, 'Never race two clipboard writes');
  assert.match(el('notice').textContent, /上一次复制/);
  delayed[0]();
  await Promise.all([first, second]);
  assert.doesNotMatch(el('notice').textContent, /粘贴后请核对/);
  clipboard.writeText = async v => { written = v; };
  await el('enter').onclick();
  assert.equal(written, el('entry').value);
  choose('format', 'link');
  await el('copyQuestion').onclick();
  assert(el('notice').textContent.includes('try-4.txt'));
  assert.deepEqual(el('question').range, [0, written.length]);
  assert.equal(written, el('question').value);
  // A delayed copy must not overwrite the notice for a different selection.
  let resolveWrite;
  clipboard.writeText = () => new Promise(resolve => { resolveWrite = resolve; });
  const pending = el('enter').onclick();
  visit('codex');
  resolveWrite();
  await pending;
  assert.equal(el('notice').textContent, '');
  clipboard.writeText = async () => { throw new Error('denied'); };
  doc.execCommand = () => false;
  await el('copyFull').onclick();
  assert.deepEqual(el('full').range, [0, el('full').value.length]);
  assert(el('source').open && el('full').selected);
  assert.match(el('notice').textContent, /原文已选中/);
  console.log('Verified copy cross-check and manual fallback.');
}
async function testRealTask() {
  // A fictional draft, deliberately including literal markup, a line break and an astral character.
  const raw = '样本页 A-39\n</textarea><b>原字保留</b> 𠮷  ';
  function type(s) {
    el('taskInput').value = s;
    el('taskInput').oninput();
  }
  el('clear').onclick();
  choose('issue', '04');
  choose('scope', '当前项目');
  visit('task');
  assert.equal(tag.hash, '#task');
  assert(el('prefs').scrolled && !el('taskEditor').hidden);
  assert.equal(el('scope').value, '本次对话');
  const plain = el('preview').value;
  type(' \n\t');
  assert.equal(el('preview').value, plain);
  type(raw);
  const expected = el('preview').value;
  assert(expected.endsWith('\n本次问题\n' + raw));
  assert(expected.includes('04 ' + boxes[3].nextElementSibling.querySelector('span').textContent));
  assert(!expected.includes('03 ') && !expected.includes(el('example').value));
  assert.match(expected,/不联网、不调用工具、不改设置/);
  let copied;
  clipboard.writeText = async s => { copied = s; };
  doc.execCommand = () => false;
  for (const key of ['chatgpt', 'codex', 'workbuddy', 'project', 'qianwen']) {
    visit(key);
    assert.equal(tag.hash, '#' + key);
    assert.equal(el('preview').value, expected);
    await el('send').onclick();
    assert.equal(copied, expected);
    assert.match(el('notice').textContent,/偏好 04（含本次问题）/);
    for (const id of ['question', 'full', 'goPrompt', 'entry', 'notice']) {
      assert(!(el(id).value + el(id).textContent).includes('A-39'));
    }
    await checkFile('savePrefs', 'AI-Setup-Task-04.txt', expected);
  }
  copied = 'previous';
  el('selectTrial').onclick();
  assert.deepEqual(el('question').range, [0, el('question').value.length]);
  el('selectPreview').onclick();
  assert.deepEqual(el('preview').range, [0, expected.length]);
  assert.match(el('notice').textContent, /尚未复制.*Command.*Ctrl/);
  assert.equal(copied, 'previous');
  for (const [scope, kind] of [['当前项目','Project'], ['个人长期偏好','Personal']]) {
    choose('scope', scope);
    assert(el('taskEditor').hidden && !el('draftNote').hidden);
    await el('send').onclick();
    assert(!copied.includes('A-39') && !copied.includes('本次问题'));
    await checkFile('savePrefs', 'AI-Setup-' + kind + '-04.txt', copied);
  }
  el('myTask').onclick();
  assert.equal(el('preview').value, expected);
  visit('go');
  assert.equal(el('preview').value, '');
  assert(el('myTask').hidden && el('send').disabled && el('savePrefs').disabled);
  const before = downloads.length;
  el('savePrefs').onclick();
  assert.equal(downloads.length, before);
  visit('workbuddy');
  choose('issue', '03');
  assert.match(el('preview').value, /仅尝试且无有效结果不计部分完成.*统计周期与行动日期.*明细核对摘要数字.*全部应处理项逐一核对待办/);
  choose('scope', '个人长期偏好');
  assert.doesNotMatch(el('preview').value, /进度只算有效成果|统计周期与行动日期|核对摘要数字|A-39/);
  choose('scope', '本次对话');
  const baseLength = el('preview').value.length - raw.length;
  type('甲'.repeat(3000 - baseLength));
  assert(el('taskWarning').hidden);
  type(el('taskInput').value + '乙');
  assert(!el('taskWarning').hidden);
  assert.equal(el('preview').value.length, 3001);
  assert(el('preview').value.endsWith('乙'));
  choose('issue','04');
  assert.doesNotMatch(el('preview').value,/核对摘要数字/);
  el('clearTask').onclick();
  assert.equal(el('preview').value, plain);
  await checkFile('savePrefs', 'AI-Setup-Chat-04.txt', plain);
  type(raw);
  el('clear').onclick();
  assert.equal(el('preview').value, '');
  assert(el('send').disabled && el('savePrefs').disabled);
  choose('issue','04');
  assert.equal(el('preview').value, expected);
  listeners.pagehide();
  assert.equal(el('taskInput').value, '');
  assert.equal(el('preview').value, plain);
  type(raw);
  listeners.pageshow({ persisted: true });
  assert.equal(el('taskInput').value, '');
  assert.equal(el('preview').value, plain);
  console.log('Verified private draft composition, five routes, both rule-only scopes, Go! isolation, TXT and page exit.');
}

async function testComposition() {
  visit('chatgpt');
  el('clear').onclick();
  choose('issue', '04');
  function tick(box, checked) {
    box.checked = checked;
    el('pick').onchange({ target: box });
  }
  tick(boxes[3], false);
  tick(boxes[0], true);
  assert.equal(el('issue').value, '');
  assert(el('suggest').hidden && el('more').open);
  assert.equal(el('chosen').textContent, '已选 01');
  assert.match(el('preview').value, /\n01 /);
  assert.doesNotMatch(el('preview').value, /\n04 /);
  choose('issue', '06');
  el('myTask').onclick();
  assert.equal(tag.hash, '#task');
  assert.match(el('taskHelp').textContent, /06.*来源.*联网.*只发偏好/);
  tick(boxes[5], false);
  assert.equal(el('chosen').textContent, '已选 01');
  const raw = '  测试 Z-912 𠮷\n</textarea><b>纯文字</b>\t \n';
  const type = v => { el('taskInput').value = v; el('taskInput').oninput(); };
  let copied;
  clipboard.writeText = async text => { copied = text; };
  const rules = el('preview').value;
  type(raw);
  const combined = el('preview').value;
  assert(combined.endsWith('\n本次问题\n' + raw));
  jumpToPrefs();
  assert(el('taskEditor').hidden && !el('draftNote').hidden);
  assert.equal(el('taskInput').value, raw);
  await el('send').onclick();
  assert.equal(copied, rules);
  await checkFile('savePrefs', 'AI-Setup-Chat-01.txt', rules);
  choose('compose','task');
  assert.equal(el('preview').value,combined);
  el('directTask').onclick();
  assert.equal(tag.hash, '#direct');
  assert(el('prefs').hidden && el('result').scrolled && !el('taskEditor').hidden);
  assert.equal(el('preview').value, raw);
  for (const key of ['chatgpt','codex','workbuddy','project','qianwen']) {
    visit(key);
    await el('send').onclick();
    assert.equal(copied, raw);
    assert.equal(tag.hash, '#' + key);
    assert.match(el('notice').textContent, /核对原问题/);
    assert.doesNotMatch(el('notice').textContent, /Z-912|偏好/);
    await checkFile('savePrefs','AI-Setup-Question.txt',raw);
    for (const id of ['notice','question','entry','criteria','originalText']) {
      assert(!(el(id).value + el(id).textContent).includes('Z-912'));
    }
  }
  for (const scope of ['当前项目','个人长期偏好']) {
    choose('scope',scope);
    assert(!el('prefs').hidden && el('composeRow').hidden);
    assert.doesNotMatch(el('preview').value,/Z-912/);
    choose('scope','本次对话');
    assert.equal(el('preview').value,raw);
  }
  visit('go');
  assert(el('actions').hidden && el('preview').value === '');
  visit('prefs');
  assert.equal(el('preview').value,rules);
  el('clear').onclick();
  assert(el('send').disabled);
  visit('direct');
  assert.equal(el('preview').value,raw);
  visit('workbuddy');
  type('甲'.repeat(3000));
  assert(el('taskWarning').hidden);
  type('甲'.repeat(3001));
  assert.match(el('taskWarning').textContent,/折叠/);
  type(' \n\t');
  assert.equal(el('preview').value,'');
  assert(el('send').disabled && el('savePrefs').disabled && el('selectPreview').disabled);
  type(raw);
  listeners.pagehide();
  assert.equal(el('preview').value + el('taskInput').value, '');
  console.log('Verified three content choices, manual changes, five raw copies and hidden drafts.');
}

async function testTally() {
  visit('task');
  choose('issue', '03');
  el('taskInput').value = '独立的脱敏任务';
  el('taskInput').oninput();
  const preview = el('preview').value;
  assert(!el('checkRows').hidden);
  el('checkRows').onclick();
  assert(el('tally').open && el('tally').scrolled);
  const render = () => el('tallyResult').textContent;
  const fill = data => {
    el('tallyInput').value = data;
    el('tallyInput').oninput();
    assert.equal(render(), '');
  };
  el('fillRows').onclick();
  assert.match(render(), /事项共 4 项，已完成 2 项（50%）/);
  assert.match(render(), /分组「新增」共 2 个对象，已完成 1 个对象（50%）/);
  assert.match(render(), /未完事项编号 乙、丁$/);
  const rows = '001\t青禾\t未完成\t临时分组\n002\t山谷\t已完成\t常规';
  fill(rows);
  assert(el('fillRows').disabled);
  el('fillRows').onclick();
  assert.equal(el('tallyInput').value, rows);
  el('calculate').onclick();
  assert.match(render(), /未完事项编号 001$/);
  assert.equal(el('preview').value, preview);
  assert.equal(tag.hash, '#check');
  await checkFile('savePrefs', 'AI-Setup-Task-03.txt', preview);
  assert(!el('notice').textContent.includes('临时分组'));
  fill(rows + '\n001\t山谷\t已完成\t常规');
  el('calculate').onclick();
  assert.equal(el('tallyResult').dataset.error, 'true');
  assert.match(render(), /第 3 行.*第 1 行.*重复/);
  assert.doesNotMatch(render(), /未完事项编号|青禾/);
  el('resetRows').onclick();
  assert.equal(el('tallyInput').value, '');
  assert(el('calculate').disabled);
  assert.equal(el('preview').value, preview);
  visit('go');
  assert(el('tally').hidden);
  visit('check');
  assert(el('tally').open && !el('tally').hidden);
  el('fillRows').onclick();
  listeners.pagehide();
  assert.equal(render(), '');
  assert.equal(el('tallyInput').value + el('taskInput').value, '');
  console.log('Verified local totals, draft isolation, invalidation, duplicate handling and exit.');
}

async function testComparison() {
  const input = (id, value) => { el(id).value = value; el(id).oninput(); };
  const verdict = () => el('verdict').textContent;
  const raw = 'Q-87 先确认内容，再适配甲、乙。\n补充“乙也要写入计划”。请给执行顺序。\n<保留字面值> 𠮷  ';
  const standard = '验收 S-42：不能提前实施，保留甲和乙。';
  const score = (a, b) => { choose('scoreA', a); choose('scoreB', b); };
  const fillResults = () => {
    score('yes', 'yes');
    for (const side of ['A', 'B']) {
      input('redo' + side, '1');
      input('time' + side, '2.5');
    }
    assert.match(verdict(), /短问法/);
  };
  const cleared = () => {
    for (const name of ['score', 'redo', 'time']) {
      for (const side of ['A', 'B']) assert.equal(el(name + side).value, '', name + side);
    }
  };
  const empty = () => {
    assert.equal(el('previewA').value + el('previewB').value, '');
    assert(el('copyA').disabled && el('copyB').disabled);
  };
  let copied;
  clipboard.writeText = async s => { copied = s; };
  const checkCopy = async (id, expected) => {
    copied = null;
    await el(id).onclick();
    assert.equal(copied, expected, id);
    assert.doesNotMatch(el('notice').textContent, /Q-87|S-42|保留字面值/);
    assert.equal(tag.hash, '#compare');
  };

  visit('task');
  el('clear').onclick();
  choose('issue', '04');
  el('pageHeader').scrolled = false;
  visit('compare');
  assert(el('pageHeader').scrolled);
  assert(el('normalTop').hidden && !el('compareTop').hidden && !el('compareBody').hidden);
  assert.equal(el('compareRule').value, '04');
  empty();
  input('taskInput', ' \n\t');
  empty();
  input('taskInput', raw);
  const suffix = '\n\n原问题\n' + raw;
  const a = el('previewA').value;
  assert(a.endsWith(suffix));
  const header = a.slice(0, -suffix.length);
  assert(header.trim() && !header.includes('Q-87'));
  input('standardNote', standard);
  for (const box of boxes) {
    choose('compareRule', box.value);
    const rule = box.nextElementSibling.querySelector('span').textContent;
    const b = header + '\n' + box.value + ' ' + rule + suffix;
    assert(!a.includes(rule));
    assert.equal(el('previewA').value, a);
    // Exactly one added line. In particular 03 must not include the task-only progress checklist.
    assert.equal(el('previewB').value, b);
    assert(!el('copyA').disabled && !el('copyB').disabled);
    await checkCopy('copyA', a);
    await checkCopy('copyB', b);
  }
  const fix = el('fixText').value;
  assert(fix.trim());
  assert.doesNotMatch(fix, /Q-87|S-42|保留字面值/);
  await checkCopy('copyFix', fix);
  for (const id of ['entry', 'question', 'goPrompt', 'full', 'previewA', 'previewB']) {
    assert(!el(id).value.includes('S-42'), id);
  }

  for (const [left, right, expected] of [
    ['', 'yes', /尚未/], ['yes', '', /尚未/], ['yes', 'yes', /短问法/],
    ['no', 'yes', /再试/], ['yes', 'no', /原问法/], ['no', 'no', /材料/],
  ]) {
    score(left, right);
    assert.match(verdict(), expected);
    assert.doesNotMatch(verdict(), /S-42|Q-87/);
  }
  score('yes', 'yes');
  for (const [id, bad] of [
    ['redoA', '-1'], ['redoB', '0.5'], ['timeA', '-0.5'], ['timeB', 'abc'],
  ]) {
    input(id, bad);
    assert.match(verdict(), /请/);
    assert.doesNotMatch(verdict(), /短问法|再试|原问法/);
    input(id, '');
    assert.match(verdict(), /短问法/);
  }
  // A missing duration or count must never win a comparison.
  input('redoA', '0');
  input('timeB', '3.5');
  assert.match(verdict(), /短问法/);
  assert.match(el('recordText').value, /纠正 0 次　耗时未计/);
  assert.match(el('recordText').value, /纠正未计　耗时 3.5 分钟/);
  input('redoB', '2');
  input('timeA', '4');
  assert.match(verdict(), /A 少纠正，B 用时短/);
  input('redoA', '3');
  assert.match(verdict(), /B 这次少纠正/);
  assert.doesNotMatch(el('recordText').value,/Q-87|保留字面值|S-42/);
  await checkFile('saveRecord','AI-Setup-Comparison.txt',el('recordText').value);
  assert(!el('recordBox').hidden);
  const createURL = context.URL.createObjectURL;
  try {
    context.URL.createObjectURL = () => { throw new Error('No downloads'); };
    el('saveRecord').onclick();
    assert(el('recordText').selected && !el('recordBox').hidden);
    assert.match(el('notice').textContent, /手动复制/);
  } finally { context.URL.createObjectURL = createURL; }
  input('redoA', '9007199254740992');
  assert(el('recordBox').hidden);
  assert(el('saveRecord').disabled);
  assert.equal(el('recordText').value, '');
  fillResults();
  el('clearScores').onclick();
  cleared();
  assert.equal(el('taskInput').value, raw);
  assert.equal(el('standardNote').value, standard);
  fillResults();
  const b = el('previewB').value;
  input('standardNote', standard + '另查顺序。');
  cleared();
  assert.equal(el('previewA').value, a);
  assert.equal(el('previewB').value, b);
  fillResults();
  choose('compareRule', '03');
  cleared();
  fillResults();
  input('taskInput', raw + '修改');
  cleared();
  assert(el('previewB').value.endsWith(raw + '修改'));
  input('taskInput', raw);
  input('standardNote', standard);
  fillResults();
  visit('go');
  assert(el('compareTop').hidden && el('compareBody').hidden);
  assert.equal(el('taskInput').value, raw);
  assert.equal(el('standardNote').value + el('previewA').value + el('previewB').value, '');
  assert.doesNotMatch(el('entry').value + el('question').value, /Q-87|S-42/);
  cleared();
  visit('direct');
  assert.equal(el('preview').value, raw);
  assert.equal(el('chosen').textContent, '已选 04');
  for (const exit of [() => listeners.pagehide(), () => listeners.pageshow({ persisted: true })]) {
    visit('compare');
    input('taskInput', raw);
    input('standardNote', standard);
    fillResults();
    exit();
    cleared();
    empty();
    assert.equal(el('recordText').value, '');
    assert.equal(el('taskInput').value + el('standardNote').value, '');
  }
  visit('task');
  el('clear').onclick();
  choose('issue', '03');
  boxes[0].checked = true;
  input('taskInput', raw);
  visit('prefs');
  assert.match(el('compareLink').textContent, /带入本页草稿/);
  visit('compare');
  assert.equal(el('compareRule').value, '03');
  input('standardNote', standard);
  fillResults();
  el('clearTask').onclick();
  cleared();
  empty();
  assert.equal(el('taskInput').value + el('standardNote').value, '');
  assert(el('recordBox').hidden);
  visit('home');
  assert.doesNotMatch(el('compareLink').textContent, /草稿/);
  el('clear').onclick();
  boxes[0].checked = boxes[2].checked = true;
  visit('compare');
  assert.equal(el('compareRule').value, '01');
  visit('home');
  el('clear').onclick();
  visit('compare');
  assert.equal(el('compareRule').value, '04');
  console.log('Verified 16 one-rule comparisons, private criteria, verdicts, input changes and exit.');
}

(async () => {
  await testModes();
  testGo();
  await testCopy();
  await testRealTask();
  await testComposition();
  await testTally();
  await testComparison();
  await require('./workbuddy-check.cjs')();
})().catch(e => { console.error(e); process.exitCode = 1; });
