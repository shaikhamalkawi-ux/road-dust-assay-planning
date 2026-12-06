// Synthetic checks only: no source measurements or field validation.
const assert=require('node:assert/strict');
const {plan}=require('../src/planner_core.js');
const d=require('../examples/synthetic_input.json');
const expected=require('../examples/synthetic_output.json');
assert.deepEqual(plan(d),expected);
const missing=structuredClone(d); delete missing.reference_contributions;
let r=plan(missing); assert.equal(r.reference_oracle.point_count,null);
for(const v of Object.values(r.rules))assert.equal(v.stress_diagnosis,'reference_not_evaluable');
const boundary={fractions:[{id:'a',mass:'1'},{id:'b',mass:'2'}],budget:1,targets:{X:'4/5'},reference_contributions:{X:['1','4']}};
assert.equal(plan(boundary).rules.mass.stress_diagnosis,'sufficient');
let incomplete=structuredClone(boundary);incomplete.reference_contributions.X[0]=null;assert.equal(plan(incomplete).rules.mass.stress_diagnosis,'unresolved');
let bad=structuredClone(d);bad.fractions[0].mass='0';assert.throws(()=>plan(bad));
console.log('PASS: synthetic Python/JavaScript parity, no-reference abstention, exact threshold, missing reference and invalid mass');
const ordering=require('../examples/ordering_input.json'); const orderingResult=plan(ordering);assert.deepEqual(orderingResult,require('../examples/ordering_output.json'));assert.equal(orderingResult.reference_oracle.point_count,2);assert.equal(orderingResult.rules.mass.stress_diagnosis,'ordering_limited');assert.equal(orderingResult.rules.proxy.stress_diagnosis,'sufficient');console.log('PASS: ordering illustration parity and expected diagnosis');
