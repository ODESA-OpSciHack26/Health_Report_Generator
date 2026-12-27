'use strict';
const $=id=>document.getElementById(id), statusLine=$('status');
let catalog,recipe,selected=0,drag,dirty=false;
function el(tag,label=''){let node=document.createElement(tag);node.textContent=label;return node}
function button(label,action){const b=el('button',label);b.onclick=action;return b}
function spec(e){return catalog.blocks.find(b=>b.id===e.block)}
function change(){dirty=true;statusLine.textContent='Unsaved edits. Save a recipe to keep your work.'}
function id(){return 'b-'+crypto.randomUUID().slice(0,12)}
function move(i,j){
 if(j<0||j>=recipe.blocks.length)return;
 recipe.blocks.splice(j,0,recipe.blocks.splice(i,1)[0]);selected=j;change();draw()
}
function library(){
 const list=$('library');list.replaceChildren();
 for(const group of ['generic','epidemiology','local']){
  const matches=catalog.blocks.filter(b=>b.category===group&&b.title.toLowerCase().includes($('search').value.toLowerCase()));
  if(matches.length)list.append(el('h3',group));
  for(const b of matches)list.append(button(b.title,()=>{
   const item={block:b.id,instance_id:id()};
   if(group==='epidemiology')Object.assign(item,b.parameters);else item.parameters={...b.parameters};
   recipe.blocks.splice(++selected,0,item);change();draw()
  }))
 }
}
function field(label,value,update,options,large){
 const wrap=el('label',label),input=el(options?'select':large?'textarea':'input');
 if(options)for(const v of options)input.add(new Option(v,v));
 input.value=value;input.oninput=()=>{update(input.value);change()};wrap.append(input);$('settings').append(wrap)
}
function draw(){
 const canvas=$('canvas'),settings=$('settings');canvas.replaceChildren();settings.replaceChildren();$('count').textContent=recipe.blocks.length;
 recipe.blocks.forEach((e,i)=>{
  const row=el('div');row.className='item'+(selected===i?' active':'');row.draggable=true;
  row.ondragstart=ev=>{drag=i;ev.dataTransfer.setData('text/plain',String(i))};row.ondragover=ev=>ev.preventDefault();
  row.ondrop=ev=>{ev.preventDefault();if(Number.isInteger(drag))move(drag,i);drag=null};row.ondragend=()=>drag=null;
  const name=button(e.title||spec(e).title,()=>{selected=i;draw()});name.className='name';
  const up=button('↑',()=>move(i,i-1)),down=button('↓',()=>move(i,i+1));
  up.setAttribute('aria-label','Move up');down.setAttribute('aria-label','Move down');up.disabled=!i;down.disabled=i===recipe.blocks.length-1;
  row.append(el('span',String(i+1).padStart(2,'0')),name,up,down);canvas.append(row)
 });
 const e=recipe.blocks[selected];if(!e){selected=-1;return}
 const b=spec(e);
 settings.append(el('small',b.category.toUpperCase()+' / V'+b.version));
 field('Section title',e.title||b.title,v=>{e.title=v;canvas.querySelector('.active .name').textContent=v||b.title});
 if(b.category==='epidemiology'){
  if(e.parameters){Object.assign(e,e.parameters);delete e.parameters}
  if('topic' in b.parameters)field('Disease',e.topic||b.parameters.topic,v=>e.topic=v,catalog.topics[recipe.audience]);
  if('topics' in b.parameters)field('Disease selection',e.topics==='eligible'?'All eligible':e.topics[0],v=>{e.topics=v==='All eligible'?'eligible':[v];delete e.presentation},['All eligible',...catalog.topics[recipe.audience]]);
  if(b.id.startsWith('series-'))field('Year range (optional)',(e.years||[]).join('-'),v=>{if(v)e.years=v.split('-').map(Number);else delete e.years})
 }else{
  for(const [k,v] of Object.entries(b.parameters)){
   e.parameters??={};field(k==='csv'?'CSV with header':k,e.parameters[k]??v,x=>e.parameters[k]=x,k==='style'?['bar','line']:null,true)
  }
 }
 const actions=el('div');actions.className='actions';
 actions.append(button('Duplicate',()=>{recipe.blocks.splice(++selected,0,{...structuredClone(e),instance_id:id()});change();draw()}),
 button('Remove',()=>{recipe.blocks.splice(selected,1);selected=Math.min(selected,recipe.blocks.length-1);change();draw()}));settings.append(actions)
}
function reset(){recipe=structuredClone(catalog.presets[$('audience').value]);selected=0;dirty=false;statusLine.textContent='Choose a block to edit the preset. Your changes stay local.';draw()}
$('audience').onchange=()=>{if(dirty&&!confirm('Replace unsaved changes with this preset?')){$('audience').value=recipe.audience;return}reset()};
$('search').oninput=library;
$('save').onclick=()=>{const a=el('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(recipe,null,2)],{type:'application/json'}));a.download=recipe.audience+'.json';a.click();URL.revokeObjectURL(a.href);dirty=false;statusLine.textContent='Recipe downloaded.'};
$('load').onchange=async ev=>{
 try{const data=JSON.parse(await ev.target.files[0].text());
 if(!Object.hasOwn(catalog.presets,data.audience)||!Array.isArray(data.blocks)||!data.blocks.every(spec))throw Error('Unsupported recipe');
 recipe=data;$('audience').value=data.audience;selected=0;dirty=false;draw();statusLine.textContent='Recipe loaded.'}
 catch(err){statusLine.textContent=err.message}ev.target.value=''
};
async function generate(preview){
 $('preview').disabled=$('export').disabled=true;statusLine.textContent='Validating and rendering…';
 try{
 const res=await fetch('/api/assemble',{method:'POST',headers:{'Content-Type':'application/json','X-Composer-Action':'assemble'},body:JSON.stringify({recipe,preview})});
 const data=await res.json();if(!res.ok)throw Error(data.error.message);
 statusLine.textContent='Ready. ';
 if(preview){document.querySelector('iframe').src=data.url+'report.html';document.querySelector('dialog').showModal()}
 else for(const file of ['package.zip','report.pdf','report.html','provenance.json']){
 const a=el('a',file);a.href=data.url+file;a.download=file;statusLine.append(a)}
 }catch(err){statusLine.textContent=err.message}finally{$('preview').disabled=$('export').disabled=false}
}
$('preview').onclick=()=>generate(true);$('export').onclick=()=>generate(false);
$('close').onclick=()=>document.querySelector('dialog').close();
fetch('/api/blocks').then(r=>r.json()).then(data=>{if(data.error)throw Error(data.error.message);catalog=data;library();reset()}).catch(err=>statusLine.textContent='Could not load the block library. Check the mounted files and reload. '+err.message);
