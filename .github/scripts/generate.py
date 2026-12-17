#!/usr/bin/env python3
"""Generate minimalist changelog.html, changelog.md, llms-full.txt, and inject latest releases into index.html."""
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from html import escape

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CHANGELOG_FILE = os.path.join(REPO_ROOT, "changelog.json")
CHANGELOG_HTML_FILE = os.path.join(REPO_ROOT, "changelog.html")
CHANGELOG_MD_FILE = os.path.join(REPO_ROOT, "changelog.md")
LLMS_FULL_FILE = os.path.join(REPO_ROOT, "llms-full.txt")
INDEX_FILE = os.path.join(REPO_ROOT, "index.html")
EXTRACT_DATA_JS = os.path.join(REPO_ROOT, ".github", "scripts", "extract-data.js")

SITE_URL = "https://hustlecoding.github.io/pstack-explained"
SOURCE_URL = "https://github.com/cursor/plugins/tree/main/pstack"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated {path}")


def extract_index_data():
    try:
        result = subprocess.run(
            ["node", EXTRACT_DATA_JS, INDEX_FILE],
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(result.stdout)
    except FileNotFoundError:
        print("Node.js is required to extract index.html data.", file=sys.stderr)
        raise
    except subprocess.CalledProcessError as e:
        print(f"extract-data.js failed: {e.stderr}", file=sys.stderr)
        raise


def format_date(iso_date):
    try:
        return datetime.fromisoformat(iso_date.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except Exception:
        return (iso_date or "")[:10]


def format_pretty_date(iso_date):
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.strftime("%b ") + str(dt.day) + dt.strftime(", %Y")
    except Exception:
        return format_date(iso_date)


def tag_class(tag):
    low = (tag or "").lower()
    if "skill" in low:
        return "tag skill"
    if "playbook" in low:
        return "tag play"
    if "model" in low:
        return "tag model"
    if "verif" in low:
        return "tag verif"
    return "tag"


def safe_json_for_script(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def update_index_releases(changelog):
    releases = changelog.get("releases", [])
    numbered_releases = [r for r in releases if r.get("version") and r.get("version") != "next"]
    latest_version = changelog.get("latestVersion") or (numbered_releases[0]["version"] if numbered_releases else "")
    latest_rel = next((r for r in numbered_releases if r.get("version") == latest_version), numbered_releases[0] if numbered_releases else None)
    meta = {
        "latestVersion": latest_version,
        "lastUpdatedAt": changelog.get("lastUpdatedAt", ""),
        "totalReleases": len(numbered_releases),
    }
    # Keep top 25 releases inline in index.html with only the fields the UI uses
    compact_releases = [
        {
            "version": r.get("version", ""),
            "date": (r.get("date") or "")[:10],
            "headline": r.get("headline", ""),
            "summary": r.get("summary", ""),
            "tags": r.get("tags") or [],
            "newSkills": r.get("newSkills") or [],
            "tryPrompt": r.get("tryPrompt", ""),
            "bullets": (r.get("bullets") or [])[:3],
            "commits": [
                {
                    "sha": (c.get("sha") or "")[:7],
                    "title": c.get("title", ""),
                    "url": c.get("url", ""),
                }
                for c in (r.get("commits") or [])
            ],
        }
        for r in releases[:25]
    ]

    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        html = f.read()

    pattern = re.compile(r"/\* RELEASES_DATA_START \*/.*?/\* RELEASES_DATA_END \*/", re.S)
    if not pattern.search(html):
        print("Warning: RELEASES_DATA_START markers not found in index.html; skipping inline release update.", file=sys.stderr)
        return

    replacement = (
        "/* RELEASES_DATA_START */\n"
        f"const RELEASES_META = {safe_json_for_script(meta)};\n"
        f"const RELEASES = {safe_json_for_script(compact_releases)};\n"
        "/* RELEASES_DATA_END */"
    )
    updated = pattern.sub(lambda _: replacement, html, count=1)

    if latest_version:
        updated = re.sub(
            r'(<span class="ver-pill" id="latest-pill">)[^<]*(</span>)',
            rf"\g<1>v{escape(latest_version)}\g<2>",
            updated,
            count=1,
        )
        updated = re.sub(
            r'(<strong id="compare-to"[^>]*>)[^<]*(</strong>)',
            rf"\g<1>v{escape(latest_version)}\g<2>",
            updated,
            count=1,
        )
        latest_date = format_pretty_date(latest_rel.get("date", "")) if latest_rel else ""
        status_text = f"Latest upstream release: v{escape(latest_version)}" + (f" · {escape(latest_date)}" if latest_date else "")
        updated = re.sub(
            r'(<span id="hero-status">)[^<]*(</span>)',
            rf"\g<1>{status_text}\g<2>",
            updated,
            count=1,
        )

    save_file(INDEX_FILE, updated)


def generate_changelog_md(changelog):
    releases = changelog.get("releases", [])
    latest_version = changelog.get("latestVersion", "")
    lines = [
        "# pstack releases & upstream changelog",
        "",
        f"Latest version: v{latest_version}" if latest_version else "Latest version: unknown",
        f"Source: {changelog.get('sourceUrl', SOURCE_URL)}",
        f"Last synced: {changelog.get('lastUpdatedAt', 'unknown')}",
        "",
    ]

    if releases:
        for r in releases:
            ver = r.get("version", "")
            dt = format_date(r.get("date", ""))
            headline = r.get("headline", "")
            tags = ", ".join(r.get("tags") or [])
            tag_str = f" [{tags}]" if tags else ""
            lines.append(f"## v{ver} ({dt}) — {headline}{tag_str}")
            lines.append("")
            if r.get("summary"):
                lines.append(r["summary"])
                lines.append("")
            bullets = [b for b in (r.get("bullets") or []) if b != r.get("summary") and b != headline]
            for b in bullets:
                lines.append(f"- {b}")
            if bullets:
                lines.append("")
            commits = r.get("commits") or []
            if commits:
                commit_links = ", ".join(
                    f"[{(c.get('sha') or '')[:7]}]({c.get('url', '')})" for c in commits
                )
                lines.append(f"Commits: {commit_links}")
                lines.append("")
    else:
        lines.append("No releases yet.")
        lines.append("")

    return "\n".join(lines)


def generate_changelog_html(changelog):
    releases = changelog.get("releases", [])
    latest_version = changelog.get("latestVersion") or (releases[0]["version"] if releases else "")
    source_url = changelog.get("sourceUrl", SOURCE_URL)
    last_updated = changelog.get("lastUpdatedAt", "")
    pretty_updated = format_pretty_date(last_updated) if last_updated else ""

    items_html = []
    for idx, r in enumerate(releases):
        ver = r.get("version", "")
        dt = format_pretty_date(r.get("date", ""))
        headline = escape(r.get("headline", ""))
        summary = escape(r.get("summary", ""))
        tags = r.get("tags") or []
        tags_attr = escape(",".join(t.lower() for t in tags))
        tags_html = "".join(f'<span class="{tag_class(t)}">{escape(t)}</span>' for t in tags)

        bullets = [b for b in (r.get("bullets") or []) if b != r.get("summary") and b != r.get("headline")]
        bullets_html = ""
        if bullets:
            lis = "".join(f"<li>{escape(b)}</li>" for b in bullets)
            bullets_html = f'<ul class="rel-bullets">{lis}</ul>'

        foot_parts = []
        try_prompt = r.get("tryPrompt", "")
        if try_prompt:
            foot_parts.append(
                f'<button class="cmd-chip" type="button" data-copy="{escape(try_prompt)}">'
                f'<span class="lbl">Try</span>{escape(try_prompt)}</button>'
            )
        foot_html = f'<div class="rel-foot">{"".join(foot_parts)}</div>' if foot_parts else ""

        commits = r.get("commits") or []
        commits_html = ""
        if commits:
            c_lis = []
            for c in commits:
                sha = escape((c.get("sha") or "")[:7])
                ctitle = escape(c.get("title", ""))
                curl = escape(c.get("url", ""))
                c_lis.append(
                    f'<li><span class="sha">{sha}</span>'
                    f'<a href="{curl}" target="_blank" rel="noopener">{ctitle}</a></li>'
                )
            noun = "commit" if len(commits) == 1 else "commits"
            commits_html = (
                f'<details class="rel-details">'
                f'<summary>{len(commits)} {noun} ▾</summary>'
                f'<ul class="rel-commits">{"".join(c_lis)}</ul>'
                f'</details>'
            )

        search_blob = escape(
            f"v{ver} {r.get('headline', '')} {r.get('summary', '')} "
            f"{' '.join(r.get('bullets') or [])} {' '.join(tags)} {' '.join(r.get('newSkills') or [])}".lower()
        )
        latest_cls = " latest" if idx == 0 else ""

        items_html.append(
            f'''    <article class="rel-item{latest_cls}" id="v{escape(ver)}" data-tags="{tags_attr}" data-search="{search_blob}">
      <div class="rel-meta">
        <a class="rel-ver" href="#v{escape(ver)}">v{escape(ver)}</a>
        <span class="rel-date">{escape(dt)}</span>
        {tags_html}
      </div>
      <h2 class="rel-head">{headline}</h2>
      {f'<p class="rel-sum">{summary}</p>' if summary else ''}
      {bullets_html}
      {foot_html}
      {commits_html}
    </article>'''
        )

    releases_list_html = "\n".join(items_html) if items_html else '<p class="sec-sub">No releases recorded yet.</p>'
    compact_for_js = safe_json_for_script([
        {
            "version": r.get("version", ""),
            "date": r.get("date", ""),
            "headline": r.get("headline", ""),
            "newSkills": r.get("newSkills") or [],
            "tags": r.get("tags") or [],
        }
        for r in releases
    ])

    ver_pill = f"v{escape(latest_version)}" if latest_version else "changelog"
    meta_note = f"Tracking {len(releases)} versions · synced {escape(pretty_updated)}" if pretty_updated else f"Tracking {len(releases)} versions"

    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>pstack · version changelog</title>
<meta name="description" content="Plain-English version-by-version changelog for the pstack plugin in cursor/plugins.">
<meta property="og:title" content="pstack · version changelog">
<meta property="og:description" content="Plain-English version-by-version changelog for the pstack plugin in cursor/plugins.">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}/changelog.html">
<meta property="og:image" content="{SITE_URL}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE_URL}/og.png">
<link rel="canonical" href="{SITE_URL}/changelog.html">
<link rel="alternate" type="text/markdown" href="changelog.md" title="Markdown changelog">
<link rel="alternate" type="application/json" href="changelog.json" title="JSON changelog">
<link rel="alternate" type="text/plain" href="llms.txt" title="LLM context for this site">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<link rel="shortcut icon" href="favicon.ico">
<meta name="theme-color" content="#0A0C0B">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{{
  color-scheme:dark;
  --bg:#0A0C0B;
  --surface:#101311;
  --surface-2:#141816;
  --code-bg:#111513;
  --ink:#F4F7EE;
  --soft:#E8EDE2;
  --dim:#8E9790;
  --faint:#6E7871;
  --line:#1D231F;
  --input-line:#252D28;
  --accent:#B7FF3C;
  --accent-hover:#C8FF66;
  --accent-on:#0A0C0B;
  --accent-bg:#161E11;
  --accent-fg:#D8FF8C;
  --tag-skill-bg:#161E11; --tag-skill-fg:#D8FF8C;
  --tag-play-bg:#0F2026;  --tag-play-fg:#7CE2FC;
  --tag-model-bg:#1B172A; --tag-model-fg:#C7B8FF;
  --tag-verif-bg:#2B210E; --tag-verif-fg:#FFD066;
  --tag-fix-bg:#141816;   --tag-fix-fg:#E8EDE2;
  --maxw:760px;
  --radius:0.625rem;
  --ff:"Space Grotesk", -apple-system, BlinkMacSystemFont, sans-serif;
  --ff-mono:"CommitMono", "MesloLGS NF", ui-monospace, SFMono-Regular, monospace;
}}
:root[data-theme="light"]{{
  color-scheme:light;
  --bg:#F6F7F2;
  --surface:#FFFFFF;
  --surface-2:#EFF2EA;
  --code-bg:#F0F2EC;
  --ink:#141713;
  --soft:#2F352E;
  --dim:#5F675E;
  --faint:#757E74;
  --line:#DFE3DA;
  --input-line:#CFD5C9;
  --accent:#176B4D;
  --accent-hover:#135940;
  --accent-on:#FFFFFF;
  --accent-bg:#E6F2EC;
  --accent-fg:#11523A;
  --tag-skill-bg:#E6F2EC; --tag-skill-fg:#11523A;
  --tag-play-bg:#ECEBFF;  --tag-play-fg:#4B45BD;
  --tag-model-bg:#F2EDFD; --tag-model-fg:#5B33A8;
  --tag-verif-bg:#FDF3E3; --tag-verif-fg:#A86200;
  --tag-fix-bg:#EFF2EA;   --tag-fix-fg:#3F473E;
}}
::-webkit-scrollbar{{width:6px; height:6px}}
::-webkit-scrollbar-thumb{{background:var(--input-line); border-radius:999px}}
::-webkit-scrollbar-thumb:hover{{background:var(--faint)}}
*{{box-sizing:border-box}}
[hidden]{{display:none !important}}
html{{scroll-behavior:smooth; scroll-padding-top:76px; -webkit-text-size-adjust:100%}}
body{{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:var(--ff); font-size:15px; line-height:1.6;
  overflow-x:clip;
  -webkit-font-smoothing:antialiased; text-rendering:optimizeLegibility;
}}
a{{color:var(--accent); text-decoration:none}}
a:hover{{text-decoration:underline; text-underline-offset:3px}}
code{{
  font-family:var(--ff-mono); font-size:0.86em;
  background:var(--code-bg); padding:2px 6px; border-radius:5px; color:var(--ink);
}}
button,input,select{{font-family:inherit; color:inherit}}
.wrap{{max-width:var(--maxw); margin:0 auto; padding:0 20px}}
.topbar{{
  position:sticky; top:0; z-index:40;
  background:color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px);
  border-bottom:1px solid var(--line);
}}
.topbar-in{{
  max-width:var(--maxw); margin:0 auto; padding:12px 20px;
  display:flex; align-items:center; justify-content:space-between; gap:16px;
}}
.brand{{
  display:inline-flex; align-items:center; gap:8px; white-space:nowrap; flex:none;
  font-weight:600; font-size:15px; color:var(--ink); letter-spacing:-0.01em;
}}
.brand:hover{{text-decoration:none; color:var(--accent)}}
.ver-pill{{
  font-family:var(--ff-mono); font-size:12px; font-weight:500;
  color:var(--accent-fg); background:var(--accent-bg);
  padding:2px 8px; border-radius:999px;
}}
.theme-btn{{
  background:var(--surface); border:1px solid var(--line); border-radius:6px;
  padding:4px 9px; font-size:13px; color:var(--dim); cursor:pointer;
}}
.theme-btn:hover{{border-color:var(--faint); color:var(--ink)}}
.nav{{display:flex; align-items:center; gap:14px; flex-wrap:nowrap}}
.nav a{{font-size:13.5px; color:var(--dim); font-weight:450; white-space:nowrap}}
.nav a:hover,.nav a[aria-current="page"]{{color:var(--ink); text-decoration:none}}
.topbar-actions{{display:flex; align-items:center; gap:6px; flex:none}}
.view-toggle{{
  display:inline-flex; gap:2px; padding:2px; background:var(--surface-2);
  border-radius:6px; font-size:12.5px;
}}
.view-toggle button{{
  background:transparent; border:0; border-radius:4px; padding:3px 9px;
  color:var(--dim); cursor:pointer; font-size:12.5px;
}}
.view-toggle button.on{{background:var(--surface); color:var(--ink); font-weight:500}}
.releases.compact .rel-item{{padding:12px 0}}
.releases.compact .rel-sum,
.releases.compact .rel-bullets,
.releases.compact .rel-foot,
.releases.compact .rel-details{{display:none}}
.releases.compact .rel-head{{font-size:15px; margin:2px 0 0; font-weight:500}}

.hero{{padding:44px 0 28px; border-bottom:1px solid var(--line)}}
.eyebrow{{font-size:12.5px; color:var(--dim); margin:0 0 10px}}
.hero h1{{margin:0 0 10px; font-size:clamp(24px, 4vw, 32px); line-height:1.2; letter-spacing:-0.025em; font-weight:650}}
.hero .lead{{margin:0; font-size:15.5px; color:var(--soft); max-width:58ch}}

.controls{{padding:24px 0 8px}}
.compare-bar{{
  display:flex; align-items:center; gap:10px; flex-wrap:wrap;
  padding:12px 14px; background:var(--surface); border:1px solid var(--line);
  border-radius:var(--radius); margin-bottom:14px; font-size:13.5px; color:var(--soft);
}}
.compare-bar label{{color:var(--dim); font-size:13px}}
.compare-bar select{{
  background:var(--surface-2); border:1px solid var(--line); border-radius:6px;
  padding:4px 8px; font-family:var(--ff-mono); font-size:13px; color:var(--ink); cursor:pointer;
}}
.compare-bar .arrow{{color:var(--faint)}}
.compare-clear{{
  margin-left:auto; background:none; border:0; color:var(--dim); font-size:13px; cursor:pointer;
}}
.compare-clear:hover{{color:var(--ink)}}
.compare-box{{
  margin:0 0 18px; padding:16px 18px;
  background:var(--surface); border:1px solid var(--line); border-radius:var(--radius);
}}
.compare-stats{{font-size:13px; color:var(--dim); margin:0 0 10px}}
.compare-stats strong{{color:var(--ink)}}
.compare-list{{margin:0; padding-left:18px; font-size:14px; color:var(--soft)}}
.compare-list li{{margin:5px 0}}
.compare-list .cv{{font-family:var(--ff-mono); font-size:12px; color:var(--dim); margin-right:6px}}

.filter-row{{display:flex; gap:10px; align-items:center; flex-wrap:wrap; margin-bottom:12px}}
.text-input{{
  flex:1; min-width:200px; background:var(--surface); border:1px solid var(--input-line); border-radius:var(--radius);
  padding:8px 12px; font-size:14px; color:var(--ink); outline:none;
}}
.text-input:focus{{border-color:var(--accent)}}
.text-input::placeholder{{color:var(--faint)}}
.pills{{display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px}}
.pill{{
  background:transparent; border:1px solid var(--line); border-radius:999px;
  padding:4px 11px; font-size:13px; color:var(--dim); cursor:pointer;
}}
.pill:hover{{border-color:var(--faint); color:var(--ink)}}
.pill.on{{background:var(--accent); border-color:var(--accent); color:var(--accent-on); font-weight:600}}

.releases{{padding:8px 0 36px}}
.rel-item{{padding:22px 0; border-top:1px solid var(--line); scroll-margin-top:76px}}
.rel-item:first-child{{border-top:0}}
.rel-item:target{{background:var(--accent-bg); margin:0 -12px; padding:22px 12px; border-radius:8px}}
.rel-meta{{display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin-bottom:6px}}
.rel-ver{{font-family:var(--ff-mono); font-size:13.5px; font-weight:600; color:var(--ink)}}
.rel-item.latest .rel-ver{{color:var(--accent)}}
.rel-date{{font-size:13px; color:var(--dim)}}
.tag{{
  font-size:11.5px; font-weight:500; padding:1px 8px; border-radius:999px;
  background:var(--tag-fix-bg); color:var(--tag-fix-fg);
}}
.tag.skill{{background:var(--tag-skill-bg); color:var(--tag-skill-fg)}}
.tag.play{{background:var(--tag-play-bg); color:var(--tag-play-fg)}}
.tag.model{{background:var(--tag-model-bg); color:var(--tag-model-fg)}}
.tag.verif{{background:var(--tag-verif-bg); color:var(--tag-verif-fg)}}
.rel-head{{margin:0 0 6px; font-size:17px; font-weight:600; line-height:1.35; letter-spacing:-0.01em}}
.rel-sum{{margin:0 0 10px; font-size:14.5px; color:var(--soft); line-height:1.55}}
.rel-bullets{{margin:0 0 12px; padding-left:18px; font-size:14px; color:var(--dim)}}
.rel-bullets li{{margin:4px 0}}
.rel-foot{{display:flex; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:6px}}
.cmd-chip{{
  display:inline-flex; align-items:center; gap:6px;
  background:var(--surface); border:1px solid var(--line); border-radius:6px;
  padding:3px 9px; font-family:var(--ff-mono); font-size:12.5px; color:var(--ink); cursor:pointer;
}}
.cmd-chip:hover{{border-color:var(--accent); color:var(--accent)}}
.cmd-chip .lbl{{font-family:var(--ff); font-size:11.5px; color:var(--dim)}}
.rel-details{{margin-top:6px}}
.rel-details summary{{font-size:12.5px; color:var(--dim); cursor:pointer; list-style:none; display:inline-flex; align-items:center; gap:4px}}
.rel-details summary::-webkit-details-marker{{display:none}}
.rel-details summary:hover{{color:var(--ink)}}
.rel-commits{{
  margin:8px 0 0; padding:10px 12px; background:var(--surface);
  border:1px solid var(--line); border-radius:6px; list-style:none; font-size:12.5px;
}}
.rel-commits li{{margin:4px 0; display:flex; gap:8px; align-items:baseline}}
.rel-commits .sha{{font-family:var(--ff-mono); color:var(--faint); flex:none}}
.rel-commits a{{color:var(--soft)}}
.rel-commits a:hover{{color:var(--accent)}}
.empty-msg{{font-size:14px; color:var(--dim); padding:20px 0}}

.toast{{
  position:fixed; bottom:20px; left:50%; transform:translateX(-50%) translateY(8px);
  background:var(--ink); color:var(--bg); border-radius:999px;
  font-size:13px; padding:7px 14px; opacity:0; pointer-events:none;
  transition:opacity .18s, transform .18s; z-index:95;
}}
.toast.show{{opacity:1; transform:translateX(-50%) translateY(0)}}

footer{{padding:28px 0 48px; border-top:1px solid var(--line); color:var(--dim); font-size:13px; line-height:1.6}}
footer p{{margin:0 0 8px}}

@media (max-width:680px){{
  html{{scroll-padding-top:104px}}
  .wrap{{padding:0 16px}}
  .topbar-in{{padding:10px 16px 0; flex-wrap:wrap; row-gap:8px}}
  .topbar-actions{{order:2}}
  .nav{{
    order:3; flex:0 0 100%;
    overflow-x:auto; scrollbar-width:none; -webkit-overflow-scrolling:touch;
    gap:16px; padding:6px 0 10px;
    border-top:1px solid var(--line);
  }}
  .nav::-webkit-scrollbar{{display:none}}
  .hero{{padding:28px 0 22px}}
  .compare-bar{{display:grid; grid-template-columns:1fr auto; gap:8px; padding:12px}}
  .compare-bar label{{grid-column:1; grid-row:1}}
  .compare-bar .arrow{{display:none}}
  .compare-bar strong{{grid-column:2; grid-row:1; text-align:right}}
  .compare-bar select{{grid-column:1 / -1; grid-row:2; width:100%; font-size:16px; padding:8px 10px}}
  .compare-bar .compare-clear{{grid-column:1 / -1; grid-row:3; margin-left:0; text-align:left; padding:2px 0}}
  .text-input{{font-size:16px; padding:10px 12px; width:100%}}
  .pill{{padding:6px 11px}}
}}
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-in">
    <a class="brand" href="index.html">
      <span>pstack explained</span>
      <span class="ver-pill">{ver_pill}</span>
    </a>
    <nav class="nav" aria-label="Main">
      <a href="index.html#why">Why</a>
      <a href="index.html#start">Install</a>
      <a href="index.html#releases">Releases</a>
      <a href="index.html#reference">Reference</a>
      <a href="changelog.html" aria-current="page">Changelog</a>
    </nav>
    <div class="topbar-actions">
      <button class="theme-btn" id="theme-toggle" type="button" aria-label="Toggle light mode" title="Toggle theme">☀</button>
    </div>
  </div>
</header>

<main class="wrap">
  <div class="hero">
    <p class="eyebrow">{meta_note} · <a href="{escape(source_url)}" target="_blank" rel="noopener">cursor/plugins/pstack</a></p>
    <h1>Version history</h1>
    <p class="lead">Every pstack release explained plainly. Compare versions, filter by category, or expand any release to inspect its upstream commits.</p>
  </div>

  <div class="controls">
    <div class="compare-bar">
      <label for="compare-from">Updating from</label>
      <select id="compare-from" aria-label="Compare from version"></select>
      <span class="arrow">→</span>
      <strong style="font-family:var(--ff-mono);font-size:13px;color:var(--ink)">{ver_pill}</strong>
      <button class="compare-clear" id="compare-clear" type="button" hidden>Clear</button>
    </div>
    <div id="compare-output" hidden></div>

    <div class="filter-row">
      <input class="text-input" id="ch-q" type="search" placeholder="Search versions, skills, models, fixes…" aria-label="Search changelog">
      <div class="view-toggle" role="group" aria-label="Release density">
        <button class="on" type="button" data-density="detailed">Detailed</button>
        <button type="button" data-density="compact">TL;DR</button>
      </div>
    </div>
    <div class="pills" id="ch-pills">
      <button class="pill on" type="button" data-cat="all">All</button>
      <button class="pill" type="button" data-cat="new skill">New skill</button>
      <button class="pill" type="button" data-cat="playbooks">Playbooks</button>
      <button class="pill" type="button" data-cat="models">Models</button>
      <button class="pill" type="button" data-cat="verification">Verification</button>
      <button class="pill" type="button" data-cat="fix">Fix</button>
    </div>
  </div>

  <div class="releases" id="releases-list">
{releases_list_html}
    <p class="empty-msg" id="empty-msg" hidden>No releases match that filter.</p>
  </div>

  <footer>
    <p>Unofficial reading aid for <a href="{escape(source_url)}" target="_blank" rel="noopener">pstack</a> by <a href="https://x.com/poteto" target="_blank" rel="noopener">poteto</a>. Updated automatically every Monday from upstream.</p>
    <p>Source: <a href="https://github.com/HustleCoding/pstack-explained" target="_blank" rel="noopener">HustleCoding/pstack-explained</a> · <a href="changelog.md">changelog.md</a> · <a href="changelog.json">changelog.json</a> · <a href="llms.txt">llms.txt</a></p>
  </footer>
</main>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

<script>
const RELEASES = {compact_for_js};
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
let activeCat = "all";

function showToast(msg){{
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => t.classList.remove("show"), 1600);
}}

