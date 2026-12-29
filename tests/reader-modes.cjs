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
const prefsLink = {}, listeners = {}, clipboard = {};
const urls = new Map(), downloads = [];
const doc = {
  getElementById: el,
  querySelector: selector => selector === 'a[href="#prefs"]' ? prefsLink : null,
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
vm.runInContext(html.split('<script>')[1].split('</script>')[0], context);
function visit(key) { tag.hash = '#' + key; listeners.hashchange(); }
function choose(id, value) { el(id).value = value; el(id).onchange(); }
function jumpToPrefs(hash) {
  el('prefs').scrolled = false;
  prefsLink.onclick({ preventDefault() {} });
  assert.equal(tag.hash, hash);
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
  assert.equal(el('format').value, 'short');
  assert.equal(el('question').value, read('AI-Setup-Trial.txt'));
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
    if (key === 'go') break;
    jumpToPrefs('#' + key);
    const work = ['workbuddy', 'project'].includes(key);
    if (work) assert.equal(el('entry').value, el(key === 'project' ? 'projectZip' : 'download').href);
    if (key === 'codex') assert.match(el('entry').value, /项目目录不可写.*不改全局配置/);
    for (const format of ['short', 'full', 'current']) {
      choose('format', format);
      for (let i = 0; i < 4; i++) {
        el('example').selectedIndex = i;
        el('example').onchange();
        const question = el('example').value, text = el('question').value;
        assert(question && text.endsWith(question));
        seen.add(question);
        if (format === 'current') {
          noTrialFile();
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
  assert.equal(tag.hash, '#qianwen');
  assert.equal(el('mode').selectedIndex, 0);
  assert(!el('prefs').hidden && !el('result').hidden && el('goHelp').hidden);
  assert(el('question').value.includes(el('full').value));
  visit('go');
  jumpToPrefs('#qianwen');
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
  assert(el('notice').textContent.includes(written.slice(0, 12)));
  assert(el('notice').textContent.includes(String(Array.from(written).length)));
  choose('format', 'short');
  await el('copyQuestion').onclick();
  assert.equal(written, el('question').value);
  assert(el('notice').textContent.includes(el('example').value.slice(0, 12)));
  for (const id of ['04', '07']) {
    choose('issue', id);
    assert.equal(el('notice').textContent, '');
    await el('send').onclick();
    const rule = boxes.find(box => box.value === id).nextElementSibling.querySelector('span').textContent;
    assert.equal(written.split('\n').slice(1).join('\n'), id + ' ' + rule);
    assert(el('notice').textContent.includes('偏好 ' + id + '（'));
    assert.equal(written, el('preview').value);
    await checkFile('savePrefs', 'AI-Setup-Preferences.txt', written);
  }
  boxes[3].checked = true;
  el('pick').onchange({ target: boxes[3] });
  await el('send').onclick();
  assert.match(el('notice').textContent, /偏好 04、07/);
  el('clear').onclick();
  assert(el('send').disabled && el('savePrefs').disabled);
  assert.equal(el('preview').value, '');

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
(async () => {
  await testModes();
  testGo();
  await testCopy();
})().catch(e => { console.error(e); process.exitCode = 1; });
