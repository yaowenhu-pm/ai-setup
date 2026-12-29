// Test the same dependency-free function that is embedded in the reader.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../tools/tally.js'), 'utf8');
const tally = vm.runInNewContext(source + '\ntallyRows');

assert.equal(tally(''), '');
assert.equal(tally(' \t\n\r\n　'), '');

// Four tickets, but only two new customers. The old customer's ticket is still due.
const tickets = [
  '事项编号｜对象｜状态｜分组',
  '甲｜新一｜已完成｜新客户',
  '乙｜新一｜未完成｜新客户',
  '丙｜新二｜已完成｜新客户',
  '丁｜老三｜未完成｜老客户',
];
const expected = [
  '事项共 4 项，已完成 2 项（50%），部分完成 0 项（0%），未完成 2 项（50%）',
  '对象共 3 个，已完成 1 个（33.3%），部分完成 1 个（33.3%），未完成 1 个（33.3%）',
  '分组「新客户」共 2 个对象，已完成 1 个对象（50%），部分完成 1 个对象（50%），未完成 0 个对象（0%）',
  '分组「老客户」共 1 个对象，已完成 0 个对象（0%），部分完成 0 个对象（0%），未完成 1 个对象（100%）',
  '未完事项编号 乙、丁',
].join('\n');
for (const sep of ['｜', '|', '\t']) {
  const rows = tickets.map(row => row.split('｜').join(' ' + sep + ' '));
  assert.equal(tally('\ufeff\n' + rows.join('\r\n\r\n')), expected);
  assert.equal(tally(rows.slice(1).join('\r')), expected);
}

// The weekly report uses normalized names. Two valid results, three still pending.
const weekly = '事项编号|对象|状态\n1|甲|未完成\n2|乙|未完成\n3|丙|已完成\n4|丁|已完成\n5|己|未完成';
assert.deepEqual(tally(weekly).split('\n'), [
  '事项共 5 项，已完成 2 项（40%），部分完成 0 项（0%），未完成 3 项（60%）',
  '对象共 5 个，已完成 2 个（40%），部分完成 0 个（0%），未完成 3 个（60%）',
  '未完事项编号 1、2、5',
]);
assert.match(tally('1|丙|已完成\n2|戊|已完成'), /对象共 2 个.*100%.*\n全部事项已完成$/);
assert.match(tally('01|__proto__|部分完成|constructor\n1|__proto__|已完成|constructor'),
  /分组「constructor」共 1 个对象，已完成 0 个对象（0%），部分完成 1 个对象（100%）.*\n未完事项编号 01$/);
assert.match(tally('1|A|未完成\n2|A|未完成\n3|B|部分完成\n4|B|部分完成'),
  /对象共 2 个，已完成 0 个（0%），部分完成 1 个（50%），未完成 1 个（50%）\n未完事项编号 1、2、3、4$/);
assert.match(tally('1|A|未完成\n2|A|已完成\n3|A|已完成'), /对象共 1 个，已完成 0 个（0%），部分完成 1 个（100%）/);

// Rounding cannot turn an incomplete list into 100% complete.
const large = Array.from({ length: 2500 }, (_, i) => i + '|A|已完成');
assert.match(tally([...large, 'x|B|未完成'].join('\n')), /^事项共 2501 项，已完成 2500 项（>99.9%）.*未完成 1 项（<0.1%）/);

// Reject the whole input, retaining original physical line numbers including blanks.
for (const [text, message] of [
  ['\n事项编号|对象|状态', /^第 2 行.*表头/],
  ['1|A', /^第 1 行/],
  ['1|A|已完成|新|其他', /^第 1 行/],
  ['1|A|已完成\n\n2|B|已完成|新', /^第 3 行.*列数/],
  ['事项编号|对象|状态|分组\n1|A|未完成', /^第 2 行.*列数/],
  ['1|A|已完成\n\n 1 |B|未完成', /^第 3 行.*第 1 行.*重复/],
  ['1|A|已完成|旧\r\n2| A |未完成|新', /^第 2 行.*第 1 行.*分组/],
  ['\tA\t已完成', /^第 1 行.*事项编号/],
  ['1｜　｜已完成', /^第 1 行.*对象/],
  ['1\tA\t', /^第 1 行.*状态/],
  ['1\tA\t已完成\t', /^第 1 行.*分组/],
  ['1|A|已完成\n2|B|进行中', /^第 2 行.*状态/],
]) assert.throws(() => tally(text), error => message.test(error.message));
console.log('Verified ticket, object and group totals, pending IDs, rounding and input validation.');

// Exercise interleaved rows for two new customers and one existing customer.
// Derive the expected state from all rows for a customer, independent of row order.
const owners = ['A', 'B', 'A', 'C', 'A', 'B', 'B'];
const statuses = ['已完成', '部分完成', '未完成'];
function checkCounts(line, values) {
  const actual = [...line.matchAll(/(?:共 |已完成 |部分完成 |未完成 )(\d+) /g)].map(m => Number(m[1]));
  const counts = statuses.map((_, i) => values.filter(state => state === i).length);
  assert.deepEqual(actual, [values.length, ...counts]);
}
for (let code = 0; code < 3 ** owners.length; code++) {
  const states = owners.map((_, i) => Math.floor(code / 3 ** i) % 3);
  const rows = owners.map((owner, i) =>
    [i + 1, owner, statuses[states[i]], owner === 'C' ? '旧' : '新'].join('\t'));
  const lines = tally(rows.join('\n')).split('\n');
  const newCustomers = ['A', 'B'].map(owner => {
    const own = states.filter((_, i) => owners[i] === owner);
    if (own.every(state => state === 0)) return 0;
    if (own.every(state => state === 2)) return 2;
    return 1;
  });
  const oldCustomer = states[owners.indexOf('C')];
  checkCounts(lines[0], states);
  checkCounts(lines[1], [...newCustomers, oldCustomer]);
  assert.ok(lines[2].startsWith('分组「新」') && lines[3].startsWith('分组「旧」'));
  checkCounts(lines[2], newCustomers);
  checkCounts(lines[3], [oldCustomer]);
  const pendingIds = states.flatMap((state, i) => state === 0 ? [] : [i + 1]);
  assert.equal(lines[4], pendingIds.length ? '未完事项编号 ' + pendingIds.join('、') : '全部事项已完成');
}
console.log('Verified all 2,187 combinations for seven tickets and three customers.');
