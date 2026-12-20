const assert=require('node:assert/strict');
const {LabProgram}=require('./lab-core.js');
function run(code,input=''){return new LabProgram(code,input).run();}
const fee='tickets ← INPUT()\nprice ← 12\nfee ← 3\ntotal ← tickets * price + fee\nDISPLAY(total)';
for(const [input,want] of [[1,15],[2,27],[50,603]])assert.deepEqual(run(fee,String(input)).outputs,[want]);
const copy=run('a ← 4\nb ← a\na ← a + 3\nDISPLAY(b)\nDISPLAY(a)');
assert.deepEqual(copy.outputs,[4,7]);assert.equal(copy.trace[1].variables.a,4);
assert.deepEqual(run('x <- INPUT()\ny <- INPUT()\nDISPLAY((x+y)*2)','2,3').outputs,[10]);
assert.deepEqual(run('DISPLAY(8 / 2 * 3 - -2)\nDISPLAY("Total")').outputs,[14,'Total']);
const step=new LabProgram('a ← 3\nDISPLAY(a)','');step.step();assert.deepEqual(step.outputs,[]);step.step();assert.deepEqual(step.outputs,[3]);assert.equal(step.done,true);
for(const [code,input,phrase] of [['DISPLAY(x)','','has no value'],['x ← INPUT()','','no remaining'],['DISPLAY(5/0)','','division by zero'],['x = 3','','Syntax error'],['IF (a)','','Syntax error'],['x ← 2\nDISPLAY(X)','','letter case'],['DISPLAY("hi"+3)','','numeric values']])assert.ok(run(code,input).error.includes(phrase));
const bug=fee.replace('tickets * price + fee','tickets * (price + fee)');assert.deepEqual(run(bug,'1').outputs,[15]);assert.deepEqual(run(bug,'2').outputs,[30]);
assert.throws(()=>new LabProgram('x ← INPUT()','hello'),/numeric/);

// Reject unsupported numbers instead of silently losing an increment or displaying Infinity.
function outsideRange(code){
  const result=run(code);
  assert.match(result.error,/simulator.*finite numbers.*9007199254740991/);
  assert.match(result.error,/not the AP definition of integers/);
  assert.deepEqual(result.outputs,[]);
  assert.equal(result.done,true);
  return result;
}
const hugeLiteral='9'.repeat(400);
for(const code of [
  'x ← 9007199254740992\nx ← x + 1\nDISPLAY(x)',
  'x ← '+hugeLiteral+'\nDISPLAY(x)',
  'DISPLAY(-9007199254740992)',
  'DISPLAY(9007199254740991.1)',
  'DISPLAY(-9007199254740991.1)',
  'DISPLAY(9007199254740991 + 1)',
  'DISPLAY(-9007199254740991 - 1)',
  'DISPLAY(9007199254740991 * 2)',
  'DISPLAY(9007199254740991 / .5)',
  'DISPLAY(1 / .'+('0'.repeat(310))+'1)'
])outsideRange(code);
for(const input of ['9007199254740992','-9007199254740992',hugeLiteral,'9007199254740991.1','-9007199254740991.1','2,9007199254740992']){
  assert.throws(()=>new LabProgram('DISPLAY(INPUT())',input),/Input error:.*simulator.*not the AP definition/);
}
// An arithmetic failure must leave the previous value and successful trace intact.
const rangeFailure=outsideRange('x ← 9007199254740991\nx ← x + 1\nDISPLAY(x)');
assert.equal(rangeFailure.vars.x,Number.MAX_SAFE_INTEGER);
assert.equal(rangeFailure.trace.length,1);
assert.match(rangeFailure.error,/Line 2/);
assert.deepEqual(run('DISPLAY(9007199254740991)\nDISPLAY(-9007199254740991)\nDISPLAY(9007199254740991 - 1)').outputs,[Number.MAX_SAFE_INTEGER,-Number.MAX_SAFE_INTEGER,9007199254740990]);
assert.deepEqual(run('DISPLAY(INPUT())\nDISPLAY(INPUT())','+0009007199254740991.000,-9007199254740991').outputs,[Number.MAX_SAFE_INTEGER,-Number.MAX_SAFE_INTEGER]);
assert.deepEqual(run('x ← INPUT()\nDISPLAY(x * 2)\nDISPLAY(15 / 4)\nDISPLAY(.25 + .5)','-1.25').outputs,[-2.5,3.75,.75]);
assert.deepEqual(run('DISPLAY(0.1 + 0.2)').outputs,[0.1+0.2]);
console.log('Lab verified: project boundaries, precedence, value-copy trace, queue, step/run, syntax/runtime failures, fee-bug detection, finite numeric range and decimal behavior.');
