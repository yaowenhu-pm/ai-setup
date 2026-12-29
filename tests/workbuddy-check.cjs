// Exercise the public trial page without a WorkBuddy account or any network I/O.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const {webcrypto} = require('node:crypto');
const {Blob} = require('node:buffer');
const docs = name => fs.readFileSync(path.join(__dirname, '..', 'docs', name), 'utf8');
const html = docs('workbuddy-check.html');
const reader = fs.readFileSync(path.join(__dirname, '..', 'tools', 'reader.py'), 'utf8');
const version = reader.match(/^VERSION = "(v\d+\.\d+\.\d+)"$/m)[1];
const script = html.split('<script>')[1].split('</script>')[0];
const input = () => ({value:'', textContent:'', setAttribute(){}});
function trialTemplate() {
  const nodes = Object.fromEntries(['span','h2 b','button','blockquote','.criterion','.how','.answer','.source']
    .map(s => [s,input()]));
  const section = {
    querySelector(s){ return nodes[s]; },
    querySelectorAll(s){ assert.equal(s,'select'); return [nodes['.answer'],nodes['.source']]; }
  };
  return {querySelector(s){ assert.equal(s,'section'); return section; },nodes};
}
function openPage(hash='') {
  const fields = Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m => [m[1],input()]));
  const cards = [], hooks = {}, location = {hash}, writes = [], clipboard = {};
  const radios = [...html.matchAll(/name="route" value="(\w+)"( checked)?/g)]
    .map(([,value,checked])=>({value,checked:!!checked}));
  const el = key => fields[key];
  el('trial').content = {cloneNode:trialTemplate};
  el('trials').append = part => cards.push(part.nodes);
  const api = vm.createContext({
    location, history:{replaceState(state,title,fragment){
      assert.equal(state,null);
      assert.match(fragment,/^#(office|project)$/);
      writes.push(fragment);
      location.hash=fragment;
    }},
    document:{
      getElementById:el,
      querySelectorAll(s) {
        if (s==='details') return [];
        assert.equal(s,'input[name=route]');
        return radios;
      }
    },
    window:{crypto:webcrypto,addEventListener(name,handler){hooks[name]=handler;},
      getSelection(){return {removeAllRanges(){},selectAllChildren(){}};}},
    navigator:{clipboard:{async writeText(s){clipboard.text=s;}}},
    setTimeout(){}, clearTimeout(){}
  });
  vm.runInContext(script,api);
  const visit = fragment => {location.hash=fragment; hooks.hashchange();};
  const choose = value => {
    for (const r of radios) r.checked=r.value===value;
    radios.find(r=>r.checked).onchange();
  };
  function checkRoute(key) {
    assert.deepEqual(radios.filter(r=>r.checked).map(r=>r.value),[key]);
    assert.equal(el('officePanel').hidden,key!=='office');
    assert.equal(el('projectPanel').hidden,key!=='project');
    assert.equal(cards[1]['.how'].textContent.includes('/ai-try-2'),key==='project');
  }
  return {el,cards,hooks,api,visit,choose,checkRoute,clipboard,writes,location};
}

