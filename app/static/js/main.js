const languageFilter = document.getElementById("language-filter");
const sortBy = document.getElementById("sort-by");
const grid = document.getElementById("repo-grid");

function populateLanguageOptions() {
  const langs = new Set();
  document.querySelectorAll(".repo-card").forEach((card) => {
    const lang = card.dataset.language;
    if (lang) langs.add(lang);
  });
  [...langs].sort().forEach((lang) => {
    const opt = document.createElement("option");
    opt.value = lang;
    opt.textContent = lang;
    languageFilter.appendChild(opt);
  });
}

function renderRepos(repos) {
  if (repos.length === 0) {
    grid.innerHTML = "<p>No repositories match this filter.</p>";
    return;
  }

  grid.innerHTML = repos
    .map(
      (repo) => `
    <article class="repo-card" data-language="${repo.language || ""}">
      <h2><a href="${repo.url}" target="_blank" rel="noopener">${repo.name}</a></h2>
      <p class="repo-desc">${repo.description || "No description provided."}</p>
      <div class="repo-meta">
        ${repo.language ? `<span class="lang">${repo.language}</span>` : ""}
        <span class="stars">★ ${repo.stars}</span>
        <span class="forks">⑂ ${repo.forks}</span>
      </div>
    </article>`
    )
    .join("");
}

async function applyFilters() {
  const params = new URLSearchParams();
  if (languageFilter.value) params.set("language", languageFilter.value);
  params.set("sort_by", sortBy.value);

  const res = await fetch(`/api/repos?${params.toString()}`);
  if (!res.ok) {
    grid.innerHTML = "<p class='error'>Failed to load repos.</p>";
    return;
  }
  const data = await res.json();
  renderRepos(data.repos);
}

populateLanguageOptions();
languageFilter.addEventListener("change", applyFilters);
sortBy.addEventListener("change", applyFilters);
