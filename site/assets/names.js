(function(){
 const q=document.getElementById('q'),out=document.getElementById('out'),hits=document.getElementById('hits');let D;
 function run(){
  const t=WC.fold(q.value.trim());hits.replaceChildren();if(!D||!t){out.textContent='';return}
  const idx=[];for(let i=0;i<D.total;i++)if(D.f[i]===t)idx.push(i);
  const cs=new Set(idx.map(i=>D.regions[D.r[i]][0]));
  out.textContent=idx.length?`“${q.value.trim()}” is the name of ${idx.length} ${idx.length===1?'city':'cities'} in ${cs.size} ${cs.size===1?'country':'countries'}.`:'No city has exactly that name.';
  idx.slice(0,60).forEach(i=>{const rg=D.regions[D.r[i]],li=document.createElement('li'),a=document.createElement('a');
   a.href='https://www.geonames.org/'+D.id[i];a.target='_blank';a.rel='noopener noreferrer';
   a.textContent=D.n[i]+' · '+(rg[1]?rg[1]+', ':'')+D.countries[rg[0]][0];li.appendChild(a);hits.appendChild(li)});
 }
 q.addEventListener('input',()=>{if(!D){out.textContent='Loading…';WC.load().then(d=>{D=d;run()})}else run()});
})();
