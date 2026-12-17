#!/usr/bin/env python3
"""Sync upstream cursor/plugins/pstack commits into versioned releases in changelog.json."""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
UPSTREAM_OWNER = "cursor"
UPSTREAM_REPO = "plugins"
UPSTREAM_PATH = "pstack"
UPSTREAM_BRANCH = "main"
PLUGIN_MANIFEST_PATHS = (
    "pstack/.cursor-plugin/plugin.json",
    "pstack/plugin.json",
)
CHANGELOG_FILE = os.path.join(REPO_ROOT, "changelog.json")
CURATED_NOTES_FILE = os.path.join(REPO_ROOT, "release-notes.json")

PER_PAGE = 100
MAX_PAGES = 10
MAX_ENTRIES = 120

SOURCE_URL = f"https://github.com/{UPSTREAM_OWNER}/{UPSTREAM_REPO}/tree/{UPSTREAM_BRANCH}/{UPSTREAM_PATH}"


def get_token():
    for key in ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_PAT"):
        token = os.environ.get(key)
        if token:
            return token
    return None


def api_request(url, token):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "pstack-explained-sync")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        print(f"HTTP error {e.code} for {url}: {body[:500]}", file=sys.stderr)
        raise
    except Exception as e:
        print(f"Request failed for {url}: {e}", file=sys.stderr)
        raise


def fetch_commits(token, path=UPSTREAM_PATH, since=None, last_sha=None, max_pages=MAX_PAGES):
    commits = []
    truncated = False
    for page in range(1, max_pages + 1):
        params = {
            "path": path,
            "sha": UPSTREAM_BRANCH,
            "per_page": PER_PAGE,
            "page": page,
        }
        if since:
            params["since"] = since
        qs = urllib.parse.urlencode(params)
        url = f"https://api.github.com/repos/{UPSTREAM_OWNER}/{UPSTREAM_REPO}/commits?{qs}"
        page_commits = api_request(url, token)
        if not page_commits:
            break
        commits.extend(page_commits)
        if last_sha and any(c.get("sha") == last_sha for c in page_commits):
            break
        if len(page_commits) < PER_PAGE:
            break
        if page == max_pages:
            truncated = True
    if truncated:
        print(f"Warning: reached max page limit ({max_pages}) for {path}; fetched {len(commits)} commits.", file=sys.stderr)
    return commits


def fetch_commit_detail(sha, token):
    url = f"https://api.github.com/repos/{UPSTREAM_OWNER}/{UPSTREAM_REPO}/commits/{sha}"
    return api_request(url, token)


def clean_commit_body(raw_message):
    lines = raw_message.splitlines()
    if len(lines) <= 1:
        return ""
    body_lines = []
    for line in lines[1:]:
        s = line.strip()
        if s.startswith("Co-authored-by:") or s.startswith("Signed-off-by:") or s == "---------":
            continue
        body_lines.append(line.rstrip())
    return "\n".join(body_lines).strip()


def extract_version_from_text(text):
    m = re.search(r"\b(?:bump(?:\s+pstack)?\s+to|version)\s+v?(\d+\.\d+\.\d+)\b", text, re.I)
    if m:
        return m.group(1)
    m = re.search(r"\((\d+\.\d+\.\d+)\)\s*$", text.strip())
    if m:
        return m.group(1)
    return ""


