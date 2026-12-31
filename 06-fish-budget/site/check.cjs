// Compare the offline calculator against cumulative invoices and funding.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const page = fs.readFileSync(path.join(__dirname, '../output/dashboard.html'), 'utf8');
const logic = page.match(/const paths = [\s\S]*?(?=function draw\(\))/);
assert(logic, 'Calculator logic missing from the built page');
const {paths, evaluatePlan} = vm.runInNewContext(logic[0] + '\n({paths, evaluatePlan})');
const cases = [[890,710,830], [710,830,890], [810,810,810]];
assert.deepEqual(JSON.parse(JSON.stringify(paths)), cases);

let checks = 0;
for (const prices of cases) {
  for (let kg = 100; kg <= 2000; kg += 100) {
    for (let delta = -50; delta <= 50; delta++) {
      for (let cash = 0; cash <= 300000; cash += 5000) {
        const plan = evaluatePlan(prices, kg, delta, cash);
        const expected = prices.map((_, i) => {
          const invoiced = prices.slice(0, i+1).reduce((sum,p) => sum+p+delta, 0);
          return cash + kg * (820 * (i+1) - invoiced);
        });
        assert.deepEqual(Array.from(plan.balances), expected);
        assert.equal(plan.extra, Math.max(0, ...expected.map(x => -x)));
        assert.equal(plan.shortfalls, kg * prices.reduce((s,p) => s+Math.max(0,p+delta-820),0));
        checks++;
      }
    }
  }
}
console.log(checks, 'calculator settings verified');
