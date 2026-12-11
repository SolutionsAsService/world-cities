(function(){
 const $=id=>document.getElementById(id);
 const q=$('q'),cs=$('country'),rs=$('region'),so=$('sort'),chips=$('chips'),sum=$('sum'),rows=$('rows'),more=$('more'),csv=$('csv'),reset=$('reset');
 const S={q:'',cont:new Set(),country:'',region:'',sort:'name',lim:100};
 let D,res=[],cIdx={};
 const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-');
 const fmt=n=>n.toLocaleString('en-US');
 function readHash(){
  const p=new URLSearchParams(location.hash.slice(1));
  S.q=p.get('q')||'';S.country=p.get('country')||'';S.region=p.get('region')||'';S.sort=p.get('sort')||'name';
  S.cont=new Set((p.get('continent')||'').split(',').filter(Boolean));S.lim=100;
  if(S.country&&!(S.country in cIdx))S.country='';
 }
 function writeHash(){
  const p=new URLSearchParams();
  if(S.q)p.set('q',S.q);if(S.cont.size)p.set('continent',[...S.cont].join(','));if(S.country)p.set('country',S.country);
  if(S.region)p.set('region',S.region);if(S.sort!=='name')p.set('sort',S.sort);
  const h=p.toString();history.replaceState(null,'',location.pathname+(h?'#'+h:''));
 }
 function syncControls(){
  q.value=S.q;so.value=S.sort;cs.value=S.country;fillRegions();rs.value=S.region;
  chips.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',S.cont.has(b.dataset.c)));
 }
 function fillRegions(){
  rs.length=1;const ci=S.country?cIdx[S.country]:-1;rs.disabled=ci<0;
  if(ci<0){S.region='';return}
  const seen=new Set();D.regions.forEach(([c,name])=>{if(c===ci&&name&&!seen.has(name)){seen.add(name);rs.add(new Option(name,name))}});
  if(S.region&&!seen.has(S.region))S.region='';
 }
 function run(){
  const t=WC.fold(S.q.trim()),ci=S.country?cIdx[S.country]:-1;
  const cc=new Array(6).fill(0);res=[];
  const reg=D.regions,ctry=D.countries;
  for(let i=0;i<D.total;i++){
   const rg=reg[D.r[i]],cn=rg[0];
   if(ci>=0&&cn!==ci)continue;if(S.region&&rg[1]!==S.region)continue;
   if(t&&D.f[i].indexOf(t)<0)continue;
   const k=ctry[cn][1];cc[k]++;
   if(S.cont.size&&!S.cont.has(D.continents[k]))continue;
   res.push(i);
  }
  const key=S.sort;
  if(key==='country')res.sort((a,b)=>ctry[reg[D.r[a]][0]][0].localeCompare(ctry[reg[D.r[b]][0]][0])||a-b);
  else if(key==='region')res.sort((a,b)=>reg[D.r[a]][1].localeCompare(reg[D.r[b]][1])||a-b);
  else if(key==='id')res.sort((a,b)=>D.id[a]-D.id[b]);
  chips.querySelectorAll('button').forEach(b=>b.querySelector('span').textContent=fmt(cc[D.continents.indexOf(b.dataset.c)]));
  draw();
 }
 function draw(){
  const reg=D.regions,ctry=D.countries,frag=document.createDocumentFragment(),n=Math.min(S.lim,res.length);
  for(let j=0;j<n;j++){
   const i=res[j],rg=reg[D.r[i]],c=ctry[rg[0]];
   const li=document.createElement('li'),a=document.createElement('a');
   a.href='https://www.geonames.org/'+D.id[i];a.target='_blank';a.rel='noopener noreferrer';a.className='c-'+slug(D.continents[c[1]]);
   a.innerHTML='<span class="n"></span><span class="p"></span><span class="k"><i></i><em></em></span><span class="id"></span>';
   a.children[0].textContent=D.n[i];a.children[1].textContent=(rg[1]?rg[1]+', ':'')+c[0];
   a.querySelector('em').textContent=D.continents[c[1]];a.children[3].textContent=D.id[i];
   a.setAttribute('aria-label',D.n[i]+', '+(rg[1]?rg[1]+', ':'')+c[0]+', on GeoNames (opens new tab)');
   li.appendChild(a);frag.appendChild(li);
  }
  rows.replaceChildren(frag);
  const cts=new Set();res.forEach(i=>cts.add(D.regions[D.r[i]][0]));
  sum.innerHTML='<b>'+fmt(res.length)+'</b> of '+fmt(D.total)+' cities in <b>'+cts.size+'</b> '+(cts.size===1?'country':'countries')+(res.length>n?' · showing first '+fmt(n):'');
  more.hidden=res.length<=n;more.textContent='Show '+Math.min(100,res.length-n)+' more';
  csv.hidden=!res.length;
  reset.hidden=!(S.q||S.cont.size||S.country||S.region);
  if(!res.length)rows.innerHTML='<li style="padding:24px 8px;color:#5c5546">No city matches. Try fewer letters or clear a filter.</li>';
 }
 function toCSV(){
  const e=s=>/[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;
  const out=['name,country,subcountry,geonameid'];
  res.forEach(i=>{const rg=D.regions[D.r[i]];out.push([D.n[i],D.countries[rg[0]][0],rg[1],D.id[i]].map(e).join(','))});
  const b=new Blob(['﻿'+out.join('\n')+'\n'],{type:'text/csv;charset=utf-8'}),a=document.createElement('a');
  a.href=URL.createObjectURL(b);a.download='world-cities-selection.csv';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
 }
 let tm;q.addEventListener('input',()=>{clearTimeout(tm);tm=setTimeout(()=>{S.q=q.value;S.lim=100;writeHash();if(D)run()},120)});
 cs.addEventListener('change',()=>{S.country=cs.value;S.region='';fillRegions();S.lim=100;writeHash();run()});
 rs.addEventListener('change',()=>{S.region=rs.value;S.lim=100;writeHash();run()});
 so.addEventListener('change',()=>{S.sort=so.value;S.lim=100;writeHash();run()});
 more.addEventListener('click',()=>{const was=Math.min(S.lim,res.length);S.lim+=100;draw();const a=rows.children[was]&&rows.children[was].querySelector('a');if(a)a.focus()});csv.addEventListener('click',toCSV);
 reset.addEventListener('click',()=>{S.q='';S.cont.clear();S.country='';S.region='';S.lim=100;syncControls();writeHash();run()});
 addEventListener('hashchange',()=>{if(!D)return;readHash();syncControls();run()});
 WC.load().then(d=>{
  D=d;d.countries.forEach((c,i)=>cIdx[c[0]]=i);
  const og={};d.continents.forEach(c=>{const g=document.createElement('optgroup');g.label=c;og[c]=g;cs.appendChild(g)});
  d.countries.forEach(([n,k])=>og[d.continents[k]].appendChild(new Option(n,n)));
  d.continents.forEach(c=>{const b=document.createElement('button');b.type='button';b.className='chip c-'+slug(c);b.dataset.c=c;b.setAttribute('aria-pressed','false');
   b.innerHTML='<i></i><b></b><span></span>';b.querySelector('b').textContent=c;
   b.addEventListener('click',()=>{S.cont.has(c)?S.cont.delete(c):S.cont.add(c);b.setAttribute('aria-pressed',S.cont.has(c));S.lim=100;writeHash();run()});chips.appendChild(b)});
  readHash();syncControls();run();
 }).catch(()=>{sum.innerHTML='Could not load the data. <a href="data/world-cities.csv">Download the CSV</a> instead.'});
})();