def inspect_commit_diff(sha, token):
    """Fetch a commit's changed files to extract version bump, added skills, and touched skills."""
    detail = fetch_commit_detail(sha, token)
    version = ""
    skills_added = set()
    skills_touched = set()
    areas = set()

    for f in detail.get("files", []):
        fn = f.get("filename", "")
        status = f.get("status", "")
        patch = f.get("patch", "")

        if fn in PLUGIN_MANIFEST_PATHS and patch and not version:
            for line in patch.splitlines():
                if line.startswith("+") and not line.startswith("+++") and '"version"' in line:
                    m = re.search(r'"version"\s*:\s*"([^"]+)"', line)
                    if m:
                        version = m.group(1)
                        break

        m_skill = re.match(r"^pstack/skills/([^/]+)/(.+)$", fn)
        if m_skill:
            skill_name = m_skill.group(1)
            rel_path = m_skill.group(2)
            if not skill_name.startswith("principle-"):
                skills_touched.add("/" + skill_name)
                if rel_path == "SKILL.md" and status == "added":
                    skills_added.add("/" + skill_name)
            else:
                areas.add("Principles")
            if skill_name == "poteto-mode" and "playbook" in rel_path.lower():
                areas.add("Playbooks")
        elif fn.startswith("pstack/docs/"):
            areas.add("Docs")
        elif fn.startswith("pstack/agents/"):
            areas.add("Agents")

    return {
        "version": version,
        "skillsAdded": sorted(skills_added),
        "skillsTouched": sorted(skills_touched),
        "areas": sorted(areas),
    }


def parse_entry(commit_item, existing=None):
    commit = commit_item.get("commit", {})
    commit_author = commit.get("author", {})
    raw_message = commit.get("message", "")
    title = raw_message.split("\n")[0].strip()
    body = clean_commit_body(raw_message)

    gh_author = commit_item.get("author")
    if gh_author and gh_author.get("login"):
        author = gh_author["login"]
        author_url = gh_author.get("html_url") or f"https://github.com/{author}"
    else:
        author = commit_author.get("name", "unknown")
        email = commit_author.get("email", "")
        author_url = f"mailto:{email}" if email and "@" in email else ""

    sha = commit_item.get("sha", "")
    entry = {
        "sha": sha,
        "date": commit_author.get("date", ""),
        "title": title,
        "body": body,
        "author": author,
        "authorUrl": author_url,
        "url": commit_item.get("html_url") or f"https://github.com/{UPSTREAM_OWNER}/{UPSTREAM_REPO}/commit/{sha}",
    }

    if existing:
        for k in ("version", "versionSource", "skillsAdded", "skillsTouched", "areas"):
            if existing.get(k):
                entry[k] = existing[k]

    if not entry.get("version"):
        v = extract_version_from_text(title)
        if v:
            entry["version"] = v
            entry["versionSource"] = "title"

    return entry


def strip_commit_prefix(title):
    s = re.sub(r"^(?:feat|fix|docs|chore|refactor|test|perf)\([^)]*\):\s*", "", title, flags=re.I)
    s = re.sub(r"^pstack:\s*", "", s, flags=re.I)
    s = re.sub(r"^bump(?:\s+pstack)?\s+to\s+v?\d+\.\d+\.\d+[,:\s-]+", "", s, flags=re.I)
    s = re.sub(r"\s*\((?:#\d+|v?\d+\.\d+\.\d+)\)\s*$", "", s)
    s = s.strip()
    if s:
        s = s[0].upper() + s[1:]
    return s


def is_pure_bump_title(title):
    return bool(re.match(r"^chore\(pstack\):\s*bump to \d+\.\d+\.\d+(?:\s*\(#\d+\))?$", title.strip(), re.I))


def detect_tags(commits, new_skills):
    text = " ".join(
        f"{c.get('title', '')} {c.get('body', '')}" for c in commits
    ).lower()
    tags = []
    if new_skills or re.search(r"\badd(?:\s+the)?\s+/[a-z0-9-]+", text):
        tags.append("New skill")
    if any(k in text for k in ("playbook", "orchestrate", "autopilot", "eval playbook", "poteto-mode")):
        tags.append("Playbooks")
    if any(k in text for k in ("model", "opus", "gemini", "grok", "sol", "xhigh", "panel seat", "routing")):
        tags.append("Models")
    if any(k in text for k in ("statechart", "tla+", "lean 4", "formal-verification", "verification", "verify")):
        tags.append("Verification")
    if any(c.get("title", "").lower().startswith("fix") for c in commits) or " fix" in text:
        tags.append("Fix")
    if any(c.get("title", "").lower().startswith(("docs", "refactor")) for c in commits) and not tags:
        tags.append("Polish")
    if not tags:
        tags.append("Update")
    return tags[:3]


