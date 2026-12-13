const fs=require('fs'),assert=require('assert'),C=require('../src/core.js');
const data=JSON.parse(require('zlib').gunzipSync(fs.readFileSync(process.argv[2])).toString('utf8'));let count=0;
for(let r of data){let rows=r.box.map(([l,u],i)=>({label:'f'+i,lower:l,upper:u,A:i===0,B:i===1,reference:''}));let a=C.budget(C.prepare(rows,r.target));for(let k of ['lower','sharp','fixed','universal','averaging']){assert.strictEqual(a[k],r[k],JSON.stringify({r,a,k}));count++}}
function P(vals,target='0.8'){return C.prepare(vals.map(([label,lower,upper,A,B,reference])=>({label,lower,upper,A,B,reference})),target)}
const full=P([['a','1','1',true,false,'1'],['b','0','inf',false,true,'0']],'1');assert.deepStrictEqual(C.budget(full),{lower:1,sharp:2,fixed:2,universal:2,averaging:2});assert.strictEqual(C.fixed(full,'verify').result,'Unresolved');assert.strictEqual(C.fixed(full,'verify').oracle.length,1);
let a=P([['a','1','1',true,true,'1'],['b','0','inf',true,true,'2'],['c','0','inf',false,false,'2']]);assert.strictEqual(C.fixed(a,'compare').result,'Equal coverage');assert.strictEqual(C.fixed(a,'compare').oracle.length,0);assert.strictEqual(C.fixed(a,'compare').irrelevant.length,2);
a=P([['a','4','4',true,false,'4'],['b','1','1',false,true,'1']]);assert.strictEqual(C.fixed(a,'verify').result,'Sufficient');assert.strictEqual(C.fixed(a,'verify').oracle.length,0);
a=P([['a','1','1',true,false,'1'],['b','0','inf',false,true,'1']],'1');assert.strictEqual(C.fixed(a,'verify').result,'Unresolved');assert.strictEqual(C.fixed(a,'verify').oracle.length,1);
for(let vals of [[],[['x','0','inf',true,false,'']], [['a','2','1',true,false,'']], [['a','1','1',true,false,'2']]])assert.throws(()=>P(vals));
console.log(JSON.stringify({synthetic_scenarios:data.length,exact_field_checks:count,boundary_assertions:10,invalid_inputs_rejected:4,pass:true}));
