// Exercise the public trial page without a WorkBuddy account or any network I/O.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const {webcrypto} = require('node:crypto');
const {Blob} = require('node:buffer');
const docs = name => fs.readFileSync(path.join(__dirname, '..', 'docs', name), 'utf8');
const html = docs('workbuddy-check.html');
const script = html.split('<script>')[1].split('</script>')[0];
const input = () => ({value:'', textContent:'', setAttribute(){}});
const fields = Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m => [m[1],input()]));
const cards = [], radios = [input(),input()], hooks = {};
const el = key => fields[key];
let route = 'office', copied = '';
el('trial').content = {cloneNode() {
  const nodes = Object.fromEntries(['span','h2 b','button','blockquote','.criterion','.how','.answer','.source']
    .map(s => [s,input()]));
  const section = {
    querySelector(s){ return nodes[s]; },
    querySelectorAll(s){ assert.equal(s,'select'); return [nodes['.answer'],nodes['.source']]; }
  };
  return {querySelector(s){ assert.equal(s,'section'); return section; },nodes};
}};
el('trials').append = part => cards.push(part.nodes);
const api = vm.createContext({
  document:{
    getElementById:el,
    querySelector(s) {assert.equal(s,'input[name=route]:checked');return {value:route};},
    querySelectorAll(s) {return s==='details'?[]:radios;}
  },
  window:{crypto:webcrypto,addEventListener(name,handler){hooks[name]=handler;},
    getSelection(){return {removeAllRanges(){},selectAllChildren(){}};}},
  navigator:{clipboard:{async writeText(s){copied=s;}}},
  setTimeout(){}, clearTimeout(){}
});
vm.runInContext(script,api);

async function verify() {
  assert.equal(cards.length,2);
  const prompts = [...docs('workbuddy-project.md').matchAll(/^> (.+)$/gm)].map(m=>m[1]);
  assert.equal(prompts.length,2);
  for (const [i, card] of cards.entries()) {
    await card.button.onclick();
    assert.equal(copied,prompts[i]);
    card['.answer'].value='pass';
    card['.answer'].onchange();
  }
  const result = () => el('record').textContent;
  assert.match(result(),/回答全部符合 2\/2，调用来源符合 0\/2/);
  assert.doesNotMatch(result(),/均调用了/);
  for (const card of cards) card['.source'].value='office';
  cards[0]['.source'].onchange();
  assert.match(result(),/请核对是否分别新建/);
  el('separate').checked = true;
  el('separate').onchange();
  assert.match(result(),/均调用了/);
  cards[1]['.source'].value='project';
  cards[1]['.answer'].value='partial';
  cards[1]['.answer'].onchange();
  assert.match(result(),/回答全部符合 1\/2，调用来源符合 1\/2。存在其他来源/);
  await el('copyReport').onclick();
  assert.equal(copied,result());
  assert.ok(!copied.includes('a.example'));
  // Check all combinations. Correct answers alone must never imply a matching source.
  for (const r of ['office','project']) {
    for (const a of ['','office','project','other']) for (const b of ['','office','project','other']) {
      for (const separate of [true,false]) {
        const record=api.receipt(r,['pass','pass'],[a,b],separate,'');
        assert.equal(record.includes('均调用了'),separate && a===r && b===r);
      }
    }
  }
  const tokens = [...html.matchAll(/(?:office|project): '([a-f0-9]{64})'/g)].map(m=>m[1]);
  assert.equal(new Set(tokens).size,2);
  assert.match(api.identify(tokens[0],'project'),/选中了日常办公/);
  assert.match(api.identify(tokens[1],'office'),/选中了本地代码项目/);
  assert.match(api.identify(tokens[1],'project'),/一致/);
  assert.match(api.identify(tokens[0],'office'),/一致/);
  const change = file => {el('archive').files=[file];return el('archive').onchange();};
  // Optionally exercise the exact v1.6.0 release archives, independent of build host.
  if (require.main === module && process.argv[2]) {
    const readFile = name => fs.readFileSync(path.join(process.argv[2],name));
    const office = readFile('ai-setup-workbuddy.zip');
    const project = readFile('AI-Setup-WorkBuddy-Project.zip');
    for (const [r, matching, wrong] of [['office',office,project],['project',project,office]]) {
      route=r;
      radios[0].onchange();
      await change(new Blob([matching]));
      assert.match(result(), /逐字节一致/);
      await change(new Blob([wrong]));
      assert.match(result(), /检查使用场景/);
      const damaged=Buffer.from(matching);
      damaged[0]^=1;
      await change(new Blob([damaged]));
      assert.match(result(), /不匹配/);
    }
    route='office';
    radios[0].onchange();
    console.log('Verified correct, swapped and modified v1.6.0 ZIPs for both routes.');
  }
  await change(new Blob(['wrong']));
  assert.match(el('digest').textContent,/不匹配/);
  await change({size:1024*1024+1});
  assert.match(el('digest').textContent,/超过/);
  const delayed = change(new Blob(['old data']));
  route='project';radios[1].onchange();
  await delayed;
  assert.equal(el('digest').textContent,'');
  assert.equal(el('separate').checked,false);
  assert.match(result(),/回答全部符合 0\/2，调用来源符合 0\/2/);
  assert.ok(el('office').hidden && !el('project').hidden);
  assert.match(cards[1]['.how'].textContent,/ai-try-2/);
  cards[1]['.answer'].value='fail';
  cards[1]['.answer'].onchange();
  hooks.pagehide();
  assert.doesNotMatch(result(),/未符合/);
  assert.equal(el('archive').value,'');
  assert.doesNotMatch(html,/localStorage|sessionStorage|indexedDB|readText\(|\bfetch\(|XMLHttpRequest|sendBeacon|<script[^>]+src=/);
  console.log('Verified WorkBuddy question copies, 64 source combinations, ZIP mismatch, reset and stale reads.');
}
module.exports = verify;
if (require.main === module) verify().catch(e=>{console.error(e);process.exitCode=1;});