def extract_bullets_from_commits(commits):
    bullets = []
    seen = set()

    for c in commits:
        title = c.get("title", "")
        body = c.get("body", "")

        if is_pure_bump_title(title):
            continue

        # If a single commit has rich paragraphs or bullet lines, extract them cleanly
        if body and len(commits) == 1:
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
            for p in paragraphs:
                # Skip noisy harness / version bump meta paragraphs
                low = p.lower()
                if low.startswith("bump pstack to") or low.startswith("regenerate harness"):
                    continue
                # Split bullet-list paragraphs into individual items
                lines = [l.strip() for l in p.splitlines() if l.strip()]
                if all(l.startswith(("-", "*")) for l in lines):
                    for l in lines:
                        item = re.sub(r"^[-*]\s+", "", l)
                        item = re.sub(r"^(?:feat|fix|docs|chore|refactor|test)\([^)]*\):\s*", "", item, flags=re.I)
                        item = item.strip()
                        if not item or item.lower().startswith("bump to ") or item.lower().startswith("bump pstack"):
                            continue
                        item = item[0].upper() + item[1:]
                        if item not in seen:
                            seen.add(item)
                            bullets.append(item)
                else:
                    clean_p = " ".join(lines)
                    clean_p = re.sub(r"\s*,?\s*bump pstack to \d+\.\d+\.\d+.*$", ".", clean_p, flags=re.I)
                    clean_p = re.sub(r"\s*and regenerate harness/pstack/\.?$", ".", clean_p, flags=re.I)
                    if len(clean_p) > 220:
                        # Keep first sentence
                        first_sent = re.split(r"(?<=[.!?])\s+", clean_p)[0]
                        clean_p = first_sent
                    if clean_p and clean_p not in seen:
                        seen.add(clean_p)
                        bullets.append(clean_p)

        if not bullets or len(commits) > 1:
            clean_t = strip_commit_prefix(title)
            if clean_t and clean_t not in seen:
                seen.add(clean_t)
                bullets.append(clean_t)

    return bullets[:5]


def extract_new_skills_from_commits(commits):
    skills = set()
    for c in commits:
        for s in c.get("skillsAdded", []):
            skills.add(s)
        title = c.get("title", "")
        for m in re.finditer(r"\badd(?:\s+the)?\s+(/[a-z][a-z0-9-]+)\b", title):
            skills.add(m.group(1))
        for m in re.finditer(r"\badd(?:\s+the)?\s+([a-z][a-z0-9-]+)\s+skill\b", title):
            tok = m.group(1)
            if tok not in ("the", "a", "an", "new"):
                skills.add("/" + tok)
    return sorted(skills)


def parse_version_tuple(v):
    try:
        return tuple(int(x) for x in v.split("."))
    except Exception:
        return (0, 0, 0)


def build_release_record(ver, rel_commits, curated_notes):
    """Build one release dict from its commits and current curated overrides."""
    primary = next((c for c in rel_commits if not is_pure_bump_title(c.get("title", ""))), rel_commits[0])
    date = rel_commits[0].get("date", "")
    new_skills = extract_new_skills_from_commits(rel_commits)
    bullets = extract_bullets_from_commits(rel_commits)
    tags = detect_tags(rel_commits, new_skills)

    headline = strip_commit_prefix(primary.get("title", ""))
    summary = bullets[0] if bullets else headline
    if summary == headline and len(bullets) > 1:
        summary = bullets[1]
    try_prompt = new_skills[0] if new_skills else ""

    curated = curated_notes.get(ver, {})
    return {
        "version": ver,
        "date": date,
        "headline": curated.get("headline") or headline,
        "summary": curated.get("summary") or summary,
        "tags": curated.get("tags") or tags,
        "newSkills": curated.get("newSkills", new_skills),
        "tryPrompt": curated.get("tryPrompt", try_prompt),
        "bullets": curated.get("bullets") or bullets,
        "commits": [
            {
                "sha": c.get("sha", ""),
                "date": c.get("date", ""),
                "title": c.get("title", ""),
                "author": c.get("author", ""),
                "authorUrl": c.get("authorUrl", ""),
                "url": c.get("url", ""),
                **({"body": c["body"]} if c.get("body") else {}),
                **({"skillsAdded": c["skillsAdded"]} if c.get("skillsAdded") else {}),
            }
            for c in rel_commits
        ],
    }


