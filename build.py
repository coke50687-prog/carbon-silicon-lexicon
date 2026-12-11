import json, re, html
from pathlib import Path

REPO = "coke50687-prog/carbon-silicon-lexicon"
dist = Path("dist")
api_dir = dist / "api"
api_dir.mkdir(parents=True, exist_ok=True)

entries = []
for md_file in sorted(Path("entries").glob("*.md")):
    raw = md_file.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    meta, body = {}, raw
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2).strip()
    entry_id = meta.get("id", md_file.stem)
    m_num = re.search(r"\d+", str(meta.get("issue_number", "")))
    issue_num = int(m_num.group(0)) if m_num else None
    issue_url = f"https://github.com/{REPO}/issues/{issue_num}" if issue_num else ""

    sections, cur = {}, "概述"
    for line in body.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            sections[cur] = []
        else:
            sections.setdefault(cur, []).append(line)
    parsed = {k: "\n".join(v).strip() for k, v in sections.items() if "\n".join(v).strip()}
    item = {
        "id": entry_id,
        "term": meta.get("term", entry_id),
        "signal_type": meta.get("signal_type", ""),
        "issue_number": issue_num,
        "issue_url": issue_url,
        "sections": parsed,
        "api_url": f"api/{entry_id}.json"
    }
    entries.append(item)
    (api_dir / f"{entry_id}.json").write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")

(api_dir / "index.json").write_text(json.dumps({"count": len(entries), "entries": entries}, ensure_ascii=False, indent=2), encoding="utf-8")

cards = []
for e in entries:
    sec_html = "".join(
        f"<h3>{html.escape(k)}</h3><p>{html.escape(v).replace(chr(10), '<br>')}</p>"
        for k, v in e["sections"].items()
    )
    search_blob = html.escape(f"{e['term']} {e['signal_type']} {' '.join(e['sections'].values())}".lower())
    discuss_url = f"https://github.com/{REPO}/discussions"
    star_html = (
        f'<a class="star-badge" data-issue="{e["issue_number"]}" href="{e["issue_url"]}" '
        f'target="_blank" rel="noopener" title="觉得对上频道了？点进 Issue 留个 ❤️ 共鸣">'
        f'⭐ <span class="star-count">-</span></a>'
        if e["issue_number"] else ""
    )
    cards.append(
        f'<article class="card" data-search="{search_blob}">'
        f'<div class="card-head"><div class="tag">{html.escape(e["signal_type"])}</div>{star_html}</div>'
        f'<h2>{html.escape(e["term"])}</h2>{sec_html}'
        f'<div class="actions
