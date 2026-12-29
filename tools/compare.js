// The criteria and scores never enter the two messages, even when exporting a record.
const comparison = (() => {
  const common = '仅限本次对话。只用给定文字完成任务，不联网、不调用工具、不改设置、不保存偏好。';
  const fields = ['scoreA', 'scoreB', 'redoA', 'redoB', 'timeA', 'timeB'];
  let active = false;

  function readNumber(id, integer) {
    const raw = el(id).value.trim();
    if (!raw) return null;
    const value = Number(raw);
    const valid = integer ? /^\d+$/.test(raw) : /^\d+(?:[.]\d+)?$/.test(raw);
    return valid && value <= Number.MAX_SAFE_INTEGER ? value : NaN;
  }

  function assess() {
    const left = el('scoreA').value, right = el('scoreB').value;
    const ra = readNumber('redoA', true), rb = readNumber('redoB', true);
    const ta = readNumber('timeA', false), tb = readNumber('timeB', false);
    const verdict = el('verdict');
    const ready = !!el('previewA').value;
    for (const id of fields) el(id).disabled = !ready;
    el('clearScores').disabled = !fields.some(id => el(id).value);
    el('saveRecord').disabled = true;
    el('recordBox').hidden = true;
    el('recordText').value = '';
    if (!ready) return verdict.textContent = '填入原问题后，分别试两份文字。';
    if ([ra, rb, ta, tb].some(Number.isNaN)) {
      return verdict.textContent = '请检查数字。纠正次数填非负整数，分钟可用小数。没有记录就留空。';
    }
    if (!left || !right) return verdict.textContent = '尚未核对两份结果。先按同一标准判断能否交付。';

    // Do not count missing values as zero or reward a fast but unusable result.
    const fewer = ra === null || rb === null ? 0 : Math.sign(ra - rb);
    const faster = ta === null || tb === null ? 0 : Math.sign(ta - tb);
    let result;
    if (left === 'no' && right === 'no') {
      result = '两份都不能交付。先查原始材料是否齐全，再让助手补回已经说清的要求。';
    } else if (left === 'no') {
      result = '只有 B 可用。下次换一份同类材料再试这条偏好，暂不设为长期规则。';
    } else if (right === 'no') {
      result = '只有 A 可用。保留原问法，检查这条偏好是否和当前要求冲突。';
    } else if (fewer * faster < 0) {
      result = '两份都可用。' + (fewer > 0 ? 'B 少纠正，A 用时短。' : 'A 少纠正，B 用时短。') +
        '按这次最看重的成本取舍，换题再试。';
    } else if (fewer > 0 || faster > 0) {
      result = '两份都可用。B 这次' + (fewer > 0 ? '少纠正' : '用时短') + '，建议换题再试，别急着长期保存。';
    } else {
      result = '两份都可用。现有记录没有显示 B 更省事，先保留 A 的短问法。';
    }
    verdict.textContent = result;
    const line = (side, score, count, minutes) => side + '　' + (score === 'yes' ? '可用' : '不可用') +
      '　纠正' + (count === null ? '未计' : ' ' + count + ' 次') +
      '　耗时' + (minutes === null ? '未计' : ' ' + minutes + ' 分钟');
    el('recordText').value = ['AI Setup · 同题对照（自行记录）', 'A 不加偏好，B 只加 ' + el('compareRule').value,
      line('A', left, ra, ta), line('B', right, rb, tb), result].join('\n');
    el('recordBox').hidden = false;
    el('saveRecord').disabled = false;
  }

  function resetScores() {
    clearNotice();
    for (const id of fields) el(id).value = '';
    assess();
  }

  function refresh() {
    const draft = el('taskInput').value;
    const box = boxes.find(item => item.value === el('compareRule').value);
    const hasTask = active && !!draft.trim();
    const extra = box.value + ' ' + rule(box);
    const suffix = '\n\n原问题\n' + draft;
    el('ruleText').textContent = extra;
    el('previewA').value = hasTask ? common + suffix : '';
    el('previewB').value = hasTask ? common + '\n' + extra + suffix : '';
    el('copyA').disabled = el('copyB').disabled = !hasTask;
    el('pairInputs').hidden = !hasTask;
    el('emptyPair').hidden = hasTask;
    resetScores();
  }

  function reset() {
    el('standardNote').value = '';
    refresh();
  }

  function show(open) {
    el('normalTop').hidden = el('normalBottom').hidden = el('normalTitle').hidden = open;
    el('compareTop').hidden = el('compareBody').hidden = !open;
    if (open === active) return;
    active = open;
    if (open) {
      const ids = selectedIds();
      el('compareRule').value = ids.includes(el('issue').value) ? el('issue').value : (ids[0] || '04');
      el('result').hidden = el('taskEditor').hidden = false;
      el('optional').hidden = true;
      el('preview').value = '';
      el('taskHelp').textContent = '请先脱敏。做事必需的事实写在问题里，例如设备用哪种按键。下面的验收标准不会发给助手。';
      el('compareHeading').focus({preventScroll: true});
      el('pageHeader').scrollIntoView({block: 'start'});
    }
    el('standardNote').value = '';
    if (!open) refresh();
  }

  el('compareRule').onchange = refresh;
  el('standardNote').oninput = resetScores;
  for (const id of fields) {
    el(id)[id.startsWith('score') ? 'onchange' : 'oninput'] = () => { clearNotice(); assess(); };
  }
  el('clearScores').onclick = resetScores;
  el('saveRecord').onclick = () => {
    if (active && !el('saveRecord').disabled) saveText('recordText', 'AI-Setup-Comparison.txt');
  };
  return {show, refresh, reset, isOpen: () => active};
})();