def build_releases(entries, curated_notes):
    """Group chronological commits (newest first) into versioned releases."""
    # Entries are sorted newest-first.
    # A commit with `version` marks the release boundary.
    # Commits *older* than release V and *newer* than release V_prev belong to V
    # when V was a pure bump commit (or bundled right after them).
    # Walk from oldest to newest so unversioned commits roll up into the next version bump!
    chronological = list(reversed(entries))
    grouped = []
    pending = []

    for e in chronological:
        pending.append(e)
        ver = e.get("version", "")
        if ver:
            # Attach all pending commits since the previous version to this release
            # Keep newest first inside each release
            rel_commits = list(reversed(pending))
            grouped.append((ver, rel_commits))
            pending = []

    # Any commits newer than the latest version bump go into an "unreleased" bucket
    if pending:
        grouped.append(("next", list(reversed(pending))))

    # Reverse back to newest-first and merge duplicate versions if any
    merged = {}
    order = []
    for ver, rel_commits in reversed(grouped):
        if ver not in merged:
            merged[ver] = []
            order.append(ver)
        merged[ver].extend(rel_commits)

    releases = [build_release_record(ver, merged[ver], curated_notes) for ver in order]

    releases.sort(
        key=lambda r: (
            1 if r["version"] == "next" else 0,
            parse_version_tuple(r["version"]) if r["version"] != "next" else (9999, 9999, 9999),
            r.get("date", ""),
        ),
        reverse=True,
    )
    return releases


def merge_preserved_releases(new_releases, old_releases, curated_notes):
    """Preserve previously published releases that aged out of MAX_ENTRIES while recomputing defaults from their commits."""
    old_by_ver = {
        r["version"]: r
        for r in old_releases
        if r.get("version") and r.get("version") != "next"
    }
    merged_releases = {}
    for r in new_releases:
        ver = r["version"]
        prev = old_by_ver.get(ver)
        if prev and len(prev.get("commits", [])) > len(r.get("commits", [])):
            # Merge commit lists (preserving all commits from the archived release) and recompute fresh notes
            by_sha = {c["sha"]: c for c in prev.get("commits", []) if c.get("sha")}
            for c in r.get("commits", []):
                if c.get("sha"):
                    by_sha[c["sha"]] = c
            full_commits = sorted(by_sha.values(), key=lambda c: c.get("date", ""), reverse=True)
            merged_releases[ver] = build_release_record(ver, full_commits, curated_notes)
        else:
            merged_releases[ver] = r

    for ver, prev in old_by_ver.items():
        if ver not in merged_releases:
            prev_commits = prev.get("commits", [])
            if prev_commits:
                merged_releases[ver] = build_release_record(ver, prev_commits, curated_notes)
            else:
                merged_releases[ver] = dict(prev)

    return sorted(
        merged_releases.values(),
        key=lambda r: (
            1 if r["version"] == "next" else 0,
            parse_version_tuple(r["version"]) if r["version"] != "next" else (9999, 9999, 9999),
            r.get("date", ""),
        ),
        reverse=True,
    )


