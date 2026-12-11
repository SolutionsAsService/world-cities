// Loads the columnar city data once; builds folded names.
window.WC=(function(){
 const fold=s=>s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
 let p;
 function load(){return p||(p=fetch('data/cities.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(d=>{
   d.f=d.n.map(fold);d.total=d.n.length;return d}))}
 return {load,fold};
})();
