#!/usr/bin/env python3
"""Zero-dependency static site generator for hipanda667.github.io.

Reads:
  - data/site.json
  - content/notes/*.md

Outputs:
  - index.html
  - notes/index.html
  - notes/<slug>.html
  - cv.html
  - .nojekyll
"""

from __future__ import annotations

import html
import json
import os
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "site.json"
NOTES_SRC = ROOT / "content" / "notes"
NOTES_OUT = ROOT / "notes"


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse simple YAML-like frontmatter delimited by ---."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw_meta = text[4:end]
    body = text[end + 5 :].strip()
    meta: dict[str, Any] = {}
    for line in raw_meta.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val.startswith("[") and val.endswith("]"):
            try:
                meta[key] = json.loads(val)
            except json.JSONDecodeError:
                meta[key] = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
        elif val.lower() in ("true", "false"):
            meta[key] = val.lower() == "true"
        elif (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            meta[key] = val[1:-1]
        else:
            meta[key] = val
    return meta, body


def render_inline(text: str) -> str:
    """Render inline Markdown while preserving KaTeX $...$ math expressions."""
    # Protect inline code and math spans before escaping HTML
    placeholders: list[str] = []

    def hold(rendered: str) -> str:
        idx = len(placeholders)
        placeholders.append(rendered)
        return f"\x00PH{idx}\x00"

    # Inline code `...`
    def repl_code(m: re.Match[str]) -> str:
        return hold(f"<code>{html.escape(m.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # Display/inline math $$...$$ or $...$
    def repl_math(m: re.Match[str]) -> str:
        return hold(html.escape(m.group(0)))

    text = re.sub(r"\$\$[^$]+\$\$|\$(?!\s)([^$\n]+?)(?<!\s)\$", repl_math, text)

    # Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label = html.escape(m.group(1))
        url = html.escape(m.group(2), quote=True)
        extra = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        return hold(f'<a href="{url}"{extra}>{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)

    text = html.escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)

    for idx, val in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", val)
    return text


def render_markdown(md: str) -> str:
    """Convert clean academic Markdown (headings, lists, tables, blockquotes, math, code) to HTML."""
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Display math block $$...$$ on its own line
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            out.append(f"<p>{html.escape(stripped)}</p>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{render_inline(hm.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(bq))}</p></blockquote>")
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:\-|]+\|?$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f"<th>{render_inline(c)}</th>" for c in header_cells)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{render_inline(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            li_html = "".join(f"<li>{render_inline(x)}</li>" for x in items)
            out.append(f"<ul>{li_html}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            li_html = "".join(f"<li>{render_inline(x)}</li>" for x in items)
            out.append(f"<ol>{li_html}</ol>")
            continue

        # Paragraph
        para: list[str] = []
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", ">", "```", "$$"))
            and not re.match(r"^[-*]\s+", lines[i].strip())
            and not re.match(r"^\d+\.\s+", lines[i].strip())
        ):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para))}</p>")

    return "\n".join(out)


def page_shell(
    *,
    title: str,
    description: str,
    active_nav: str,
    body_html: str,
    site: dict[str, Any],
    prefix: str = "",
    use_katex: bool = False,
) -> str:
    katex_head = ""
    if use_katex:
        katex_head = """
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"
    onload="renderMathInElement(document.body, {delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]});"></script>"""

    def nav_cls(key: str) -> str:
        return ' class="active"' if active_nav == key else ""

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}assets/css/style.css">{katex_head}
  <script src="{prefix}assets/js/main.js" defer></script>
</head>
<body>
  <header class="site-header">
    <div class="nav-inner">
      <a class="site-brand" href="{prefix}index.html">{html.escape(site['site_title'])}<span class="cn-name">{html.escape(site['cn_name'])}</span></a>
      <nav class="nav-links" aria-label="Main navigation">
        <a href="{prefix}index.html#about"{nav_cls('about')}>About</a>
        <a href="{prefix}index.html#publications"{nav_cls('publications')}>Publications</a>
        <a href="{prefix}index.html#projects"{nav_cls('projects')}>Projects</a>
        <a href="{prefix}notes/index.html"{nav_cls('notes')}>Research Notes</a>
        <a href="{prefix}cv.html"{nav_cls('cv')}>CV</a>
        <button id="theme-toggle" class="theme-toggle" type="button">Dark</button>
      </nav>
    </div>
  </header>

  <main class="container">
{body_html}
  </main>

  <footer class="site-footer">
    <div>&copy; 2026 {html.escape(site['site_title'])} ({html.escape(site['cn_name'])}) &middot; Xinjiang University</div>
    <div>
      <a href="mailto:{html.escape(site['email'])}">Email</a> &middot;
      <a href="{html.escape(site['github'])}" target="_blank" rel="noopener">GitHub</a> &middot;
      <a href="{html.escape(site['xiaohongshu'])}" target="_blank" rel="noopener">RedNote</a>
    </div>
  </footer>
</body>
</html>
"""


def format_authors(authors: list[dict[str, Any]]) -> str:
    parts = []
    for a in authors:
        name = html.escape(a["name"])
        if a.get("me"):
            parts.append(f'<span class="me">{name}</span>')
        else:
            parts.append(name)
    return ", ".join(parts)


def load_notes() -> list[dict[str, Any]]:
    notes: list[dict[str, Any]] = []
    for md_path in sorted(NOTES_SRC.glob("*.md")):
        meta, body = parse_frontmatter(md_path.read_text(encoding="utf-8"))
        slug = md_path.stem
        notes.append(
            {
                "slug": slug,
                "meta": meta,
                "body_html": render_markdown(body),
                "date": str(meta.get("date", "")),
                "title": str(meta.get("title", slug)),
                "subtitle": str(meta.get("subtitle", "")),
                "category": str(meta.get("category", "general")),
                "category_label": str(meta.get("category_label", "Research Notes")),
                "tags": meta.get("tags", []),
                "reading_time": str(meta.get("reading_time", "5 min read")),
                "featured": bool(meta.get("featured", False)),
                "source_title": str(meta.get("source_title", "")),
                "source_url": str(meta.get("source_url", "")),
                "excerpt": str(meta.get("excerpt", "")),
            }
        )
    notes.sort(key=lambda x: x["date"], reverse=True)
    return notes


def build_home(site: dict[str, Any], notes: list[dict[str, Any]]) -> str:
    bio_html = "\n".join(f"        <p>{p}</p>" for p in site["bio_paragraphs"])
    interests_html = "\n".join(
        f"""        <div class="interest-card">
          <h3>{html.escape(it['title'])}</h3>
          <p>{html.escape(it['desc'])}</p>
        </div>"""
        for it in site["interests"]
    )
    news_html = "\n".join(
        f"""        <li>
          <span class="news-date">{html.escape(n['date'])}</span>
          <span>{n['html']}</span>
        </li>"""
        for n in site["news"]
    )

    pubs_chunks = []
    for p in site["publications"]:
        action_btns = []
        for lk in p.get("links", []):
            action_btns.append(
                f'<a class="btn-xs" href="{html.escape(lk["url"])}" target="_blank" rel="noopener">{html.escape(lk["label"])}</a>'
            )
        if p.get("bibtex"):
            action_btns.append(
                f'<button class="btn-xs" type="button" data-bib-target="bib-{html.escape(p["id"])}">BibTeX</button>'
            )
        bib_html = (
            f'<pre id="bib-{html.escape(p["id"])}" class="bibtex-box">{html.escape(p["bibtex"])}</pre>'
            if p.get("bibtex")
            else ""
        )
        pubs_chunks.append(
            f"""      <article class="pub-item">
        <div class="pub-meta-top">
          <span class="venue-badge">{html.escape(p['venue'])}</span>
          <span class="role-badge">{html.escape(p['role'])}</span>
        </div>
        <h3 class="pub-title">{html.escape(p['title'])}</h3>
        <p class="pub-authors">{format_authors(p['authors'])}</p>
        <p class="pub-summary">{p['summary']}</p>
        <div class="pub-actions">{' '.join(action_btns)}</div>
        {bib_html}
      </article>"""
        )
    pubs_html = "\n".join(pubs_chunks)

    exp_chunks = []
    for e in site["experience"]:
        bullets = "\n".join(f"          <li>{b}</li>" for b in e["bullets"])
        exp_chunks.append(
            f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{html.escape(e['org'])}</span>
          <span class="exp-date">{html.escape(e['period'])}</span>
        </div>
        <div class="exp-sub">{html.escape(e['role'])}</div>
        <ul class="exp-bullets">
{bullets}
        </ul>
      </div>"""
        )
    exp_html = "\n".join(exp_chunks)

    proj_chunks = []
    for pr in site["projects"]:
        thumb_html = ""
        cls = "project-card no-thumb"
        if pr.get("thumb"):
            cls = "project-card"
            thumb_html = f"""        <div class="project-thumb">
          <img src="{html.escape(pr['thumb'])}" alt="{html.escape(pr.get('thumb_alt', pr['title']))}" loading="lazy">
        </div>"""
        links_html = " ".join(
            f'<a class="btn-xs" href="{html.escape(lk["url"])}" target="_blank" rel="noopener">{html.escape(lk["label"])}</a>'
            for lk in pr.get("links", [])
        )
        proj_chunks.append(
            f"""      <article class="{cls}">
{thumb_html}
        <div>
          <h3>{html.escape(pr['title'])}</h3>
          <div class="project-meta">{html.escape(pr['period'])} &middot; {html.escape(pr['stack'])}</div>
          <p>{pr['desc']}</p>
          <div class="pub-actions">{links_html}</div>
        </div>
      </article>"""
        )
    proj_html = "\n".join(proj_chunks)

    featured_notes = [n for n in notes if n["featured"]][:6]
    notes_rows = []
    for n in featured_notes:
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in n["tags"][:4])
        notes_rows.append(
            f"""      <div class="note-row">
        <div class="note-date">{html.escape(n['date'])}</div>
        <div>
          <a class="note-title" href="notes/{html.escape(n['slug'])}.html">{html.escape(n['title'])}</a>
          <p class="note-excerpt">{html.escape(n['excerpt'])}</p>
          <div class="tag-list">{tags_html}</div>
        </div>
      </div>"""
        )
    notes_html = "\n".join(notes_rows)

    edu_chunks = []
    for ed in site["education"]:
        edu_chunks.append(
            f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{html.escape(ed['school'])}</span>
          <span class="exp-date">{html.escape(ed['period'])}</span>
        </div>
        <div class="exp-sub">{html.escape(ed['degree'])}</div>
        <p style="margin:0.2rem 0 0;font-size:0.9rem;color:var(--text-muted);">{html.escape(ed['details'])}</p>
      </div>"""
        )
    edu_html = "\n".join(edu_chunks)

    skills_html = "\n".join(
        f'        <li><strong>{html.escape(s["label"])}:</strong> {html.escape(s["value"])}</li>'
        for s in site["skills"]
    )

    body = f"""    <section id="about" class="hero">
      <div class="hero-bio">
        <h1 class="hero-name">{html.escape(site['site_title'])}<span class="cn">{html.escape(site['cn_name'])}</span></h1>
        <p class="hero-subtitle">{html.escape(site['affiliation'])}</p>
{bio_html}
        <div class="hero-callout">{site['callout']}</div>
        <div class="hero-links">
          <a class="pill-link" href="mailto:{html.escape(site['email'])}">Email</a>
          <a class="pill-link" href="cv.html">Academic CV</a>
          <a class="pill-link" href="{html.escape(site['github'])}" target="_blank" rel="noopener">GitHub</a>
          <a class="pill-link" href="{html.escape(site['arxiv_search'])}" target="_blank" rel="noopener">arXiv</a>
          <a class="pill-link" href="notes/index.html">Research Notes</a>
          <a class="pill-link" href="{html.escape(site['xiaohongshu'])}" target="_blank" rel="noopener">RedNote (CN)</a>
        </div>
      </div>
      <div class="hero-photo">
        <img src="{html.escape(site['avatar'])}" alt="{html.escape(site['site_title'])}">
        <div class="caption">{html.escape(site['location'])}</div>
      </div>
    </section>

    <section class="section" style="margin-top:1.5rem;padding-top:1.3rem;">
      <div class="section-header">
        <h2>Research Interests</h2>
      </div>
      <div class="interest-grid">
{interests_html}
      </div>
    </section>

    <section id="news" class="section">
      <div class="section-header">
        <h2>News</h2>
      </div>
      <ul class="news-list">
{news_html}
      </ul>
    </section>

    <section id="publications" class="section">
      <div class="section-header">
        <h2>Publications &amp; Preprints</h2>
      </div>
{pubs_html}
      <p style="font-size:0.84rem;color:var(--text-faint);margin-top:0.4rem;">* denotes equal contribution.</p>
    </section>

    <section id="experience" class="section">
      <div class="section-header">
        <h2>Research Experience</h2>
      </div>
{exp_html}
    </section>

    <section id="projects" class="section">
      <div class="section-header">
        <h2>Selected Open-Source &amp; Engineering Projects</h2>
        <a class="section-more" href="{html.escape(site['github'])}" target="_blank" rel="noopener">All repositories &rarr;</a>
      </div>
{proj_html}
    </section>

    <section id="notes" class="section">
      <div class="section-header">
        <h2>Selected Research Notes</h2>
        <a class="section-more" href="notes/index.html">View all {len(notes)} notes &rarr;</a>
      </div>
{notes_html}
    </section>

    <section id="education" class="section">
      <div class="section-header">
        <h2>Education &amp; Technical Background</h2>
      </div>
{edu_html}
      <ul class="exp-bullets" style="margin-top:0.85rem;">
{skills_html}
      </ul>
    </section>"""

    return page_shell(
        title=f"{site['site_title']} ({site['cn_name']}) — Academic Homepage",
        description=site["tagline"],
        active_nav="about",
        body_html=body,
        site=site,
        prefix="",
        use_katex=False,
    )


def build_notes_index(site: dict[str, Any], notes: list[dict[str, Any]]) -> str:
    categories = [
        ("all", f"All ({len(notes)})"),
        ("interpretability", "Interpretability & Representations"),
        ("wam", "World-Action Models"),
        ("systems", "Benchmarks & Real-Robot Systems"),
    ]
    filter_btns = "\n".join(
        f'        <button class="filter-btn{" active" if k == "all" else ""}" type="button" data-filter="{k}">{html.escape(label)}</button>'
        for k, label in categories
    )

    rows = []
    for n in notes:
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in n["tags"])
        rows.append(
            f"""      <article class="note-row" data-category="{html.escape(n['category'])}">
        <div class="note-date">{html.escape(n['date'])}</div>
        <div>
          <a class="note-title" href="{html.escape(n['slug'])}.html">{html.escape(n['title'])}</a>
          <p class="note-excerpt">{html.escape(n['excerpt'])}</p>
          <div class="tag-list">
            <span class="tag" style="color:var(--accent);font-weight:550;">{html.escape(n['category_label'])}</span>
            {tags_html}
          </div>
        </div>
      </article>"""
        )

    body = f"""    <section class="article-header" style="margin-bottom:1.5rem;">
      <div class="article-kicker">Research Notes &amp; Deep Dives</div>
      <h1 class="article-title">Embodied AI, VLA/WAM &amp; Interpretability Notes</h1>
      <p class="article-subtitle">English direct translations of my Chinese embodied AI, VLA/WAM, interpretability, and real-robot notes originally published on <a href="{html.escape(site['xiaohongshu'])}" target="_blank" rel="noopener">RedNote</a>.</p>
    </section>

    <div class="filter-bar" role="tablist" aria-label="Filter notes by topic">
{filter_btns}
    </div>

    <section>
{chr(10).join(rows)}
    </section>"""

    return page_shell(
        title=f"Research Notes — {site['site_title']}",
        description="Research notes on VLA, World-Action Models, mechanistic interpretability, and real-robot deployment.",
        active_nav="notes",
        body_html=body,
        site=site,
        prefix="../",
        use_katex=False,
    )


def build_note_page(site: dict[str, Any], note: dict[str, Any]) -> str:
    tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in note["tags"])
    source_html = ""
    if note["source_url"]:
        source_html = f"""    <aside class="source-box">
      <strong>Original Chinese Post:</strong> Directly translated from my RedNote post
      <a href="{html.escape(note['source_url'])}" target="_blank" rel="noopener">&ldquo;{html.escape(note['source_title'])}&rdquo;</a>.
    </aside>"""

    body = f"""    <p style="margin:0 0 1.25rem;font-size:0.88rem;"><a href="index.html">&larr; Back to Research Notes</a></p>
    <article>
      <header class="article-header">
        <div class="article-kicker">{html.escape(note['category_label'])}</div>
        <h1 class="article-title">{html.escape(note['title'])}</h1>
        <p class="article-subtitle">{html.escape(note['subtitle'])}</p>
        <div class="article-meta">
          <span>{html.escape(note['date'])}</span>
          <span>{html.escape(note['reading_time'])}</span>
          <span>Fangchuan Wang</span>
        </div>
        <div class="tag-list" style="margin-top:0.75rem;">{tags_html}</div>
      </header>
      <div class="prose">
{note['body_html']}
      </div>
{source_html}
    </article>"""

    return page_shell(
        title=f"{note['title']} — {site['site_title']}",
        description=note["excerpt"],
        active_nav="notes",
        body_html=body,
        site=site,
        prefix="../",
        use_katex=True,
    )


def build_cv(site: dict[str, Any]) -> str:
    pubs = "\n".join(
        f"""        <li>
          <strong>{html.escape(p['title'])}</strong> ({html.escape(p['role'])}, {html.escape(p['venue'])}).<br>
          <span style="color:var(--text-muted);font-size:0.9rem;">{format_authors(p['authors'])}</span>
        </li>"""
        for p in site["publications"]
    )
    exp = "\n".join(
        f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{html.escape(e['org'])}</span>
          <span class="exp-date">{html.escape(e['period'])}</span>
        </div>
        <div class="exp-sub">{html.escape(e['role'])}</div>
        <ul class="exp-bullets">
          {"".join(f"<li>{b}</li>" for b in e["bullets"])}
        </ul>
      </div>"""
        for e in site["experience"]
    )
    projs = "\n".join(
        f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{html.escape(pr['title'])}</span>
          <span class="exp-date">{html.escape(pr['period'])}</span>
        </div>
        <div class="exp-sub">{html.escape(pr['stack'])}</div>
        <p style="margin:0.2rem 0 0;font-size:0.91rem;">{pr['desc']}</p>
      </div>"""
        for pr in site["projects"]
    )
    edu = "\n".join(
        f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{html.escape(ed['school'])}</span>
          <span class="exp-date">{html.escape(ed['period'])}</span>
        </div>
        <div class="exp-sub">{html.escape(ed['degree'])}</div>
        <p style="margin:0.2rem 0 0;font-size:0.91rem;">{html.escape(ed['details'])}</p>
      </div>"""
        for ed in site["education"]
    )
    skills = "\n".join(
        f'        <li><strong>{html.escape(s["label"])}:</strong> {html.escape(s["value"])}</li>'
        for s in site["skills"]
    )

    body = f"""    <div class="section-header" style="margin-bottom:0.5rem;">
      <div>
        <h1 class="hero-name" style="font-size:1.75rem;">{html.escape(site['site_title'])} <span class="cn">{html.escape(site['cn_name'])}</span></h1>
        <p style="margin:0.25rem 0 0;font-size:0.92rem;color:var(--text-muted);">
          <a href="mailto:{html.escape(site['email'])}">{html.escape(site['email'])}</a> &middot;
          <a href="{html.escape(site['github'])}" target="_blank" rel="noopener">github.com/hipanda667</a> &middot;
          <a href="{html.escape(site['url'])}">hipanda667.github.io</a>
        </p>
      </div>
      <button class="pill-link no-print" type="button" onclick="window.print()">Print / Save PDF</button>
    </div>

    <section class="section" style="margin-top:1.5rem;">
      <div class="section-header"><h2>Education</h2></div>
{edu}
    </section>

    <section class="section">
      <div class="section-header"><h2>Publications &amp; Preprints</h2></div>
      <ol class="exp-bullets">
{pubs}
      </ol>
    </section>

    <section class="section">
      <div class="section-header"><h2>Research Experience</h2></div>
{exp}
    </section>

    <section class="section">
      <div class="section-header"><h2>Selected Projects</h2></div>
{projs}
    </section>

    <section class="section">
      <div class="section-header"><h2>Skills &amp; Community Output</h2></div>
      <ul class="exp-bullets">
{skills}
      </ul>
    </section>"""

    return page_shell(
        title=f"CV — {site['site_title']}",
        description=f"Curriculum Vitae of {site['site_title']} ({site['cn_name']})",
        active_nav="cv",
        body_html=body,
        site=site,
        prefix="",
        use_katex=False,
    )


def main() -> None:
    site = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    notes = load_notes()

    NOTES_OUT.mkdir(parents=True, exist_ok=True)
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    (ROOT / "index.html").write_text(build_home(site, notes), encoding="utf-8")
    (NOTES_OUT / "index.html").write_text(build_notes_index(site, notes), encoding="utf-8")
    (ROOT / "cv.html").write_text(build_cv(site), encoding="utf-8")

    for note in notes:
        out_file = NOTES_OUT / f"{note['slug']}.html"
        out_file.write_text(build_note_page(site, note), encoding="utf-8")

    print(f"Built index.html, cv.html, notes/index.html, and {len(notes)} research note pages.")


if __name__ == "__main__":
    main()
