/* The gallery is deliberately usable from a file:// URL with no server. */
'use strict';
(()=>{
const by=id=>document.getElementById(id);
const cases=catalog.cases;
const records=Object.entries(catalog.items);
const set=(id,v)=>{by(id).textContent=v;};
const press=(el,b)=>el.setAttribute('aria-pressed',String(b));
const make=(name,value,cls)=>{
 const n=document.createElement(name);
 if(value!==undefined)n.textContent=value;
 if(cls)n.className=cls;
 return n;
};
function icon(id){
 const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
 const use=document.createElementNS(svg.namespaceURI,"use");
 use.setAttribute("href","#"+id);
 svg.classList.add("icon");
 svg.setAttribute('aria-hidden','true');
 svg.append(use);
 return svg;
}
function anchor(url,label,cls,external=false){
 const a=make('a',label,cls);
 a.href=url;
 if(external){
  a.target='_blank'; a.rel='noopener noreferrer';
  a.append(icon('out'));
 }
 return a;
}
let index=0,round=0,lang="zh",gray=false,zoom=1;
const tabButtons=cases.map((c,i)=>{
 const b=make('button');
 b.append(make('span',String(i+1).padStart(2,'0')),document.createTextNode(c.label));
 b.onclick=()=>go(i);
 by('tabs').append(b);
 return b;
});
const rounds=Array.from({length:4},(_,i)=>{
 const b=make('button','R'+(i+1));
 b.title=['基础稿','结构试排','刻度与避让','期刊对照稿'][i];
 b.setAttribute('aria-label','第 '+(i+1)+' 轮　'+b.title);
 b.onclick=()=>{round=i;paint()};
 by('rounds').append(b);
 return b;
});
function go(i){
 index=(i+cases.length)%cases.length;
 if(location.hash==='#'+cases[index].key)route();
 else location.hash=cases[index].key;
}
function paint(){
 const c=cases[index],m=c.key==='mechanism',dir='examples/'+lang+'/',k=c.key;
 document.title=c.title+' · Geology Image';
 tabButtons.forEach((b,i)=>press(b,i===index));
 rounds.forEach((b,i)=>press(b,i===round));
 by('rounds').hidden=m;
 set('plateNo',String(index+1).padStart(2,'0')+'   /   '+c.en);
 set('headText',c.title);
 set('question',c.principle);
 set('beforeTitle',m?'图像版':'试排');
 set('doneTitle',m?'参数版':'定稿　R5');
 set('spec',lang==='zh'?'中文  ·  180 mm':'English  ·  183 mm');
 by('draft').src=m?'media/flow-concept.png':'examples/rounds/r'+(round+1)+'/'+k+'.png';
 by('draft').alt=c.title+' · '+(m?'图像版':'试排 R'+(round+1));
 by('final').src=dir+k+'.png';
 by('final').alt=c.title+' · '+by('doneTitle').textContent+' · '+lang;
 set('weak',c.steps[m?0:round]);set('strong',c.steps.at(-1));
 set('takeaway',c.lesson);set('limit',c.limit);set('proof',c.proof);
 set('typeTag',m?'概念示意　/　非定量':'合成数据　/　示例');
 const files=[['SVG','svg'],['PDF','pdf'],['PNG','png'],['图注','caption.txt'],['核查记录','audit.json']].map(([label,ext])=>[label,dir+k+'.'+ext]);
 if(!m)files.push(['数据表',dir+'inputs/'+k+'.csv'],['绘图配置',dir+'inputs/'+k+'.json']);
 else files.push(['图像版 PNG','media/flow-concept.png']);
 by('files').replaceChildren(...files.map(([label,url])=>{
  const link=anchor(url,label);
  link.download=url.split('/').pop();link.title=link.download;
  return link;
 }));
 by('refs').replaceChildren(...c.refs.map((r,i)=>{
  const link=anchor(r.url,r.name+' · 图 '+r.fig,'ref',true);
  link.append(make('span',c.observe[i]));link.title=r.url;
  return link;
 }));
 const fmt=v=>c.metric==='aspect'?v.toFixed(2):(v*100).toFixed(1)+'%';
 const stat=c.ratio+(c.metric==='aspect'?'':'像素')+'　'+(m?'参数版':'中文定稿')+' '+fmt(c.numbers.at(-1))+'　同类中位数 '+fmt(c.median);
 set('metric',stat);
 set('reason',c.meaning);
 set('more','查阅同类 '+c.n+' 张图的出处');
 by('more').append(icon('arrow'));
 set('nextCase','下一张　'+cases[(index+1)%cases.length].label);
 by('nextCase').append(icon('arrow'));
 set('tip',c.hint);
 press(by('zh'),lang==='zh');press(by('en'),lang==='en');
}
by('zh').onclick=()=>{lang='zh';paint()};
by('en').onclick=()=>{lang='en';paint()};
by('gray').onclick=()=>{
 gray=!gray;document.body.classList.toggle('gray',gray);press(by('gray'),gray);
 by('grayNote').hidden=!gray;
};
by('nextCase').onclick=()=>go(index+1);
function real(lang){
 for(const [id,key,files] of [['obsLog','well','logFiles'],['obsCross','scatter','crossFiles']]){
  const prefix='examples/observed/',dir=prefix+lang+'/'+key;
  by(id).src=dir+'.png';
  const outputs=[['SVG',dir+'.svg'],['PDF',dir+'.pdf'],['PNG',dir+'.png'],['图注',dir+'.caption.txt'],['核查',dir+'.audit.json'],['数据表',prefix+'inputs/'+key+'.csv'],['配置',prefix+'inputs/'+key+'.json'],['初稿',prefix+'initial/'+key+'.png']];
  by(files).replaceChildren(...outputs.map(([label,url])=>{
   const a=anchor(url,label);a.download=(label==='初稿'?'initial-':'')+url.split('/').pop();return a;
  }));
 }
 press(by('obsZh'),lang==='zh');press(by('obsEn'),lang==='en');
}
by('obsZh').onclick=()=>real('zh');
by('obsEn').onclick=()=>real('en');
by('showObs').onclick=()=>{location.hash='observed'};
by('showIndex').onclick=()=>{location.hash='index'};
by('showAtlas').onclick=()=>go(index);
by('more').onclick=()=>{location.hash='index/'+cases[index].key};
function scale(z){
 zoom=Math.max(1,Math.min(5,z));
 const box=by('viewport'),im=by('big'),p=box.clientWidth-22,q=box.clientHeight-22;
 if(!im.naturalWidth||!p||!q)return;
 const factor=Math.min(p/im.naturalWidth,q/im.naturalHeight)*zoom;
 im.width=Math.round(im.naturalWidth*factor);im.height=Math.round(im.naturalHeight*factor);
 im.classList.toggle('scaled',zoom!==1);
 by('zoomOut').disabled=zoom===1;by('zoomIn').disabled=zoom===5;
 set('fit',zoom===1?'适应':Math.round(zoom*100)+'%');
 box.scrollLeft=(box.scrollWidth-box.clientWidth)/2;
 box.scrollTop=(box.scrollHeight-box.clientHeight)/2;
}
async function inspect(id){
 const source=by(id);by('big').src=source.src;by('big').alt=source.alt;
 set('bigTitle',source.alt);by('viewer').showModal();
 await by('big').decode();
 scale(1);
}
for(const id of ['imgA','largeA'])by(id).onclick=()=>inspect('draft');
for(const id of ['logPlate','growLog'])by(id).onclick=()=>inspect('obsLog');
for(const id of ['crossPlate','growCross'])by(id).onclick=()=>inspect('obsCross');
for(const id of ['imgB','largeB'])by(id).onclick=()=>inspect('final');
by('big').onclick=()=>scale(zoom===1?2:1);
by('fit').onclick=()=>scale(1);
by('close').onclick=()=>by('viewer').close();
by('zoomIn').onclick=()=>scale(zoom+.5);
by('zoomOut').onclick=()=>scale(zoom-.5);
window.addEventListener('resize',()=>{if(by('viewer').open)scale(zoom)});
window.addEventListener('keydown',e=>{
 if(by('viewer').open||e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||by('art').hidden)return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  e.preventDefault();go(index+(e.key==='ArrowRight'?1:-1));
 }
});
function select(id,zero,data){
 by(id).add(new Option(zero,''));
 for(const [k,v] of data)by(id).add(new Option(v,k));
 by(id).onchange=()=>filter();
}
select('kinds','全部图型',Object.entries(catalog.labels));
select('venues','全部期刊',Object.entries(catalog.journals));
select('years','全部年份',[...new Set(records.map(([,d])=>d[1]))].sort((a,b)=>b-a).map(t=>[t,t]));
let page=0,group=records;
const size=15;
function filter(){
 const q=by('query').value.trim().toLowerCase(),k=by('kinds').value,v=by('venues').value,y=by('years').value;
 group=records.filter(([n,[j,yr,doi,fig,kind]])=>{
  if((v&&j!==v)||(k&&kind!==k)||(y&&yr!==+y))return false;
  if(q.startsWith('#'))return n===q.slice(1);
  return !q||[j,catalog.journals[j],doi,catalog.labels[kind],kind].some(s=>s.toLowerCase().includes(q));
 });
 page=0;list();
}
function list(){
 const counts=new Set(group.map(([,r])=>r[2].toLowerCase()));
 set('matches',group.length.toLocaleString('en-US')+' 张主图　·　'+counts.size+' 篇论文');
 const pages=Math.ceil(group.length/size);
 by('rows').replaceChildren(...group.slice(page*size,(page+1)*size).map(([n,[j,y,d,f,k]])=>{
  const row=make('tr');
  for(const val of ['#'+n,catalog.labels[k],catalog.journals[j],y,'图 '+f])row.append(make('td',val));
  const td=make('td');td.append(anchor('https://doi.org/'+d,d,'',true));row.append(td);return row;
 }));
 by('empty').hidden=group.length>0;
 by('prev').disabled=page===0;by('next').disabled=page>=pages-1;
 set('pageN',(pages?page+1:0)+' / '+pages);
}
by('query').oninput=filter;
function reset(k=''){
 for(const id of ['query','years','venues'])by(id).value='';
 by('kinds').value=k;filter();
}
by('clear').onclick=()=>reset();
for(const id of ['prev','next'])by(id).onclick=()=>{
 page+=id==='prev'?-1:1;list();by('indexline').scrollIntoView({block:'start'});
};
function route(){
 if(by('viewer').open)by('viewer').close();
 const [key,category]=location.hash.slice(1).split('/'),lib=key==='index';
 const obs=key==='observed';
 by('library').hidden=!lib;by('observed').hidden=!obs;by('art').hidden=lib||obs;
 document.body.classList.toggle('gray',gray&&!obs);
 press(by('showIndex'),lib);press(by('showObs'),obs);press(by('showAtlas'),!lib&&!obs);
 if(obs){
  document.title='公开实测图件 · Geology Image';real(lang);
 }else if(lib){
  document.title='期刊图件索引 · Geology Image';
  reset(Object.hasOwn(catalog.labels,category)?category:'');
 }else{
  index=Math.max(0,cases.findIndex(c=>c.key===key));paint();
 }
 window.scrollTo(0,0);
}
window.addEventListener('hashchange',route);route();
})();