document.addEventListener("click", async e => {{
  const btn = e.target.closest("[data-copy]");
  if(!btn) return;
  const txt = btn.getAttribute("data-copy");
  let copied = false;
  if(navigator.clipboard && navigator.clipboard.writeText){{
    try{{ await navigator.clipboard.writeText(txt); copied = true; }}catch{{}}
  }}
  if(!copied){{
    const ta = document.createElement("textarea");
    ta.value = txt; ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    try{{ copied = document.execCommand("copy") === true; }}catch{{ copied = false; }}
    ta.remove();
  }}
  showToast(copied ? "Copied " + txt : "Copy blocked — select manually");
}});

function applyFilter(){{
  const q = ($("#ch-q").value || "").trim().toLowerCase();
  let shown = 0;
  $$("#releases-list .rel-item").forEach(el => {{
    const tags = (el.dataset.tags || "").split(",");
    const hay = el.dataset.search || "";
    const okCat = activeCat === "all" || tags.includes(activeCat);
    const okQ = !q || hay.includes(q);
    el.hidden = !(okCat && okQ);
    if(okCat && okQ) shown++;
  }});
  $("#empty-msg").hidden = shown > 0;
}}

$$("#ch-pills .pill").forEach(b => {{
  b.addEventListener("click", () => {{
    activeCat = b.dataset.cat;
    $$("#ch-pills .pill").forEach(x => x.classList.toggle("on", x === b));
    applyFilter();
  }});
}});
$("#ch-q").addEventListener("input", applyFilter);

