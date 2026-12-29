// Imported as plain script text by the offline reader. Keep names and IDs as strings.
function tallyRows(raw) {
  const columns = ['事项编号', '对象', '状态', '分组'];
  const states = ['已完成', '部分完成', '未完成'];
  const items = [0, 0, 0], objects = [0, 0, 0];
  const ids = new Map(), subjects = new Map(), groups = new Map();
  const pending = [];
  let width, headerLine;
  const lines = raw.split(/\r\n?|\n/);
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line.trim()) continue;
    // Separate before trimming. Leading or trailing tabs indicate empty cells.
    const cells = line.split(/[\t|｜]/).map(s => s.trim());
    const fail = message => { throw new Error('第 ' + (i + 1) + ' 行' + message); };
    if (!width) {
      width = cells.length;
      if (width !== 3 && width !== 4) fail('应有三列或四列。');
      if (cells.every((s, n) => s === columns[n])) {
        headerLine = i + 1;
        continue;
      }
    }
    if (cells.length !== width) fail('列数不一致，应有 ' + width + ' 列。');
    const empty = cells.indexOf('');
    if (empty !== -1) fail('的' + columns[empty] + '不能为空。');
    const [id, name, status, group] = cells;
    const state = states.indexOf(status);
    if (state < 0) fail('的状态只能填已完成、部分完成或未完成。');
    if (ids.has(id)) fail('与第 ' + ids.get(id) + ' 行的事项编号重复。');
    const object = subjects.get(name);
    if (object && object.group !== group) fail('与第 ' + object.line + ' 行的同一对象分组不一致。');
    ids.set(id, i + 1);
    items[state]++;
    if (state !== 0) pending.push(id);
    // A mixed object remains partial, even if a later item is complete.
    if (!object) subjects.set(name, { group, state, line: i + 1 });
    else if (object.state !== state) object.state = 1;
  }
  if (!ids.size) {
    if (headerLine) throw new Error('第 ' + headerLine + ' 行表头后缺少事项。');
    return '';
  }
  for (const { group, state } of subjects.values()) {
    objects[state]++;
    if (group === undefined) continue;
    if (!groups.has(group)) groups.set(group, [0, 0, 0]);
    groups.get(group)[state]++;
  }
  function summary(label, counts, unit) {
    const total = counts[0] + counts[1] + counts[2];
    const shares = counts.map((count, i) => {
      const pct = Math.round(1000 * count / total) / 10;
      const share = pct === 100 && count < total ? '>99.9' : pct === 0 && count ? '<0.1' : pct;
      return states[i] + ' ' + count + unit + '（' + share + '%）';
    });
    return label + '共 ' + total + unit + '，' + shares.join('，');
  }
  const result = [summary('事项', items, ' 项'), summary('对象', objects, ' 个')];
  for (const [group, counts] of groups) result.push(summary('分组「' + group + '」', counts, ' 个对象'));
  result.push(pending.length ? '未完事项编号 ' + pending.join('、') : '全部事项已完成');
  return result.join('\n');
}
