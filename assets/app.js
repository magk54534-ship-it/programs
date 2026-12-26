
let all=[],activeCat="전체",query="";
fetch("programs.json").then(r=>r.json()).then(d=>{all=d;renderFilters();render();});
function renderFilters(){
 const cats=["전체",...new Set(all.map(p=>p.cat))];
 document.getElementById("filters").innerHTML=cats.map(c=>{
  const n=c==="전체"?all.length:all.filter(p=>p.cat===c).length;
  return `<button type="button" data-cat="${c}" aria-pressed="${c===activeCat}">${c} ${n}</button>`}).join("");
 document.querySelectorAll("#filters button").forEach(b=>b.addEventListener("click",()=>{
  activeCat=b.dataset.cat;
  document.querySelectorAll("#filters button").forEach(x=>x.setAttribute("aria-pressed",String(x.dataset.cat===activeCat)));
  render();}));
}
function render(){
 const list=all.filter(p=>(activeCat==="전체"||p.cat===activeCat)&&(p.name+p.desc+p.cat+p.tags.join(" ")).toLowerCase().includes(query));
 document.getElementById("result-count").textContent=list.length+" / "+all.length;
 document.getElementById("grid").innerHTML=list.map(p=>`
 <article class="row"><div><h3>${p.name}</h3><p>${p.desc}</p>
 <div class="meta"><b>${p.cat}</b> · v${p.version} · ${p.tags.join(" · ")}</div></div>
 <a class="dl" href="${p.url}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11"/><path d="m6.5 10.5 5.5 5.5 5.5-5.5"/><path d="M4 20h16"/></svg>다운로드</a></article>`).join("")||`<p class="empty">검색 결과 없음</p>`;
}
document.getElementById("search").addEventListener("input",e=>{query=e.target.value.trim().toLowerCase();render();});
