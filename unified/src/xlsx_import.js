
/* Bounded, local-only XLSX reader for the two documented value-only input sheets.
   No formula evaluation, macros, external relationships, or network requests. */
async function readInputFile(file, sheetName, header) {
  if (!/\.xlsx$/i.test(file.name)) {
    if (file.size > 100000) throw Error('CSV too large. Use the supplied input template.');
    return await file.text();
  }
  if (file.size > 2000000) throw Error('Workbook too large (maximum 2 MB). Use a small value-only input workbook.');
  const bytes = new Uint8Array(await file.arrayBuffer()), d = new DataView(bytes.buffer);
  const u16 = n => d.getUint16(n,true), u32 = n => d.getUint32(n,true);
  const fail = () => {throw Error('Unsupported or damaged XLSX. Save the input sheet as CSV UTF-8 and import it instead.');};
  let end=-1;for(let i=bytes.length-22;i>=Math.max(0,bytes.length-65557);i--)if(u32(i)===0x06054b50 && i+22+u16(i+20)===bytes.length){end=i;break;}
  if(end<0||u16(end+4)||u16(end+6)||u16(end+8)!==u16(end+10))fail();
  let n=u16(end+10),pos=u32(end+16),entries=new Map(),decode=new TextDecoder();
  if(n>500||pos+u32(end+12)>end)fail();
  for(let i=0;i<n;i++){
    if(pos+46>end||u32(pos)!==0x02014b50)fail();
    let fl=u16(pos+8),method=u16(pos+10),size=u32(pos+20),raw=u32(pos+24),ln=u16(pos+28),ex=u16(pos+30),comment=u16(pos+32),offset=u32(pos+42);
    if(pos+46+ln+ex+comment>end)fail();let name=decode.decode(bytes.subarray(pos+46,pos+46+ln));
    if(entries.has(name))fail();entries.set(name,{fl,method,size,raw,offset});pos+=46+ln+ex+comment;
  }
  async function part(name){
    let a=entries.get(name);if(!a||a.raw>1500000||a.size>2000000||(a.fl&1))fail();
    let off=a.offset;if(off+30>bytes.length||u32(off)!==0x04034b50)fail();off+=30+u16(off+26)+u16(off+28);if(off+a.size>bytes.length)fail();
    let bin=bytes.subarray(off,off+a.size),text;
    if(a.method===0){if(bin.length!==a.raw)fail();text=decode.decode(bin);}
    else if(a.method===8){
      if(typeof DecompressionStream==='undefined')throw Error('This browser cannot unpack XLSX. Save the input sheet as CSV UTF-8 instead.');
      const reader=new Blob([bin]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader();let count=0,blocks=[];
      while(true){let {done,value}=await reader.read();if(done)break;count+=value.length;if(count>a.raw||count>1500000){await reader.cancel();fail();}blocks.push(value);}
      if(count!==a.raw)fail();let all=new Uint8Array(count),at=0;for(let b of blocks){all.set(b,at);at+=b.length;}text=decode.decode(all);
    }else fail();
    if(/<!DOCTYPE|<!ENTITY/i.test(text))fail();let xml=new DOMParser().parseFromString(text,'application/xml');if(xml.getElementsByTagName('parsererror').length)fail();return xml;
  }
  const tags=(e,t)=>[...e.getElementsByTagNameNS('*',t)];
  const wb=await part('xl/workbook.xml'),rels=await part('xl/_rels/workbook.xml.rels');
  const sh=tags(wb,'sheet').find(s=>s.getAttribute('name')===sheetName);if(!sh)throw Error('Workbook needs a sheet named '+sheetName+'. Use the supplied template.');
  const rid=sh.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships','id')||sh.getAttribute('r:id');
  const rr=tags(rels,'Relationship').find(r=>r.getAttribute('Id')===rid);
  function localPath(r){if(!r||r.getAttribute('TargetMode')==='External')fail();let t=r.getAttribute('Target');if(!t||/[:\\?#]|\.\./.test(t))fail();return t.startsWith('/')?t.slice(1):'xl/'+t;}
  let shared=[];const sr=tags(rels,'Relationship').find(r=>(r.getAttribute('Type')||'').endsWith('/sharedStrings'));if(sr){let ss=await part(localPath(sr));shared=tags(ss,'si').map(si=>tags(si,'t').map(t=>t.textContent).join(''));}
  let sheet=await part(localPath(rr)),width=header.split(',').length,out=[],seenHeader=false;
  const quote=v=>'"'+String(v).replaceAll('"','""')+'"';
  for(const row of tags(sheet,'row')){
    let r=Array(width).fill(''),any=false;
    for(const c of tags(row,'c')){let ref=c.getAttribute('r')||'',m=/^([A-Z]+)(\d+)$/.exec(ref);if(!m)fail();let col=0;for(let ch of m[1])col=col*26+ch.charCodeAt(0)-64;col--;
      if(tags(c,'f').length)throw Error('Use values only in '+sheetName+' (no formulas). Paste values or use the template.');
      let v=tags(c,'v')[0]?.textContent||'',t=c.getAttribute('t');if(t==='s'){if(!/^\d+$/.test(v)||+v>=shared.length)fail();v=shared[+v];}else if(t==='inlineStr')v=tags(c,'t').map(x=>x.textContent).join('');else if(t==='e')throw Error('Fix Excel cell errors before importing.');else if(t==='b')v=v==='1'?'1':'0';
      if(v!==''){if(col>=width)throw Error('Unexpected extra column in '+sheetName+'. Keep the template headers.');r[col]=v;any=true;}
    }
    if(!any)continue;
    if(!seenHeader){if(row.getAttribute('r')!=='1'||r.join(',')!==header)throw Error('Keep the exact column headings on row 1 of '+sheetName+'.');seenHeader=true;}
    out.push(r.map(quote).join(','));if(out.length>101)throw Error('Too many input rows. Use a smaller workbook.');
  }
  if(!seenHeader||out.length<2)throw Error('Input sheet is empty. Add the required contribution rows.');return out.join('\n')+'\n';
}

