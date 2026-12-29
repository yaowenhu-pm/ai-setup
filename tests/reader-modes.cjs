// Exercise the actual built script with small DOM fixtures. Real browser checks
// separately cover the clipboard, browser navigation and narrow screens.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('dist/AI-Setup.html', 'utf8');
const fields = new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(([, id]) => [
  id, { value: '', selectedIndex: 0, classList: { toggle() {} }, scrollIntoView() {} },
]));
const el = id => fields.get(id);
const listeners = {};
const tag = { hash: '#go' };
let share;
const doc = {
  getElementById: el, querySelectorAll: () => [], querySelector: () => ({}),
};
el('full').value = 'Full guide';
el('goPrompt').value = '01 04 07';
el('example').value = 'Question';
el('projectZip').href = 'project.zip';
el('download').href = 'download.zip';
const clipboard = {};
const context = vm.createContext({
  navigator: { clipboard }, setTimeout() {}, clearTimeout() {},
  location: tag, document: doc,
  window: { addEventListener(k, fn) { listeners[k] = fn; } },
  history: { replaceState(_s, _t, url) { share = url; } },
});
vm.runInContext(html.split('<script>')[1].split('</script>')[0], context);
function visit(hash) { tag.hash = hash; listeners.hashchange(); }

// A user previously selected 02 and personal scope, then switched to Go!.
// Do not invite them to write extra personal rules into the three-rule skill.
el('issue').value = '02';
el('scope').selectedIndex = 2;
el('inline').checked = true;
visit('#go');
for (const key of ['prefs', 'result', 'inlineToggle', 'source', 'copyFull']) assert.equal(el(key).hidden, true);
assert.equal(el('goHelp').hidden, false);
assert.equal(el('entry').value, '01 04 07');
assert.equal(el('question').value, 'Question');
el('switchChat').onclick();
listeners.hashchange();
assert.equal(tag.hash, '#prefs');
assert.equal(el('mode').selectedIndex, 0);
assert.equal(el('prefs').hidden, false);
assert.equal(el('result').hidden, false);
assert.equal(el('goHelp').hidden, true);
assert.match(el('question').value, /Full guide[\s\S]+Question$/);
assert.doesNotMatch(el('question').value, /https:/);
el('inline').checked = false;
el('inline').onchange();
assert.match(el('question').value, /github\.com\/yaowenhu-pm\/ai-setup\/blob\/v[\d.]+\/START.md\nQuestion$/);
for (const key of ['chatgpt', 'codex', 'workbuddy', 'project', 'qianwen', 'go']) {
  // A matching element ID made mobile browsers skip the instructions.
  assert(!fields.has(key), 'Route collides with an element ID: ' + key);
  visit('#' + key);
  el('platform').onchange();
  assert.equal(share, '#' + key);
  if (key === 'project' || key === 'workbuddy') {
    assert.equal(el('entry').value, key === 'project' ? 'project.zip' : 'download.zip');
    assert.equal(el('projectZip').hidden, key !== 'project');
    assert.equal(el('download').hidden, key === 'project');
  } else if (key === 'codex') assert.equal(el('question').value, '$ai-setup\nQuestion');
  else if (key === 'chatgpt') assert.match(el('question').value, /raw\.githubusercontent\.com/);
}
console.log('Verified platform links, skill scope, trial and text fallback.');

// New tab: a resolved write once left the previous text in the paste target.
// Acknowledge only what was attempted. Never inspect the user's clipboard.
async function testCopy() {
  assert.doesNotMatch(html, /clipboard\s*\.\s*read|复制成功/);
  let written;
  clipboard.writeText = async v => { written = v; };
  visit('#chatgpt');
  await context.copy('entry');
  assert.equal(written, el('entry').value);
  assert(el('notice').textContent.includes(written.slice(0, 12)));
  assert(el('notice').textContent.includes(String(Array.from(written).length)));
  clipboard.writeText = async () => { throw new Error('denied'); };
  let selected;
  Object.assign(el('full'), { focus() {}, select() {}, setSelectionRange(a, b) { selected = [a, b]; } });
  doc.execCommand = () => false;
  await context.copy('full');
  assert.deepEqual(selected, [0, el('full').value.length]);
  assert.equal(el('source').open, true);
  assert.match(el('notice').textContent, /原文已选中/);
  console.log('Verified copy cross-check and manual fallback.');
}
testCopy().catch(e => { console.error(e); process.exitCode = 1; });
