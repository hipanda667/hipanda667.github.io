# hipanda667.github.io

Personal academic homepage and research notes of **Fangchuan Wang (王方川)** — Xinjiang University / Former Embodied AI Research Intern at SJTU RhOS Lab.

## Structure

- `data/site.json` — Profile, news, publications (with BibTeX), experience, projects, education, and skills.
- `content/notes/*.md` — Curated English academic research notes (YAML frontmatter + Markdown + KaTeX math).
- `scripts/build.py` — Zero-dependency Python static site generator (`index.html`, `cv.html`, `notes/`).
- `scripts/sync_xhs.py` — Syncs Xiaohongshu profile and note index via `xiaohongshu-cli`.
- `assets/` — Stylesheet, minimal JS, and verified local images.

## Local Build & Preview

```bash
python3 scripts/build.py
python3 -m http.server 8000
```

Then open `http://localhost:8000`.

## Deploy to GitHub Pages

1. Create a public GitHub repository named **`hipanda667.github.io`** under `https://github.com/hipanda667`.
2. Push this directory to `main`.
3. In repository **Settings → Pages**, set **Source** to `Deploy from a branch` → `main` / `/ (root)`.
4. Your site will be live at `https://hipanda667.github.io/`.
