// Minimal academic homepage interactions: theme toggle, BibTeX drawer, and note topic filter
(function () {
  const root = document.documentElement;
  const saved = localStorage.getItem("theme");
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  const initial = saved || (prefersDark ? "dark" : "light");
  root.setAttribute("data-theme", initial);

  function updateToggleLabel(btn) {
    if (!btn) return;
    const isDark = root.getAttribute("data-theme") === "dark";
    btn.textContent = isDark ? "Light" : "Dark";
    btn.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
  }

  document.addEventListener("DOMContentLoaded", function () {
    const toggleBtn = document.getElementById("theme-toggle");
    updateToggleLabel(toggleBtn);
    if (toggleBtn) {
      toggleBtn.addEventListener("click", function () {
        const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        localStorage.setItem("theme", next);
        updateToggleLabel(toggleBtn);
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
