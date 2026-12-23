// Minimal academic homepage interactions: theme toggle, EN/ZH language toggle, BibTeX drawer, and note topic filter
(function () {
  const root = document.documentElement;

  // Theme init
  const savedTheme = localStorage.getItem("theme");
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  root.setAttribute("data-theme", savedTheme || (prefersDark ? "dark" : "light"));

  // Language init (supports ?lang=zh / ?lang=en override or localStorage; defaults to 'en')
  const params = new URLSearchParams(window.location.search);
  const urlLang = params.get("lang");
  const savedLang = localStorage.getItem("lang");
  const initialLang = (urlLang === "zh" || urlLang === "en") ? urlLang : (savedLang || "en");
  root.setAttribute("data-lang", initialLang);

  function updateThemeLabel(btn) {
    if (!btn) return;
    const isDark = root.getAttribute("data-theme") === "dark";
    const isZh = root.getAttribute("data-lang") === "zh";
    btn.textContent = isDark ? (isZh ? "浅色" : "Light") : (isZh ? "深色" : "Dark");
    btn.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
  }

  function updateLangLabel(btn) {
    if (!btn) return;
    const isZh = root.getAttribute("data-lang") === "zh";
    btn.textContent = isZh ? "EN" : "中文";
    btn.setAttribute("aria-label", isZh ? "Switch to English" : "切换到中文");
  }

  document.addEventListener("DOMContentLoaded", function () {
    const themeBtn = document.getElementById("theme-toggle");
    const langBtn = document.getElementById("lang-toggle");
    updateThemeLabel(themeBtn);
    updateLangLabel(langBtn);

    if (themeBtn) {
      themeBtn.addEventListener("click", function () {
        const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        localStorage.setItem("theme", next);
        updateThemeLabel(themeBtn);
      });
    }

    if (langBtn) {
      langBtn.addEventListener("click", function () {
        const next = root.getAttribute("data-lang") === "zh" ? "en" : "zh";
        root.setAttribute("data-lang", next);
        localStorage.setItem("lang", next);
        updateLangLabel(langBtn);
        updateThemeLabel(themeBtn);
      });
    }

    // BibTeX toggles
    document.querySelectorAll("[data-bib-target]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const id = btn.getAttribute("data-bib-target");
        const box = document.getElementById(id);
        if (box) {
          box.classList.toggle("open");
        }
      });
    });

    // Note category filter
    const filterBtns = document.querySelectorAll("[data-filter]");
    const noteRows = document.querySelectorAll("[data-category]");
    if (filterBtns.length && noteRows.length) {
      filterBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          const cat = btn.getAttribute("data-filter");
          filterBtns.forEach(function (b) { b.classList.remove("active"); });
          btn.classList.add("active");
          noteRows.forEach(function (row) {
            const match = cat === "all" || row.getAttribute("data-category") === cat;
            row.style.display = match ? "" : "none";
          });
        });
      });
    }
  });
})();