// Populate compare selector using only numbered releases (exclude unreleased "next")
const NUMBERED_RELEASES = RELEASES.filter(r => r.version && r.version !== "next");
const sel = $("#compare-from");
const ph = document.createElement("option");
ph.value = ""; ph.textContent = "Pick your version…";
sel.appendChild(ph);
NUMBERED_RELEASES.slice(1).forEach(r => {{
  const o = document.createElement("option");
  o.value = r.version;
  o.textContent = "v" + r.version + " (" + (r.date || "").slice(0, 10) + ")";
  sel.appendChild(o);
}});

function revealVersion(ver){{
  const target = document.getElementById("v" + ver);
  if(target && target.hidden){{
    activeCat = "all";
    $("#ch-q").value = "";
    $$("#ch-pills .pill").forEach(x => x.classList.toggle("on", x.dataset.cat === "all"));
    applyFilter();
  }}
}}

function renderCompare(ver){{
  const out = $("#compare-output");
  const clearBtn = $("#compare-clear");
  if(!ver){{ out.hidden = true; clearBtn.hidden = true; return; }}
  const idx = NUMBERED_RELEASES.findIndex(r => r.version === ver);
  if(idx <= 0){{ out.hidden = true; clearBtn.hidden = true; return; }}
  clearBtn.hidden = false;
  const slice = NUMBERED_RELEASES.slice(0, idx);
  const skills = [];
  slice.forEach(r => (r.newSkills || []).forEach(s => {{ if(!skills.includes(s)) skills.push(s); }}));
  const box = document.createElement("div");
  box.className = "compare-box";
  const st = document.createElement("div");
  st.className = "compare-stats";
  const vStrong = document.createElement("strong");
  vStrong.textContent = slice.length + (slice.length === 1 ? " version" : " versions");
  const vCode = document.createElement("code");
  vCode.textContent = "v" + ver;
  st.append(vStrong, document.createTextNode(" since "), vCode);
  if(skills.length){{
    st.append(document.createTextNode(" · "));
    const sStrong = document.createElement("strong");
    sStrong.textContent = skills.length + (skills.length === 1 ? " new skill" : " new skills");
    st.append(sStrong, document.createTextNode(" ("));
    skills.forEach((s, i) => {{
      if(i > 0) st.append(document.createTextNode(", "));
      const sc = document.createElement("code");
      sc.textContent = s;
      st.append(sc);
    }});
    st.append(document.createTextNode(")"));
  }}
  box.appendChild(st);
  const ul = document.createElement("ul");
  ul.className = "compare-list";
  slice.forEach(r => {{
    const li = document.createElement("li");
    const cv = document.createElement("span"); cv.className = "cv"; cv.textContent = "v" + r.version;
    const a = document.createElement("a");
    a.href = "#v" + r.version;
    a.textContent = r.headline;
    a.addEventListener("click", () => revealVersion(r.version));
    li.append(cv, a);
    ul.appendChild(li);
  }});
  box.appendChild(ul);
  out.innerHTML = "";
  out.appendChild(box);
  out.hidden = false;
}}