async function verify() {
  assert.doesNotMatch(html,/id="(?:project|office)"/);
  assert.deepEqual([...new Set(html.match(/v\d+\.\d+\.\d+/g))], [version]);
  for (const file of ['ai-setup-workbuddy.zip','AI-Setup-WorkBuddy-Project.zip']) {
    assert.ok(html.includes('/releases/download/'+version+'/'+file+'"'));
  }
  for (const hash of ['', '#office', '#project', '#project?source=project&answer=pass']) {
    const page=openPage(hash);
    const route=hash==='#project'?'project':'office';
    page.checkRoute(route);
    page.hooks.pageshow({persisted:false});
    page.checkRoute(route);
    assert(page.el('record').textContent.startsWith('WorkBuddy · AI Setup ' + version + ' '));
    assert.match(page.el('record').textContent,/回答全部符合 0\/2，调用来源符合 0\/2/);
    assert.equal(page.writes.length,0);
  }
  const {el,cards,hooks,api,visit,choose,checkRoute,clipboard,writes,location}=openPage();
  assert.equal(cards.length,2);
  const prompts = [...docs('workbuddy-project.md').matchAll(/^> (.+)$/gm)].map(m=>m[1]);
  assert.equal(prompts.length,2);
  for (const [i, card] of cards.entries()) {
    await card.button.onclick();
    assert.equal(clipboard.text,prompts[i]);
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
  const completed=result();
  visit('#office');
  visit('');
  assert.equal(result(),completed);
  assert.equal(el('separate').checked,true);
  cards[1]['.source'].value='project';
  cards[1]['.answer'].value='partial';
  cards[1]['.answer'].onchange();
  assert.match(result(),/回答全部符合 1\/2，调用来源符合 1\/2。存在其他来源/);
  await el('copyReport').onclick();
  assert.equal(clipboard.text,result());
  assert.ok(!clipboard.text.includes('a.example'));
  el('archive').value='private-sample.zip';
  el('digest').textContent='正在核对';
  choose('project');
  checkRoute('project');
  assert.deepEqual(writes,['#project']);
  assert.equal(el('archive').value+el('digest').textContent,'');
  assert.equal(el('separate').checked,false);
  assert.match(result(),/回答全部符合 0\/2，调用来源符合 0\/2/);
  cards[0]['.answer'].value='pass';
  cards[0]['.answer'].onchange();
  visit('#project');
  visit('#office&source=office&answer=pass');
  checkRoute('project');
  assert.match(result(),/回答全部符合 1\/2，调用来源符合 0\/2/);
  assert.doesNotMatch(result(),/均调用了/);
  visit('');
  checkRoute('office');
  assert.match(result(),/回答全部符合 0\/2，调用来源符合 0\/2/);
  visit('#project');
  checkRoute('project');
  choose('office');
  checkRoute('office');
  assert.deepEqual(writes,['#project','#office']);
  assert.equal(location.hash,'#office');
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
  if (require.main === module && process.argv[2]) {
    const readFile = name => fs.readFileSync(path.join(process.argv[2],name));
    const office = readFile('ai-setup-workbuddy.zip');
    const project = readFile('AI-Setup-WorkBuddy-Project.zip');
    for (const [r, matching, wrong] of [['office',office,project],['project',project,office]]) {
      choose(r);
      await change(new Blob([matching]));
      assert.match(result(), /逐字节一致/);
      await change(new Blob([wrong]));
      assert.match(result(), /检查使用场景/);
      const damaged=Buffer.from(matching);
      damaged[0]^=1;
      await change(new Blob([damaged]));
      assert.match(result(), /不匹配/);
    }
    choose('office');
    console.log('Verified correct, swapped and modified ' + version + ' ZIPs for both routes.');
  }
  await change(new Blob(['wrong']));
  assert.match(el('digest').textContent,/不匹配/);
  await change({size:1024*1024+1});
  assert.match(el('digest').textContent,/超过/);
  const delayed = change(new Blob(['old data']));
  visit('#project');
  await delayed;
  assert.equal(el('digest').textContent,'');
  assert.equal(el('separate').checked,false);
  assert.match(result(),/回答全部符合 0\/2，调用来源符合 0\/2/);
  checkRoute('project');
  cards[1]['.answer'].value='fail';
  cards[1]['.answer'].onchange();
  hooks.pagehide();
  assert.doesNotMatch(result(),/未符合/);
  assert.equal(el('archive').value,'');
  assert.doesNotMatch(html,/localStorage|sessionStorage|indexedDB|readText\(|\bfetch\(|XMLHttpRequest|sendBeacon|<script[^>]+src=/);
  console.log('Verified WorkBuddy routes, question copies, 64 source combinations, ZIP mismatch, reset and stale reads.');
}
module.exports = verify;
if (require.main === module) verify().catch(e=>{console.error(e);process.exitCode=1;});