def load_json_optional(path, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_changelog(data):
    with open(CHANGELOG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    force_refresh = "--refresh" in sys.argv
    token = get_token()
    if not token:
        print("No GITHUB_TOKEN found; using unauthenticated requests (low rate limit).", file=sys.stderr)

    old = load_json_optional(
        CHANGELOG_FILE,
        {
            "source": SOURCE_URL,
            "sourceUrl": SOURCE_URL,
            "latestVersion": "",
            "lastUpdatedAt": "",
            "lastCommitSha": "",
            "releases": [],
            "entries": [],
        },
    )
    curated_notes = load_json_optional(CURATED_NOTES_FILE, {})
    existing_map = {e["sha"]: e for e in old.get("entries", [])}
    last_sha = "" if force_refresh else old.get("lastCommitSha", "")
    since = None if force_refresh else (old["entries"][0].get("date") if old.get("entries") else None)

    try:
        commits = fetch_commits(token, path=UPSTREAM_PATH, since=since, last_sha=last_sha)
    except Exception as e:
        print(f"Failed to fetch upstream commits: {e}", file=sys.stderr)
        sys.exit(1)

    if last_sha and commits:
        try:
            idx = next(i for i, c in enumerate(commits) if c.get("sha") == last_sha)
            new_commits = commits[:idx]
            print(f"Found last known commit {last_sha[:8]} at index {idx}.")
        except StopIteration:
            new_commits = commits
            print(f"Warning: last known commit {last_sha[:8]} not in fetched history; processing {len(commits)} commits.", file=sys.stderr)
    else:
        new_commits = commits

    # Always fetch plugin.json commits (1 lightweight API call) so we know exactly which commits bumped version
    manifest_shas = set()
    try:
        for mpath in PLUGIN_MANIFEST_PATHS:
            mcommits = fetch_commits(token, path=mpath, max_pages=2)
            for mc in mcommits:
                manifest_shas.add(mc.get("sha", ""))
    except Exception as e:
        print(f"Warning: failed to fetch manifest commits: {e}", file=sys.stderr)

    new_count = 0
    for c in new_commits:
        sha = c.get("sha", "")
        if sha not in existing_map:
            new_count += 1
        existing_map[sha] = parse_entry(c, existing=existing_map.get(sha))

    # Inspect diff details for manifest-touching commits that don't have a manifest-verified version yet
    inspected = 0
    for sha, entry in existing_map.items():
        if sha in manifest_shas and entry.get("versionSource") != "manifest":
            try:
                info = inspect_commit_diff(sha, token)
                for k, v in info.items():
                    if v:
                        entry[k] = v
                if info.get("version"):
                    entry["versionSource"] = "manifest"
                inspected += 1
            except Exception as e:
                print(f"Warning: failed to inspect commit {sha[:7]}: {e}", file=sys.stderr)

    combined = sorted(existing_map.values(), key=lambda x: x.get("date", ""), reverse=True)
    combined = combined[:MAX_ENTRIES]
    if not combined:
        print("No entries available.")
        sys.exit(0)

    new_releases = build_releases(combined, curated_notes)
    releases = merge_preserved_releases(new_releases, old.get("releases", []), curated_notes)
    latest_version = next((r["version"] for r in releases if r["version"] != "next"), "")
    latest = combined[0]

    changed = (
        new_count > 0
        or inspected > 0
        or force_refresh
        or old.get("releases") != releases
        or old.get("latestVersion") != latest_version
    )

    if not changed:
        print("No new pstack commits or release updates since last sync.")
        sys.exit(0)

    data = {
        "source": old.get("source", SOURCE_URL),
        "sourceUrl": old.get("sourceUrl", SOURCE_URL),
        "latestVersion": latest_version,
        "lastUpdatedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "lastCommitSha": latest["sha"],
        "releases": releases,
        "entries": combined,
    }
    save_changelog(data)
    print(
        f"Updated {CHANGELOG_FILE}: +{new_count} new commits, {inspected} version diffs inspected, "
        f"{len(releases)} releases (latest v{latest_version}), {len(combined)} entries."
    )


if __name__ == "__main__":
    main()
