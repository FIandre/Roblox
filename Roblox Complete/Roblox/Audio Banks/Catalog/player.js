"use strict";
const $=id=>document.getElementById(id), all=BANK.entries, checks=BANK.checks, A=new Audio();
const safe=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const address=e=>e.path.split('/').map(encodeURIComponent).join('/');
const tag=e=>e.ref?'Reference':e.cc0?'CC0':'Creator terms';
const waveform=e=>'<svg aria-hidden="true" viewBox="0 0 336 100" preserveAspectRatio="none"><path d="'+e.wave.map((v,i)=>'M'+(2*i+1)+' '+(50-Math.max(1,v*.465))+'v'+Math.max(2,v*.93)).join('')+'" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>';
const key='AudioBanks_v1_favorites';let saved={};try{saved=JSON.parse(localStorage.getItem(key)||'{}')}catch{}
let curr=-1,view='library',cat='',page=0,filtered=[],mark=-1,start=0,stop=0,serial=0;
const size=24, groups=['Hand to hand','Blades','Guard','Movement','Power & elements','Shots & beams','Blasts','Impacts','Debris & metal','Steps & gear','Creatures','Voice','Retro FM','Other textures'];
const feature=['heavy punch 3','kung fu swish 1','wow katana 1','lightning spell impact 03','force field 001','vanishing 1','dark magic 1','shield block','laser beam 3','sword battle','fire spell impact','warp 1','kick 2','impact glass heavy 002','jab','reflection','energy charge','katana 1','whipping 2','rumble of earth','power up','dimensional'];
all.forEach((e,i)=>{e.i=i;e.text=[e.title,e.artist,e.bank,e.cat,e.format,e.group,...e.tags].join(' ').normalize('NFKD').toLowerCase();let ix=feature.findIndex(t=>e.title.toLowerCase().startsWith(t));e.score=ix==-1?500+Math.max(0,groups.indexOf(e.cat)):ix});
const buttons=(name,label,count,on,attr)=>'<button data-'+attr+'="'+safe(name)+'" class="'+(on?'on':'')+'" aria-pressed="'+on+'">'+safe(label)+' <i>'+count+'</i></button>';
function nav(){
 $('views').innerHTML=[['library','Fight effects',checks.effects],['refs','Elderwick',checks.reference_groups.Elderwicked],['yuki','Blooodyuki',checks.reference_groups.Blooodyuki],['stars','★  Starred',all.filter(e=>saved[e.sha256]).length]].map(([n,label,v])=>buttons(n,label,v,view==n,'view')).join('');
 $('cats').innerHTML=groups.filter(g=>checks.categories[g]).map(g=>buttons(g,g,checks.categories[g],cat===g,'cat')).join('');
}
function render(reset=false){
 if(reset)page=0; nav();const refs=view==='refs'||view==='yuki';
 $('over').textContent=refs?'ORIGINAL REELS  /  REFERENCE ONLY':view==='stars'?'PERSONAL SELECTION':checks.banks+' BANKS  /  LOCAL AUDIO';
 $('heading').textContent=refs?(view==='refs'?'Elderwick':'@blooodyuki'):view==='stars'?'Starred sounds':cat||'Fight effects';
 $('help').textContent=refs?'Choose a timestamp to hear one moment. Reuse permission is unverified.':view==='stars'?'Save a CSV with the original file paths, source links, playback settings and any selected timestamps.':"Select a sound to preview it. Star it to build a shortlist. Speed and level only affect playback.";
 $('pack').disabled=$('terms').disabled=refs;
 const query=$('search').value.trim().normalize('NFKD').toLowerCase().split(/\s+/);
 filtered=all.filter(e=>(view==='stars'?saved[e.sha256]:refs?e.group===(view==='refs'?'Elderwicked':'Blooodyuki'):!e.ref)&&(!cat||e.cat===cat)&&(!viewsPack()||e.bank===$('pack').value)&&(!$('terms').value||(!e.ref&&($('terms').value==='cc0'?e.cc0:!e.cc0)))&&query.every(q=>e.text.includes(q)));
 function viewsPack(){return $('pack').value&&!refs}
 const order=$('sort').value;
 filtered.sort((a,b)=>order==='name'?a.title.localeCompare(b.title):order==='short'?a.duration-b.duration:order==='long'?b.duration-a.duration:refs?a.i-b.i:a.score-b.score||a.i-b.i);
 const pages=Math.ceil(filtered.length/size);page=Math.min(page,Math.max(0,pages-1));const subset=filtered.slice(page*size,(page+1)*size);
 $('stats').textContent=filtered.length+' '+(refs?(filtered.length===1?'track':'tracks')+'  ·  '+filtered.reduce((v,e)=>v+e.marks.length,0)+' marked moments':(filtered.length===1?'sound':'sounds'))+(pages>1?'  ·  '+(page*size+1)+'–'+(page*size+subset.length):'');
 $('results').innerHTML=subset.map(e=>'<article class="item '+(curr===e.i?'active':'')+'" data-i="'+e.i+'"><div class="clip"><button class="listen" aria-label="Preview '+safe(e.title)+'">'+(e.i===curr&&!A.paused?'Ⅱ':'▶')+'</button><button class="label" title="'+safe(e.title+' · '+e.bank)+'"><b>'+safe(e.title)+'</b><small>'+safe(e.group==='Blooodyuki'?'Posted by '+e.credit:e.ref?'@elderwicked  ·  VFX '+e.credit:e.bank)+'</small></button>'+waveform(e)+'<span class="dur">'+e.duration.toFixed(2)+'s</span><span class="usage '+(e.cc0?'cc0':e.ref?'ref':'')+'" title="'+safe(e.license)+'">'+tag(e)+'</span><button aria-label="Star '+safe(e.title)+'" aria-pressed="'+!!saved[e.sha256]+'" class="star '+(saved[e.sha256]?'yes':'')+'">'+(saved[e.sha256]?'★':'☆')+'</button></div>'+(e.ref?'<div class="marks">'+e.marks.map(([a,b,name],j)=>'<button data-m="'+j+'" class="'+(e.i===curr&&mark===j?'on':'')+'">'+a.toFixed(2)+'s · '+safe(name)+'</button>').join('')+'</div>':'')+'</article>').join('')||'<div class="empty">'+(view==='stars'&&!Object.keys(saved).length?'Select ☆ next to a sound to add it here.':'No matches. Try a shorter search or clear filters.')+'</div>';
 $('page').textContent=(page+1)+' / '+Math.max(1,pages);$('prev').disabled=page<=0;$('next').disabled=page+1>=pages;
 $('export').disabled=!all.some(e=>saved[e.sha256]);
}
function reset(){for(let s of ['search','pack','terms','sort'])$(s).value='';cat='';page=0}
function changeView(v,c=''){view=v;reset();cat=c;render();window.scrollTo(0,0)}
$('views').onclick=ev=>{const b=ev.target.closest('button');if(b)changeView(b.dataset.view)};
$('cats').onclick=ev=>{const b=ev.target.closest('button');if(b)changeView('library',cat===b.dataset.cat?'':b.dataset.cat)};
$('pack').innerHTML='<option value="">All packs</option>'+Object.keys(checks.packs).sort().map(g=>'<option>'+safe(g)+'</option>').join('');
$('clear').onclick=()=>{reset();render(true)};
$('search').oninput=()=>render(true);for(const id of ['pack','terms','sort'])$(id).onchange=()=>render(true);
for(let [id,step] of [['prev',-1],['next',1]])$(id).onclick=()=>{page+=step;render();window.scrollTo(0,0)};
function settings(){return {speed:+$('speed').value,level:+$('gain').value,mark:mark}}
function persist(){try{localStorage.setItem(key,JSON.stringify(saved))}catch{$('status').textContent='Session only'}}
function remember(){if(curr>=0&&saved[all[curr].sha256]){saved[all[curr].sha256]=settings();persist()}}
function star(e){if(saved[e.sha256])delete saved[e.sha256];else saved[e.sha256]=curr===e.i?settings():{speed:1,level:60,mark:-1};persist();render()}
function adjust(){A.volume=+$('gain').value/100;A.playbackRate=+$('speed').value;A.preservesPitch=false}
$('gain').oninput=$('speed').onchange=()=>{adjust();remember()};
function redraw(){
 $('play').textContent=A.paused?'▶':'Ⅱ';
 document.querySelectorAll('.item').forEach(n=>{let on=+n.dataset.i===curr;n.classList.toggle('active',on);n.querySelector('.listen').textContent=(on&&!A.paused)?'Ⅱ':'▶';n.querySelectorAll('[data-m]').forEach(b=>b.classList.toggle('on',on&&+b.dataset.m===mark))})
}
function tick(){if(curr<0)return;let t=A.currentTime;
 if(t>=stop&&mark>=0&&!A.paused){if($('loop').checked)A.currentTime=start;else{A.pause();A.currentTime=start;}}
 $('position').value=t;$('time').textContent=t.toFixed(2)+' / '+all[curr].duration.toFixed(2);
 if(!A.paused)requestAnimationFrame(tick)
}
async function resume(){
 if(curr<0)return;
 let check=++serial;adjust();
 if(A.currentTime<start||A.currentTime>=stop-.005||A.ended)A.currentTime=start;
 try{await A.play();if(check===serial){$('status').textContent=mark>=0?'Marked excerpt':'Preview only';redraw();tick()}}
 catch(err){if(check===serial&&err.name!=='AbortError')$('status').textContent='Try Open file'}
}
let localBlob=null;
async function choose(idx,m=-1){
 if(curr===idx&&mark===m){if(!A.paused){A.pause();return}if(m>=0)A.currentTime=start;resume();return}
 A.pause();let e=all[idx];curr=idx;mark=m;start=m<0?0:e.marks[m][0];stop=m<0?e.duration:e.marks[m][1];
 if(view==='stars'&&saved[e.sha256]){$('speed').value=saved[e.sha256].speed;$('gain').value=saved[e.sha256].level}
 $('badge').textContent=e.ref?'Reference only · Permission unverified':tag(e)+'  /  '+e.artist;
 $('title').textContent=m<0?e.title:e.marks[m][2]+'  ·  '+e.title;
 $('details').textContent=e.format+' · '+e.sample_rate/1000+' kHz · '+(e.channels===1?'Mono':e.channels===2?'Stereo':e.channels+' ch')+' · '+e.peak_dbfs+' dBFS peak';
 $('links').innerHTML='<a href="'+address(e)+'" target="_blank" rel="noopener">Open file ↗</a><a href="'+safe(e.source)+'" rel="noopener" target="_blank">Source ↗</a><button id="copy">Copy path</button>';
 $('copy').onclick=async()=>{let p=decodeURIComponent(new URL(address(e),location.href).pathname).replace(/^\/([A-Za-z]:)/,'$1');if(location.protocol!=='file:')p=e.path;try{await navigator.clipboard.writeText(p);$('copy').textContent='Copied'}catch{prompt('File path',p)}};
 $('wave').innerHTML=waveform(e);$('position').max=e.duration;$('play').disabled=true;remember();redraw();
 let task=++serial;
 A.onloadedmetadata=null;
 if(localBlob){URL.revokeObjectURL(localBlob);localBlob=null}
 let src=address(e);
 if(location.protocol==='http:'||location.protocol==='https:'){
  try{const file=await fetch(src);if(!file.ok)throw Error();const buffer=await file.blob();if(task!==serial)return;localBlob=URL.createObjectURL(buffer);src=localBlob}
  catch{if(task!==serial)return}
 }
 A.onloadedmetadata=()=>{if(task!==serial)return;A.onloadedmetadata=null;$('play').disabled=false;A.currentTime=start;resume()};
 A.onerror=()=>{$('status').textContent='Try Open file'};
 A.src=src;A.load()
}
$('results').onclick=e=>{const row=e.target.closest('article');if(!row)return;const i=+row.dataset.i;
 if(e.target.closest('.star')){star(all[i]);return}
 const b=e.target.closest('[data-m]');choose(i,b?+b.dataset.m:view==='stars'?(saved[all[i].sha256]?.mark??-1):-1)};
