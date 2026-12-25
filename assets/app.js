let all=[];
fetch("programs.json").then(r=>r.json()).then(d=>{all=d;render(d)});
function render(list){document.getElementById("grid").innerHTML=list.map(p=>`
<article class="card"><h3>${p.name}</h3><div class="ver">${p.cat} · v${p.version}</div>
<p>${p.desc}</p><div>${p.tags.map(t=>`<span class="tag">${t}</span>`).join("")}</div>
<a class="dl" href="${p.url}" ${p.url==="#"?'onclick="alert(\'다운로드 링크 준비 중이에요.\');return false"':""}>⬇ ${p.file} 다운로드</a></article>`).join("")||"<p>검색 결과 없음</p>"}
document.getElementById("search").addEventListener("input",e=>{const q=e.target.value.toLowerCase();
render(all.filter(p=>(p.name+p.desc+p.tags.join(" ")).toLowerCase().includes(q)))});