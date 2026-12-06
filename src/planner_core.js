/* Offline mirror of immutable R26-S1 plan_fraction_panel.py. All decision
 * comparisons use exact rational arithmetic. No network, fitting or inference. */
'use strict';
function requireOk(c,m){if(!c)throw Error(m)}
function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b){[a,b]=[b,a%b]}return a||1n}
class Rat{
 constructor(n,d=1n){if(!d)throw Error('Zero denominator');if(d<0n){n=-n;d=-d}let g=gcd(n,d);this.n=n/g;this.d=d/g}
 add(b){return new Rat(this.n*b.d+b.n*this.d,this.d*b.d)}
 mul(b){return new Rat(this.n*b.n,this.d*b.d)}
 div(b){return new Rat(this.n*b.d,this.d*b.n)}
 cmp(b){let v=this.n*b.d-b.n*this.d;return v<0n?-1:v>0n?1:0}
 str(){return this.d===1n?String(this.n):`${this.n}/${this.d}`}
 pct(){ // Round to six decimals, ties to even; only display.
  let x=this.n*100000000n,q=x/this.d,r=x%this.d;if(2n*r>this.d||(2n*r===this.d&&q%2n===1n))q++;return Number(q)/1e6
 }
}
const Z=new Rat(0n),O=new Rat(1n);
function rational(v,label){
 requireOk(typeof v==='string'||(typeof v==='number'&&Number.isSafeInteger(v)),label+': use a quoted decimal/fraction or a safe integer');let s=String(v).trim();requireOk(s.length>0&&s.length<=200,label+': invalid or oversized number');
 let f=s.match(/^([+-]?\d+)\s*\/\s*([+-]?\d+)$/);if(f){try{return new Rat(BigInt(f[1]),BigInt(f[2]))}catch{throw Error(label+': invalid rational')}}
 let m=s.match(/^([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:[eE]([+-]?\d+))?$/);requireOk(m,label+': use a finite decimal or fraction');let a=m[2]||'0',b=m[3]??m[4]??'',e=Number(m[5]||0);requireOk(Number.isInteger(e)&&Math.abs(e)<=100,label+': exponent outside supported range');let n=BigInt(a+b)*(m[1]==='-'?-1n:1n),k=b.length-e;return k>=0?new Rat(n,10n**BigInt(k)):new Rat(n*10n**BigInt(-k));
}
const obj=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const sum=a=>a.reduce((x,y)=>x.add(y),Z);
function plan(data){
 requireOk(obj(data),'Input must be an object');let bins=data.fractions;requireOk(Array.isArray(bins)&&bins.length>=1&&bins.length<=15,'Provide 1–15 fractions in ascending size order');let n=bins.length;
 requireOk(bins.every(b=>obj(b)&&typeof b.id==='string'&&b.id.trim()&&Object.hasOwn(b,'mass')),'Each fraction needs a nonempty string id and mass');let names=bins.map(b=>b.id);requireOk(new Set(names).size===n,'Fraction ids must be unique');let k=data.budget;requireOk(Number.isInteger(k)&&k>=1&&k<=n,'Budget must be an integer between 1 and fraction count');
 requireOk(obj(data.targets)&&Object.keys(data.targets).length>=1&&Object.keys(data.targets).length<=20&&Object.keys(data.targets).every(t=>t.trim()),'Specify 1–20 nonempty named targets');let ts=Object.keys(data.targets),th=new Map(ts.map(t=>[t,rational(data.targets[t],'Requirement '+t)]));requireOk([...th.values()].every(v=>v.cmp(Z)>0&&v.cmp(O)<=0),'Requirements must be in (0,1]');let ms=bins.map(b=>rational(b.mass,'Mass '+b.id));requireOk(ms.every(m=>m.cmp(Z)>0),'Masses must be positive');
 let ix=Array.from({length:n},(_,i)=>i),rank=v=>ix.slice().sort((i,j)=>v[j].cmp(v[i])||i-j);let orders={mass:rank(ms),finest:ix.slice()};let pp=bins.map(b=>b.proxy_score!=null);requireOk(pp.every(Boolean)||pp.every(v=>!v),'Proxy scores must be complete or omitted for the entire menu');if(pp.every(Boolean)){let ps=bins.map(b=>rational(b.proxy_score,'Proxy '+b.id));requireOk(ps.every(x=>x.cmp(Z)>=0),'Proxy scores must be nonnegative');orders.proxy=rank(ps)}
 let refs=data.reference_contributions===undefined?{}:data.reference_contributions;requireOk(obj(refs),'Reference contributions must be an object');requireOk(Object.keys(refs).every(t=>th.has(t)),'Reference target not declared');let vals=new Map();for(let t of ts){let v=Object.hasOwn(refs,t)?refs[t]:null;if(v==null)continue;requireOk(Array.isArray(v)&&v.length===n,'Reference vector length mismatch: '+t);let vv=v.map(a=>{if(a===null)return null;let q,l,h;if(obj(a)){requireOk(Object.hasOwn(a,'q'),'Missing q in reference bound: '+t);q=rational(a.q,t);l=rational(Object.hasOwn(a,'lo')?a.lo:a.q,t+' lower');h=rational(Object.hasOwn(a,'hi')?a.hi:a.q,t+' upper')}else q=l=h=rational(a,t);requireOk(l.cmp(Z)>=0&&q.cmp(l)>=0&&h.cmp(q)>=0,'Require 0 <= lo <= q <= hi: '+t);return [q,l,h]});if(sum(vv.filter(a=>a!==null).map(a=>a[0])).cmp(Z)>0)vals.set(t,vv)}
 let completeRef=ts.every(t=>vals.has(t)),completePoint=completeRef&&ts.every(t=>vals.get(t).every(a=>a!==null));let ids=s=>s.map(i=>names[i]),key=s=>s.reduce((m,i)=>m|(1<<i),0);let cache=new Map(ts.map(t=>[t,new Map()]));
 function bounds(t,s){if(!vals.has(t))return null;let m=key(s),cm=cache.get(t);if(cm.has(m))return cm.get(m);let a=vals.get(t),inside=i=>(m&(1<<i))!==0,missing=ix.filter(i=>a[i]===null),known=ix.filter(i=>a[i]!==null);
 function rt(x,y){let l=sum(known.filter(inside).map(i=>a[i][x])),r=sum(known.filter(i=>!inside(i)).map(i=>a[i][y])),d=l.add(r);if(d.cmp(Z)===0)return x===1?(known.some(i=>!inside(i)&&a[i][2].cmp(Z)>0)?Z:O):(known.some(i=>inside(i)&&a[i][2].cmp(Z)>0)?O:Z);return l.div(d)}
 let out=[missing.length?null:rt(0,0),missing.some(i=>!inside(i))?Z:rt(1,2),missing.some(inside)?O:rt(2,1)];cm.set(m,out);return out}
 function record(s){return Object.fromEntries(ts.map(t=>{let h=th.get(t),b=bounds(t,s);if(!b)return[t,{state:'reference_not_evaluable'}];let[p,l,u]=b,missing=ix.filter(i=>vals.get(t)[i]===null);return[t,{point_pct:p?.pct()??null,lower_pct:l.pct(),upper_pct:u.pct(),exact_point:p?.str()??null,exact_lower:l.str(),exact_upper:u.str(),exact_requirement:h.str(),missing_in_selected:ids(missing.filter(i=>s.includes(i))),missing_outside_selected:ids(missing.filter(i=>!s.includes(i))),point_pass:p===null?null:p.cmp(h)>=0,state:l.cmp(h)>=0?'sufficient_under_declared_set':u.cmp(h)<0?'below_requirement_for_this_set':'unresolved'}]}))}
 function* comb(j,start=0,a=[]){if(j===0){yield a;return}for(let i=start;i<=n-j;i++)yield*comb(j-1,i+1,[...a,i])}
 let subsets=completeRef?ix.flatMap((_,i)=>Array.from(comb(i+1))):[];
 function requirements(cands){if(!completeRef)return{state:'reference_not_evaluable',point_count:null,lower_count:null,sufficient_fixed_count:null};let w=[0,1,2].map(j=>cands.find(s=>ts.every(t=>{let b=bounds(t,s)[j];return b!==null&&b.cmp(th.get(t))>=0})));return{point_count:w[0]?.length??null,lower_count:w[2]?.length??null,sufficient_fixed_count:w[1]?.length??null,point_set:w[0]?ids(w[0]):null,sufficient_fixed_set:w[1]?ids(w[1]):null,state:'retrospective_reference_only'}}
 let result={scope:'Retrospective planning; count is physical fractions, not assay cost. Requires user-verified identities, compatible chemical bases and positive reference totals. No prospective guarantee.',target_requirements_pct:Object.fromEntries(ts.map(t=>[t,th.get(t).pct()])),budget:k,rules:{}};
 for(let[rule,order]of Object.entries(orders)){let prefix=j=>order.slice(0,j).sort((a,b)=>a-b),s=prefix(k),r={selected:ids(s),per_target:record(s),requirements:requirements(ix.map(i=>prefix(i+1)))};if(k<n){r.next_fraction=names[order[k]];r.after_one_more=record(prefix(k+1))}result.rules[rule]=r}
 result.reference_oracle=requirements(subsets);for(let r of Object.values(result.rules)){let ref=result.reference_oracle,pr=r.requirements,lo=ref.lower_count,hi=ref.sufficient_fixed_count,rl=pr.lower_count,rh=pr.sufficient_fixed_count;let d,a;if(!completeRef){d='reference_not_evaluable';a='Record a physical plan only; obtain compatible reference evidence before making a coverage claim.'}else if(lo!==null&&lo>k){d='capacity_limited';a='Consider a larger fraction count or a different declared requirement; every count-k subset fails at least one marginal upper test.'}else if(rh!==null&&rh<=k){d='sufficient';a='The selected prefix meets all requirements throughout the declared reference domain; this is not a guarantee for a new specimen.'}else if(hi!==null&&hi<=k&&rl!==null&&rl>k){d='ordering_limited';a='A fixed alternative is sufficient in the reference domain; investigate ordering before increasing count. The alternative uses reference chemistry.'}else{d='unresolved';a='Withhold attainment and failure diagnosis; inspect missing references and bounds. Do not infer that an additional fraction necessarily resolves the uncertainty.'}r.stress_diagnosis=d;r.reference_action=a}
 if(completePoint){let ko=result.reference_oracle.point_count,single=Object.fromEntries(ts.map(t=>[t,subsets.find(s=>bounds(t,s)[0].cmp(th.get(t))>=0).length]));result.individual_reference_minima=single;result.common_set_extra_over_max_individual=ko-Math.max(...Object.values(single));for(let r of Object.values(result.rules)){let kp=r.requirements.point_count;r.point_diagnosis=ko>k?'capacity_limited':kp<=k?'passes':'ordering_limited';r.point_ordering_overhead=kp-ko}}else for(let r of Object.values(result.rules))r.point_diagnosis='not_identified';return result
}
if(typeof module!=='undefined')module.exports={plan,rational,Rat};