$('position').oninput=()=>{if(curr<0)return;let t=+$('position').value;
 if(t<start||t>=stop){start=0;stop=all[curr].duration;mark=-1;$('title').textContent=all[curr].title;$('status').textContent='Preview only';redraw()}
 A.currentTime=t;$('time').textContent=t.toFixed(2)+' / '+all[curr].duration.toFixed(2)};
A.onpause=redraw;A.onended=()=>{if($('loop').checked){A.currentTime=start;resume()}else{A.currentTime=start;$('position').value=start;redraw()}};
$('play').onclick=()=>A.paused?resume():A.pause();
$('export').onclick=()=>{
 const rows=[['Title','Path','In (s)','Out (s)','Preview speed','Preview level %','Use','Source','License']];
 for(const e of all){const s=saved[e.sha256];if(s){const m=e.marks[s.mark];rows.push([m?m[2]:e.title,e.path,m?m[0]:0,m?m[1]:e.duration,s.speed,s.level,tag(e),e.source,e.license])}}
 const data=rows.map(row=>row.map(s=>'"'+String(s).replace(/"/g,'""')+'"').join(',')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+data],{type:'text/csv;charset=utf-8'}));a.download='Fight sounds.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)};
document.addEventListener('keydown',e=>{if(e.target.matches('input,select,button,a'))return;
 if(e.code==='Space'){e.preventDefault();$('play').click()}
 if(e.key==='/'){e.preventDefault();$('search').focus()}
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();let j=filtered.findIndex(t=>t.i===curr);let n=j<0?0:j+(e.key==='ArrowDown'?1:-1);if(filtered[n]){page=Math.floor(n/size);render();choose(filtered[n].i);document.querySelector('.item.active')?.scrollIntoView({block:'nearest'})}}
});
function openSection(){
 const [section,query]=location.hash.slice(1).split('/');
 changeView(section==='blooodyuki'?'yuki':section==='elderwick'?'refs':'library');
 if(section==='cc0')$('terms').value='cc0';
 if(query){try{$('search').value=decodeURIComponent(query)}catch{$('search').value=''}}
 if(query||section==='cc0')render(true);
}
window.addEventListener('hashchange',openSection);openSection();adjust();
