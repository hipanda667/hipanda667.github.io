#!/usr/bin/env python3
"""Zero-dependency bilingual (EN / 中文) static site generator for hipanda667.github.io.

Reads:
  - data/site.json
  - data/note_comments.json (optional public RedNote discussion archive)
  - content/notes/*.md (supports <!-- ZH_ORIGINAL --> separator for Chinese original text)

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
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "site.json"
COMMENTS_FILE = ROOT / "data" / "note_comments.json"
NOTES_SRC = ROOT / "content" / "notes"
NOTES_OUT = ROOT / "notes"


def bi(en_html: str, zh_html: str, tag: str = "span") -> str:
    return f'<{tag} class="lang-en">{en_html}</{tag}><{tag} class="lang-zh">{zh_html}</{tag}>'


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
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
    placeholders: list[str] = []

    def hold(rendered: str) -> str:
        idx = len(placeholders)
        placeholders.append(rendered)
        return f"\x00PH{idx}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{html.escape(m.group(1))}</code>"), text)
    text = re.sub(
        r"\$\$[^$]+\$\$|\$(?!\s)([^$\n]+?)(?<!\s)\$",
        lambda m: hold(html.escape(m.group(0))),
        text,
    )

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
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue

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

        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            out.append(f"<p>{html.escape(stripped)}</p>")
            i += 1
            continue

        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{render_inline(hm.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        if stripped.startswith(">"):
            bq: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(bq))}</p></blockquote>")
            continue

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

        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>" + "".join(f"<li>{render_inline(x)}</li>" for x in items) + "</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{render_inline(x)}</li>" for x in items) + "</ol>")
            continue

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
<html lang="en" data-theme="light" data-lang="en">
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
        <a href="{prefix}index.html#about"{nav_cls('about')}>{bi('About', '关于')}</a>
        <a href="{prefix}index.html#publications"{nav_cls('publications')}>{bi('Publications', '论文')}</a>
        <a href="{prefix}index.html#projects"{nav_cls('projects')}>{bi('Projects', '项目')}</a>
        <a href="{prefix}notes/index.html"{nav_cls('notes')}>{bi('Research Notes', '研究笔记')}</a>
        <a href="{prefix}cv.html"{nav_cls('cv')}>{bi('CV', '简历')}</a>
        <span class="nav-controls">
          <button id="lang-toggle" class="lang-toggle" type="button">中文</button>
          <button id="theme-toggle" class="theme-toggle" type="button">Dark</button>
        </span>
      </nav>
    </div>
  </header>

  <main class="container">
{body_html}
  </main>

  <footer class="site-footer">
    <div>&copy; 2026 {html.escape(site['site_title'])} ({html.escape(site['cn_name'])}) &middot; {bi('Xinjiang University', '新疆大学')}</div>
    <div>
      <a href="mailto:{html.escape(site['email'])}">{bi('Email', '邮箱')}</a> &middot;
      <a href="{html.escape(site['github'])}" target="_blank" rel="noopener">GitHub</a> &middot;
      <a href="{html.escape(site['xiaohongshu'])}" target="_blank" rel="noopener">{bi('RedNote', '小红书')}</a>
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
        if "<!-- ZH_ORIGINAL -->" in body:
            en_md, zh_md = body.split("<!-- ZH_ORIGINAL -->", 1)
        else:
            en_md, zh_md = body, body
        slug = md_path.stem
        notes.append(
            {
                "slug": slug,
                "note_id": str(meta.get("note_id", "")),
                "meta": meta,
                "en_html": render_markdown(en_md.strip()),
                "zh_html": render_markdown(zh_md.strip()),
                "date": str(meta.get("date", "")),
                "title": str(meta.get("title", slug)),
                "title_zh": str(meta.get("title_zh", meta.get("source_title", meta.get("title", slug)))),
                "subtitle": str(meta.get("subtitle", "")),
                "subtitle_zh": str(meta.get("subtitle_zh", "小红书原文存档")),
                "category": str(meta.get("category", "general")),
                "category_label": str(meta.get("category_label", "Research Notes")),
                "category_label_zh": str(meta.get("category_label_zh", "研究笔记")),
                "tags": meta.get("tags", []),
                "reading_time": str(meta.get("reading_time", "4 min read")),
                "featured": bool(meta.get("featured", False)),
                "source_title": str(meta.get("source_title", "")),
                "source_url": str(meta.get("source_url", "")),
                "excerpt": str(meta.get("excerpt", "")),
                "excerpt_zh": str(meta.get("excerpt_zh", "")),
                "likes": str(meta.get("likes", "")),
            }
        )
    notes.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)
    return notes


def render_comments_html(comments: list[dict[str, Any]], source_url: str) -> str:
    total = sum(1 + len(c.get("sub_comments", [])) for c in comments)
    header = f"""    <section class="comments-section" id="comments">
      <div class="comments-header">
        <h2>{bi('Comments &amp; Discussion', '评论区讨论')}</h2>
        <span class="comments-count">{bi(f'{total} comments from RedNote', f'来自小红书原帖 · 共 {total} 条')}</span>
      </div>"""

    if not comments:
        empty_link = (
            f'<a href="{html.escape(source_url)}" target="_blank" rel="noopener">{bi("Join the discussion on RedNote", "前往小红书原帖留言")}</a>'
            if source_url
            else ""
        )
        return (
            header
            + f"""
      <div class="comments-empty">
        {bi('No comments archived from this post yet.', '该篇笔记暂无评论。')} {empty_link}
      </div>
    </section>"""
        )

    cards = []
    for c in comments:
        author = html.escape(c.get("author", "Reader"))
        badge = f'<span class="author-badge">{bi("Author", "作者")}</span>' if c.get("is_author") else ""
        t_str = html.escape(c.get("time", ""))
        likes = c.get("likes", 0)
        likes_html = f'<span class="comment-likes">&#9825; {likes}</span>' if likes else ""
        content = html.escape(c.get("content", ""))

        subs_html = ""
        subs = c.get("sub_comments", [])
        if subs:
            sub_items = []
            for s in subs:
                s_author = html.escape(s.get("author", "Reader"))
                s_badge = f'<span class="author-badge">{bi("Author", "作者")}</span>' if s.get("is_author") else ""
                s_target = f' &rarr; {html.escape(s["reply_to"])}' if s.get("reply_to") else ""
                s_time = html.escape(s.get("time", ""))
                s_likes = s.get("likes", 0)
                s_likes_html = f'<span class="comment-likes">&#9825; {s_likes}</span>' if s_likes else ""
                s_content = html.escape(s.get("content", ""))
                sub_items.append(
                    f"""          <div class="sub-comment">
            <div class="comment-meta">
              <span class="comment-author">{s_author}</span>{s_badge}<span class="comment-time">{s_target}</span>
              <span class="comment-time">{s_time}</span>
              {s_likes_html}
            </div>
            <p class="comment-body">{s_content}</p>
          </div>"""
                )
            subs_html = '\n        <div class="sub-comments">\n' + "\n".join(sub_items) + "\n        </div>"

        cards.append(
            f"""        <div class="comment-card">
          <div class="comment-meta">
            <span class="comment-author">{author}</span>{badge}
            <span class="comment-time">{t_str}</span>
            {likes_html}
          </div>
          <p class="comment-body">{content}</p>{subs_html}
        </div>"""
        )

    footer_link = ""
    if source_url:
        footer_link = f"""
      <p style="margin-top:0.9rem;font-size:0.84rem;color:var(--text-faint);">
        <a href="{html.escape(source_url)}" target="_blank" rel="noopener">{bi('View full thread or reply on RedNote &rarr;', '前往小红书原帖查看完整讨论或回复 &rarr;')}</a>
      </p>"""

    return header + '\n      <div class="comment-list">\n' + "\n".join(cards) + "\n      </div>" + footer_link + "\n    </section>"


def build_home(site: dict[str, Any], notes: list[dict[str, Any]], comments_map: dict[str, Any]) -> str:
    bio_en = "\n".join(f"        <p>{p}</p>" for p in site["bio_paragraphs"])
    bio_zh = "\n".join(f"        <p>{p}</p>" for p in site.get("bio_paragraphs_zh", site["bio_paragraphs"]))

    interests_html = "\n".join(
        f"""        <div class="interest-card">
          <h3>{bi(html.escape(it['title']), html.escape(it.get('title_zh', it['title'])))}</h3>
          <p>{bi(html.escape(it['desc']), html.escape(it.get('desc_zh', it['desc'])))}</p>
        </div>"""
        for it in site["interests"]
    )
    news_html = "\n".join(
        f"""        <li>
          <span class="news-date">{html.escape(n['date'])}</span>
          <span>{bi(n['html'], n.get('html_zh', n['html']))}</span>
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
          <span class="role-badge">{bi(html.escape(p['role']), html.escape(p.get('role_zh', p['role'])))}</span>
        </div>
        <h3 class="pub-title">{html.escape(p['title'])}</h3>
        <p class="pub-authors">{format_authors(p['authors'])}</p>
        <p class="pub-summary">{bi(p['summary'], p.get('summary_zh', p['summary']))}</p>
        <div class="pub-actions">{' '.join(action_btns)}</div>
        {bib_html}
      </article>"""
        )

    exp_chunks = []
    for e in site["experience"]:
        bullets_en = "\n".join(f"          <li>{b}</li>" for b in e["bullets"])
        bullets_zh = "\n".join(f"          <li>{b}</li>" for b in e.get("bullets_zh", e["bullets"]))
        exp_chunks.append(
            f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{bi(html.escape(e['org']), html.escape(e.get('org_zh', e['org'])))}</span>
          <span class="exp-date">{bi(html.escape(e['period']), html.escape(e.get('period_zh', e['period'])))}</span>
        </div>
        <div class="exp-sub">{bi(html.escape(e['role']), html.escape(e.get('role_zh', e['role'])))}</div>
        <ul class="exp-bullets lang-en">
{bullets_en}
        </ul>
        <ul class="exp-bullets lang-zh">
{bullets_zh}
        </ul>
      </div>"""
        )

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
          <h3>{bi(html.escape(pr['title']), html.escape(pr.get('title_zh', pr['title'])))}</h3>
          <div class="project-meta">{html.escape(pr['period'])} &middot; {html.escape(pr['stack'])}</div>
          <p>{bi(pr['desc'], pr.get('desc_zh', pr['desc']))}</p>
          <div class="pub-actions">{links_html}</div>
        </div>
      </article>"""
        )

    featured_notes = [n for n in notes if n["featured"]][:6]
    if len(featured_notes) < 6:
        featured_notes = notes[:6]
    notes_rows = []
    for n in featured_notes:
        c_list = comments_map.get(n["note_id"], [])
        c_count = sum(1 + len(c.get("sub_comments", [])) for c in c_list)
        c_tag = f'<span class="tag">{bi(f"{c_count} comments", f"{c_count} 条评论")}</span>' if c_count else ""
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in n["tags"][:3])
        notes_rows.append(
            f"""      <div class="note-row">
        <div class="note-date">{html.escape(n['date'])}</div>
        <div>
          <a class="note-title" href="notes/{html.escape(n['slug'])}.html">{bi(html.escape(n['title']), html.escape(n['title_zh']))}</a>
          <p class="note-excerpt">{bi(html.escape(n['excerpt']), html.escape(n['excerpt_zh'] or n['excerpt']))}</p>
          <div class="tag-list">{tags_html}{c_tag}</div>
        </div>
      </div>"""
        )

    edu_chunks = []
    for ed in site["education"]:
        edu_chunks.append(
            f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{bi(html.escape(ed['school']), html.escape(ed.get('school_zh', ed['school'])))}</span>
          <span class="exp-date">{bi(html.escape(ed['period']), html.escape(ed.get('period_zh', ed['period'])))}</span>
        </div>
        <div class="exp-sub">{bi(html.escape(ed['degree']), html.escape(ed.get('degree_zh', ed['degree'])))}</div>
        <p style="margin:0.2rem 0 0;font-size:0.9rem;color:var(--text-muted);">{bi(html.escape(ed['details']), html.escape(ed.get('details_zh', ed['details'])))}</p>
      </div>"""
        )

    skills_html = "\n".join(
        f'        <li><strong>{bi(html.escape(s["label"]), html.escape(s.get("label_zh", s["label"])))}:</strong> {bi(html.escape(s["value"]), html.escape(s.get("value_zh", s["value"])))}</li>'
        for s in site["skills"]
    )

    has_equal = any("*" in a["name"] for p in site["publications"] for a in p["authors"])
    equal_note = (
        f'\n      <p style="font-size:0.84rem;color:var(--text-faint);margin-top:0.4rem;">{bi("* denotes equal contribution.", "* 表示共同第一作者。")}</p>'
        if has_equal
        else ""
    )

    body = f"""    <section id="about" class="hero">
      <div class="hero-bio">
        <h1 class="hero-name">{html.escape(site['site_title'])}<span class="cn">{html.escape(site['cn_name'])}</span></h1>
        <p class="hero-subtitle">{bi(html.escape(site['affiliation']), html.escape(site.get('affiliation_zh', site['affiliation'])))}</p>
        <div class="lang-en">
{bio_en}
        </div>
        <div class="lang-zh">
{bio_zh}
        </div>
        <div class="hero-callout">{bi(site['callout'], site.get('callout_zh', site['callout']))}</div>
        <div class="hero-links">
          <a class="pill-link" href="mailto:{html.escape(site['email'])}">{bi('Email', '邮箱')}</a>
          <a class="pill-link" href="cv.html">{bi('Academic CV', '学术简历')}</a>
          <a class="pill-link" href="{html.escape(site['github'])}" target="_blank" rel="noopener">GitHub</a>
          <a class="pill-link" href="{html.escape(site['arxiv_search'])}" target="_blank" rel="noopener">arXiv</a>
          <a class="pill-link" href="notes/index.html">{bi('Research Notes', '研究笔记')}</a>
          <a class="pill-link" href="{html.escape(site['xiaohongshu'])}" target="_blank" rel="noopener">{bi('RedNote (CN)', '小红书主页')}</a>
        </div>
      </div>
      <div class="hero-photo">
        <img src="{html.escape(site['avatar'])}" alt="{html.escape(site['site_title'])}">
        <div class="caption">{bi(html.escape(site['location']), html.escape(site.get('location_zh', site['location'])))}</div>
      </div>
    </section>

    <section class="section" style="margin-top:1.5rem;padding-top:1.3rem;">
      <div class="section-header">
        <h2>{bi('Research Interests', '研究兴趣')}</h2>
      </div>
      <div class="interest-grid">
{interests_html}
      </div>
    </section>

    <section id="news" class="section">
      <div class="section-header">
        <h2>{bi('News', '最新动态')}</h2>
      </div>
      <ul class="news-list">
{news_html}
      </ul>
    </section>

    <section id="publications" class="section">
      <div class="section-header">
        <h2>{bi('Publications &amp; Preprints', '论文与预印本')}</h2>
      </div>
{chr(10).join(pubs_chunks)}{equal_note}
    </section>

    <section id="experience" class="section">
      <div class="section-header">
        <h2>{bi('Research Experience', '科研与实习经历')}</h2>
      </div>
{chr(10).join(exp_chunks)}
    </section>

    <section id="projects" class="section">
      <div class="section-header">
        <h2>{bi('Selected Open-Source &amp; Engineering Projects', '代表性开源与工程项目')}</h2>
        <a class="section-more" href="{html.escape(site['github'])}" target="_blank" rel="noopener">{bi('All repositories &rarr;', '全部仓库 &rarr;')}</a>
      </div>
{chr(10).join(proj_chunks)}
    </section>

    <section id="notes" class="section">
      <div class="section-header">
        <h2>{bi('Selected Research Notes', '精选研究笔记')}</h2>
        <a class="section-more" href="notes/index.html">{bi(f'View all {len(notes)} notes &rarr;', f'查看全部 {len(notes)} 篇笔记 &rarr;')}</a>
      </div>
{chr(10).join(notes_rows)}
    </section>

    <section id="education" class="section">
      <div class="section-header">
        <h2>{bi('Education &amp; Technical Background', '教育背景与技能')}</h2>
      </div>
{chr(10).join(edu_chunks)}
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


def build_notes_index(site: dict[str, Any], notes: list[dict[str, Any]], comments_map: dict[str, Any]) -> str:
    categories = [
        ("all", f"All ({len(notes)})", f"全部 ({len(notes)})"),
        ("interpretability", "Interpretability & Representations", "可解释性与表征"),
        ("wam", "World-Action Models", "世界动作模型 (WAM)"),
        ("systems", "Benchmarks & Real-Robot Systems", "基准与真机系统"),
        ("reflections", "Research Reflections", "科研随笔与工具"),
    ]
    filter_btns = "\n".join(
        f'        <button class="filter-btn{" active" if k == "all" else ""}" type="button" data-filter="{k}">{bi(html.escape(en_l), html.escape(zh_l))}</button>'
        for k, en_l, zh_l in categories
    )

    rows = []
    for n in notes:
        c_list = comments_map.get(n["note_id"], [])
        c_count = sum(1 + len(c.get("sub_comments", [])) for c in c_list)
        c_tag = f'<span class="tag">{bi(f"{c_count} comments", f"{c_count} 条评论")}</span>' if c_count else ""
        tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in n["tags"][:4])
        rows.append(
            f"""      <article class="note-row" data-category="{html.escape(n['category'])}">
        <div class="note-date">{html.escape(n['date'])}</div>
        <div>
          <a class="note-title" href="{html.escape(n['slug'])}.html">{bi(html.escape(n['title']), html.escape(n['title_zh']))}</a>
          <p class="note-excerpt">{bi(html.escape(n['excerpt']), html.escape(n['excerpt_zh'] or n['excerpt']))}</p>
          <div class="tag-list">
            <span class="tag" style="color:var(--accent);font-weight:550;">{bi(html.escape(n['category_label']), html.escape(n['category_label_zh']))}</span>
            {tags_html}
            {c_tag}
          </div>
        </div>
      </article>"""
        )

    body = f"""    <section class="article-header" style="margin-bottom:1.5rem;">
      <div class="article-kicker">{bi('Research Notes &amp; RedNote Archive', '研究笔记与小红书原文归档')}</div>
      <h1 class="article-title">{bi('Embodied AI, VLA/WAM &amp; Interpretability Notes', '具身智能、VLA/WAM 与可解释性笔记')}</h1>
      <p class="article-subtitle">{bi(f'Direct English translations and original Chinese texts of my recent non-promotional notes from <a href="{html.escape(site["xiaohongshu"])}" target="_blank" rel="noopener">RedNote</a>, including archived reader discussions.', f'收录我近期在 <a href="{html.escape(site["xiaohongshu"])}" target="_blank" rel="noopener">小红书</a> 发布的 20 篇非广告原创技术笔记（中文版保留原文，英文版为忠实直译，文末附原帖评论区讨论）。')}</p>
    </section>

    <div class="filter-bar" role="tablist" aria-label="Filter notes by topic">
{filter_btns}
    </div>

    <section>
{chr(10).join(rows)}
    </section>"""

    return page_shell(
        title=f"Research Notes — {site['site_title']}",
        description="Bilingual research notes on VLA, World-Action Models, mechanistic interpretability, and real-robot deployment.",
        active_nav="notes",
        body_html=body,
        site=site,
        prefix="../",
        use_katex=False,
    )


def build_note_page(site: dict[str, Any], note: dict[str, Any], comments: list[dict[str, Any]]) -> str:
    tags_html = "".join(f'<span class="tag">{html.escape(t)}</span>' for t in note["tags"])
    source_html = ""
    if note["source_url"]:
        source_html = f"""    <aside class="source-box">
      {bi(
          f'<strong>Original Chinese Post:</strong> Directly translated from my RedNote post <a href="{html.escape(note["source_url"])}" target="_blank" rel="noopener">&ldquo;{html.escape(note["source_title"])}&rdquo;</a>. Click <strong>中文</strong> in the top bar to read the exact Chinese original.',
          f'<strong>小红书原帖：</strong> 中文版保留我在小红书发布的原文 <a href="{html.escape(note["source_url"])}" target="_blank" rel="noopener">《{html.escape(note["source_title"])}》</a>，点击顶部 <strong>EN</strong> 可切换英文直译版。'
      )}
    </aside>"""

    comments_html = render_comments_html(comments, note["source_url"])
    likes_meta = f'<span>&#9825; {html.escape(note["likes"])}</span>' if note["likes"] else ""

    body = f"""    <p style="margin:0 0 1.25rem;font-size:0.88rem;"><a href="index.html">&larr; {bi('Back to Research Notes', '返回全部研究笔记')}</a></p>
    <article>
      <header class="article-header">
        <div class="article-kicker">{bi(html.escape(note['category_label']), html.escape(note['category_label_zh']))}</div>
        <h1 class="article-title">{bi(html.escape(note['title']), html.escape(note['title_zh']))}</h1>
        <p class="article-subtitle">{bi(html.escape(note['subtitle']), html.escape(note['subtitle_zh']))}</p>
        <div class="article-meta">
          <span>{html.escape(note['date'])}</span>
          <span>{html.escape(note['reading_time'])}</span>
          <span>{bi('Fangchuan Wang', '王方川 (33)')}</span>
          {likes_meta}
        </div>
        <div class="tag-list" style="margin-top:0.75rem;">{tags_html}</div>
      </header>
      <div class="prose lang-en">
{note['en_html']}
      </div>
      <div class="prose lang-zh">
{note['zh_html']}
      </div>
{source_html}
    </article>
{comments_html}"""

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
          <strong>{html.escape(p['title'])}</strong> ({bi(html.escape(p['role']), html.escape(p.get('role_zh', p['role'])))}, {html.escape(p['venue'])}).<br>
          <span style="color:var(--text-muted);font-size:0.9rem;">{format_authors(p['authors'])}</span>
        </li>"""
        for p in site["publications"]
    )
    exp = "\n".join(
        f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{bi(html.escape(e['org']), html.escape(e.get('org_zh', e['org'])))}</span>
          <span class="exp-date">{bi(html.escape(e['period']), html.escape(e.get('period_zh', e['period'])))}</span>
        </div>
        <div class="exp-sub">{bi(html.escape(e['role']), html.escape(e.get('role_zh', e['role'])))}</div>
        <ul class="exp-bullets lang-en">{"".join(f"<li>{b}</li>" for b in e["bullets"])}</ul>
        <ul class="exp-bullets lang-zh">{"".join(f"<li>{b}</li>" for b in e.get("bullets_zh", e["bullets"]))}</ul>
      </div>"""
        for e in site["experience"]
    )
    projs = "\n".join(
        f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{bi(html.escape(pr['title']), html.escape(pr.get('title_zh', pr['title'])))}</span>
          <span class="exp-date">{html.escape(pr['period'])}</span>
        </div>
        <div class="exp-sub">{html.escape(pr['stack'])}</div>
        <p style="margin:0.2rem 0 0;font-size:0.91rem;">{bi(pr['desc'], pr.get('desc_zh', pr['desc']))}</p>
      </div>"""
        for pr in site["projects"]
    )
    edu = "\n".join(
        f"""      <div class="exp-item">
        <div class="exp-header">
          <span class="exp-title">{bi(html.escape(ed['school']), html.escape(ed.get('school_zh', ed['school'])))}</span>
          <span class="exp-date">{bi(html.escape(ed['period']), html.escape(ed.get('period_zh', ed['period'])))}</span>
        </div>
        <div class="exp-sub">{bi(html.escape(ed['degree']), html.escape(ed.get('degree_zh', ed['degree'])))}</div>
        <p style="margin:0.2rem 0 0;font-size:0.91rem;">{bi(html.escape(ed['details']), html.escape(ed.get('details_zh', ed['details'])))}</p>
      </div>"""
        for ed in site["education"]
    )
    skills = "\n".join(
        f'        <li><strong>{bi(html.escape(s["label"]), html.escape(s.get("label_zh", s["label"])))}:</strong> {bi(html.escape(s["value"]), html.escape(s.get("value_zh", s["value"])))}</li>'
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
      <button class="pill-link no-print" type="button" onclick="window.print()">{bi('Print / Save PDF', '打印 / 导出 PDF')}</button>
    </div>

    <section class="section" style="margin-top:1.5rem;">
      <div class="section-header"><h2>{bi('Education', '教育背景')}</h2></div>
{edu}
    </section>

    <section class="section">
      <div class="section-header"><h2>{bi('Publications &amp; Preprints', '论文与预印本')}</h2></div>
      <ol class="exp-bullets">
{pubs}
      </ol>
    </section>

    <section class="section">
      <div class="section-header"><h2>{bi('Research Experience', '科研与实习经历')}</h2></div>
{exp}
    </section>

    <section class="section">
      <div class="section-header"><h2>{bi('Selected Projects', '代表性项目')}</h2></div>
{projs}
    </section>

    <section class="section">
      <div class="section-header"><h2>{bi('Skills &amp; Community Output', '技能与技术输出')}</h2></div>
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
    comments_map = json.loads(COMMENTS_FILE.read_text(encoding="utf-8")) if COMMENTS_FILE.exists() else {}
    notes = load_notes()

    NOTES_OUT.mkdir(parents=True, exist_ok=True)
    # Remove stale note htmls
    valid_htmls = {"index.html"} | {f"{n['slug']}.html" for n in notes}
    for existing in NOTES_OUT.glob("*.html"):
        if existing.name not in valid_htmls:
            existing.unlink()

    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    (ROOT / "index.html").write_text(build_home(site, notes, comments_map), encoding="utf-8")
    (NOTES_OUT / "index.html").write_text(build_notes_index(site, notes, comments_map), encoding="utf-8")
    (ROOT / "cv.html").write_text(build_cv(site), encoding="utf-8")

    for note in notes:
        out_file = NOTES_OUT / f"{note['slug']}.html"
        out_file.write_text(build_note_page(site, note, comments_map.get(note["note_id"], [])), encoding="utf-8")

    print(f"Built bilingual index.html, cv.html, notes/index.html, and {len(notes)} research note pages.")


if __name__ == "__main__":
    main()
