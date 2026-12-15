// Logique de l'interface web TechCrunch Scraper : appels à l'API et affichage

const PAGE_SIZE = 12;

// Noms lisibles des catégories (le nom technique vient de l'URL TechCrunch)
const CATEGORY_LABELS = {
  "artificial-intelligence": "IA", "apps": "Apps", "biotech-health": "Biotech & Santé",
  "climate": "Climat", "commerce": "Commerce", "cryptocurrency": "Crypto",
  "enterprise": "Entreprise", "fintech": "Fintech", "fundraising": "Levées de fonds",
  "gadgets": "Gadgets", "gaming": "Jeux vidéo", "government-policy": "Politique",
  "hardware": "Matériel", "media-entertainment": "Médias", "privacy": "Vie privée",
  "robotics": "Robotique", "security": "Sécurité", "social": "Réseaux sociaux",
  "space": "Espace", "startups": "Startups", "transportation": "Transport", "venture": "Capital-risque",
};
const label = (name) => CATEGORY_LABELS[name] || name;

// État de la page, synchronisé avec l'URL (on peut partager un lien filtré)
const params = new URLSearchParams(location.search);
const state = {
  category: params.get("category") || "",
  search: params.get("search") || "",
  sort: params.get("sort") === "asc" ? "asc" : "desc",
  page: Math.max(1, parseInt(params.get("page"), 10) || 1),
  total: 0,
};

const $ = (id) => document.getElementById(id);
const els = {
  search: $("search"), sort: $("sort"), chips: $("chips"), results: $("results"),
  info: $("results-info"), prev: $("prev"), next: $("next"), pageInfo: $("page-info"),
};

// Les dates sont stockées en UTC : on les affiche dans le fuseau du visiteur
const formatDate = (value) => value
  ? new Date(value + "Z").toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" })
  : "Date inconnue";

const escapeHtml = (text) => String(text ?? "").replace(/[&<>"']/g, (c) => (
  { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
));

function updateUrl() {
  const p = new URLSearchParams();
  if (state.category) p.set("category", state.category);
  if (state.search) p.set("search", state.search);
  if (state.sort !== "desc") p.set("sort", state.sort);
  if (state.page > 1) p.set("page", state.page);
  history.replaceState(null, "", p.toString() ? "?" + p : location.pathname);
}

// ---------- Catégories et statistiques ----------
async function loadCategories() {
  const response = await fetch("/categories");
  const categories = await response.json();
  const total = categories.reduce((sum, c) => sum + c.article_count, 0);

  $("stat-articles").textContent = total;
  $("stat-categories").textContent = categories.length;

  const chip = (value, text, count) => {
    const pressed = state.category === value;
    return `<button type="button" class="chip" data-category="${escapeHtml(value)}" aria-pressed="${pressed}">
      ${escapeHtml(text)} <span class="count">${count}</span></button>`;
  };
  const sorted = [...categories].sort((a, b) => label(a.name).localeCompare(label(b.name), "fr"));
  els.chips.innerHTML = chip("", "Toutes", total) +
    sorted.map((c) => chip(c.name, label(c.name), c.article_count)).join("");
}

async function loadLatest() {
  const response = await fetch("/articles?limit=1&sort=desc");
  const [latest] = await response.json();
  $("stat-latest").textContent = latest ? formatDate(latest.published_at) : "–";
}

// ---------- Articles ----------
function showSkeleton() {
  els.results.innerHTML = `<div class="grid">${'<div class="skeleton"></div>'.repeat(6)}</div>`;
}

function renderArticles(articles) {
  if (articles.length === 0) {
    els.results.innerHTML = `<div class="state"><h2>Aucun article trouvé</h2>
      <p>Essayez un autre mot-clé ou une autre catégorie.</p></div>`;
    return;
  }
  els.results.innerHTML = `<ul class="grid">${articles.map((a) => `
    <li>
      <article class="card">
        <span class="tag">${escapeHtml(label(a.category))}</span>
        <h2><a href="${escapeHtml(a.url)}" target="_blank" rel="noopener">${escapeHtml(a.title)}</a></h2>
        <div class="meta">
          <span class="author">${escapeHtml(a.author || "Auteur inconnu")}</span>
          <time datetime="${escapeHtml(a.published_at || "")}">${formatDate(a.published_at)}</time>
        </div>
      </article>
    </li>`).join("")}</ul>`;
}

function renderPagination() {
  const pages = Math.max(1, Math.ceil(state.total / PAGE_SIZE));
  els.pageInfo.textContent = `Page ${state.page} sur ${pages}`;
  els.prev.disabled = state.page <= 1;
  els.next.disabled = state.page >= pages;

  const plural = state.total > 1 ? "s" : "";
  const where = state.category ? ` dans <strong>${escapeHtml(label(state.category))}</strong>` : "";
  const what = state.search ? ` pour « <strong>${escapeHtml(state.search)}</strong> »` : "";
  els.info.innerHTML = `<strong>${state.total}</strong> article${plural}${where}${what}`;
}

async function loadArticles() {
  updateUrl();
  showSkeleton();

  const query = new URLSearchParams({
    limit: PAGE_SIZE,
    offset: (state.page - 1) * PAGE_SIZE,
    sort: state.sort,
  });
  if (state.category) query.set("category", state.category);
  if (state.search) query.set("search", state.search);

  try {
    const response = await fetch("/articles?" + query);
    if (!response.ok) throw new Error(response.status);
    state.total = parseInt(response.headers.get("X-Total-Count"), 10) || 0;
    renderArticles(await response.json());
    renderPagination();
  } catch (error) {
    els.results.innerHTML = `<div class="state"><h2>Impossible de charger les articles</h2>
      <p>Vérifiez que l'API et la base MySQL sont démarrées.</p></div>`;
    els.info.textContent = "";
    els.pageInfo.textContent = "";
    els.prev.disabled = true;
    els.next.disabled = true;
  }
}

// ---------- Interactions ----------
els.chips.addEventListener("click", (event) => {
  const button = event.target.closest(".chip");
  if (!button) return;
  state.category = button.dataset.category;
  state.page = 1;
  els.chips.querySelectorAll(".chip").forEach((chip) =>
    chip.setAttribute("aria-pressed", chip === button ? "true" : "false"));
  loadArticles();
});

let searchTimer;
els.search.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {   // on attend la fin de la frappe
    state.search = els.search.value.trim();
    state.page = 1;
    loadArticles();
  }, 300);
});

els.sort.addEventListener("change", () => {
  state.sort = els.sort.value;
  state.page = 1;
  loadArticles();
});

const goToPage = (page) => {
  state.page = page;
  loadArticles();
  window.scrollTo({ top: document.querySelector(".toolbar").offsetTop, behavior: "smooth" });
};
els.prev.addEventListener("click", () => goToPage(state.page - 1));
els.next.addEventListener("click", () => goToPage(state.page + 1));

// ---------- Démarrage ----------
els.search.value = state.search;
els.sort.value = state.sort;
loadCategories().catch(() => {});
loadLatest().catch(() => {});
loadArticles();