sel.addEventListener("change", e => renderCompare(e.target.value));
$("#compare-clear").addEventListener("click", () => {{ sel.value = ""; renderCompare(""); }});
$$("[data-density]").forEach(b => {{
  b.addEventListener("click", () => {{
    const mode = b.dataset.density;
    $$("[data-density]").forEach(x => x.classList.toggle("on", x === b));
    $("#releases-list").classList.toggle("compact", mode === "compact");
  }});
}});

const applyTheme = t => {{
  document.documentElement.dataset.theme = t;
  const btn = $("#theme-toggle");
  if(btn) btn.textContent = t === "light" ? "☾" : "☀";
  try{{ localStorage.setItem("pstack-theme", t); }}catch{{}}
}};
try{{
  const saved = localStorage.getItem("pstack-theme");
  if(saved === "light" || saved === "dark") applyTheme(saved);
}}catch{{}}
$("#theme-toggle").addEventListener("click", () => {{
  const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
  applyTheme(next);
}});
</script>
</body>
</html>
'''


def generate_llms_full(data, changelog):
    latest = changelog.get("latestVersion", "")
    lines = [
        "# pstack explained",
        "",
        "pstack is poteto's set of engineering skills for coding agents, available in Cursor and through the Codex port.",
        f"Current upstream version: v{latest}" if latest else "",
        "This site is an unofficial minimalist reading aid at https://hustlecoding.github.io/pstack-explained/.",
        "",
    ]

    releases = changelog.get("releases", [])
    if releases:
        lines.extend([
            "## Recent releases",
            "",
        ])
        for r in releases[:20]:
            ver = r.get("version", "")
            dt = format_date(r.get("date", ""))
            lines.append(f"### v{ver} ({dt}) — {r.get('headline', '')}")
            if r.get("summary"):
                lines.append(r["summary"])
            for b in r.get("bullets") or []:
                if b != r.get("summary") and b != r.get("headline"):
                    lines.append(f"- {b}")
            lines.append("")

    lines.extend([
        "## Overview",
        "",
        "Start in a Cursor chat with `/add-plugin pstack`, then `/setup-pstack`, then one real task via `/poteto-mode`.",
        "For Codex, clone [pstack-codex](https://github.com/HustleCoding/pstack-codex), run `./scripts/install.sh`, and start a new task.",
        "",
        "## What to type",
        "",
    ])
    for item in data.get("NOW", []):
        lines.append(f"### {item.get('title', '')} ({item.get('g', '')})")
        if item.get("blurb"):
            lines.append(item.get("blurb"))
        if item.get("prompt"):
            lines.append(f"Prompt: {item.get('prompt')}")
        lines.append("")

    if data.get("CHOICES"):
        lines.extend(["## Which one", ""])
        for pair in data.get("CHOICES", []):
            lines.append(f"### {pair.get('q', '')}")
            for key in ("a", "b"):
                side = pair.get(key) or {}
                lines.append(f"- {side.get('label', '')}: {side.get('when', '')}")
            lines.append("")

    if data.get("DRIFT"):
        lines.extend(["## If it drifts, say this", ""])
        for row in data.get("DRIFT", []):
            lines.append(f"- When: {row.get('see', '')} -> Say: {row.get('say', '')}")
        lines.append("")

    lines.extend(["## Playbooks", ""])
    for pb in data.get("PLAYBOOKS", []):
        meta = "(meta playbook)" if pb.get("meta") else ""
        lines.append(f"### {pb.get('n', '')} {meta}".strip())
        lines.append(f"Trigger: {pb.get('t', '')}")
        if pb.get("detail"):
            lines.append(f"Detail: {pb.get('detail')}")
        if pb.get("example"):
            lines.append(f"Try: {pb.get('example')}")
        lines.append("")

    lines.extend(["## Skills", ""])
    for sk in data.get("SKILLS", []):
        lines.append(f"### {sk.get('cmd', '')}")
        lines.append(f"When to use: {sk.get('when', '')}")
        if sk.get("example"):
            lines.append(f"Try: {sk.get('example')}")
        lines.append("")

    lines.extend(["## Principles", ""])
    for g in data.get("GROUPS", []):
        lines.append(f"### {g.get('label', '')}")
        for p in data.get("PRINCIPLES", []):
            if p.get("g") == g.get("key"):
                lines.append(f"- **{p.get('n', '')}**: {p.get('rule', '')} (Applies: {p.get('applies', '')})")
        lines.append("")

    lines.extend(["## Codex model defaults", ""])
    for route in data.get("CODEX_MODELS", []):
        lines.append(f"- **{route['role']}**: {route['model']}")
    lines.extend(["", "## Cursor model roles", ""])
    for m in data.get("MODELS", []):
        lines.append(f"- **{m.get('r', '')}** ({m.get('k', '')}) — {m.get('o', '')}")
    lines.append("")

    return "\n".join(lines)


def main():
    changelog = load_json(CHANGELOG_FILE)
    update_index_releases(changelog)
    save_file(CHANGELOG_MD_FILE, generate_changelog_md(changelog))
    save_file(CHANGELOG_HTML_FILE, generate_changelog_html(changelog))

    data = extract_index_data()
    save_file(LLMS_FULL_FILE, generate_llms_full(data, changelog))
    print("Done.")


if __name__ == "__main__":
    main()
