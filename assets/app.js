const ICONS = {
  "Minecraft 모드": "i-cube",
  "파일 도구": "i-file",
  "텍스트·개발": "i-text",
  "이미지·시스템": "i-image",
  "일상·공부": "i-home",
  "계산·재미": "i-calc",
  "AI 스킬": "i-spark",
};
let all = [];
let activeCat = "전체";
let query = "";

fetch("programs.json")
  .then((r) => r.json())
  .then((d) => { all = d; renderFilters(); render(); });

function renderFilters() {
  const cats = ["전체", ...new Set(all.map((p) => p.cat))];
  document.getElementById("filters").innerHTML = cats.map((c) => {
    const n = c === "전체" ? all.length : all.filter((p) => p.cat === c).length;
    return `<button type="button" data-cat="${c}" aria-pressed="${c === activeCat}">${c} ${n}</button>`;
  }).join("");
  document.querySelectorAll("#filters button").forEach((b) => {
    b.addEventListener("click", () => {
      activeCat = b.dataset.cat;
      document.querySelectorAll("#filters button").forEach((x) =>
        x.setAttribute("aria-pressed", String(x.dataset.cat === activeCat)));
      render();
    });
  });
}

function render() {
  const list = all.filter((p) =>
    (activeCat === "전체" || p.cat === activeCat) &&
    (p.name + p.desc + p.cat + p.tags.join(" ")).toLowerCase().includes(query));
  document.getElementById("result-count").textContent = list.length + " / " + all.length + " items";
  document.getElementById("grid").innerHTML = list.map((p) => `
<article class="card">
  <div class="card-top">
    <span class="cat-icon"><svg class="icon" aria-hidden="true"><use href="#${ICONS[p.cat] || "i-file"}"/></svg></span>
    <span class="ver">${p.cat} · v${p.version}</span>
  </div>
  <h3>${p.name}</h3>
  <p>${p.desc}</p>
  <div class="tags">${p.tags.map((t) => `<span class="tag">${t}</span>`).join("")}</div>
  <a class="dl" href="${p.url}"${p.url === "#" ? ` onclick="alert('다운로드 링크 준비 중이에요.');return false"` : ""}><svg class="icon" aria-hidden="true"><use href="#i-download"/></svg>${p.file} 다운로드</a>
</article>`).join("") || `<p class="empty">검색 결과 없음</p>`;
}

document.getElementById("search").addEventListener("input", (e) => {
  query = e.target.value.trim().toLowerCase();
  render();
});
