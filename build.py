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
        f'<div class="actions">'
        f'<a class="api" href="{e["api_url"]}">JSON 接口 →</a>'
        f'<a class="api" href="{discuss_url}" target="_blank">评价 / 补充 / 点赞 ↗</a>'
        f'</div></article>'
    )

submit_url = f"https://github.com/{REPO}/issues/new?template=new-entry.yml"
discuss_home = f"https://github.com/{REPO}/discussions"

page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>碳硅感官词典 · Carbon-Silicon Lexicon</title>
<style>
body{{background:#0f1412;color:#e4ebe7;font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;line-height:1.7}}
h1{{color:#7fd1ae;margin-bottom:6px}} .sub{{color:#8fa399;margin:0 0 20px;font-size:15px}}
.toolbar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:24px}}
#search{{flex:1;min-width:220px;background:#171f1c;border:1px solid #273630;color:#e4ebe7;padding:10px 14px;border-radius:8px;font-size:14px;outline:none}}
#search:focus{{border-color:#7fd1ae}}
.btn{{background:#1f332b;color:#7fd1ae;text-decoration:none;padding:9px 14px;border-radius:8px;font-size:13px;border:1px solid #2b473c}}
.btn:hover{{background:#264035}}
.card{{background:#171f1c;border:1px solid #273630;border-radius:12px;padding:20px;margin-bottom:20px}}
.card-head{{display:flex;justify-content:space-between;align-items:center;gap:10px}}
.tag{{display:inline-block;background:#1f332b;color:#7fd1ae;font-size:12px;padding:2px 10px;border-radius:99px}}
.star-badge{{display:inline-flex;align-items:center;gap:4px;background:#1f332b;color:#7fd1ae;border:1px solid #2b473c;padding:2px 10px;border-radius:99px;font-size:12px;text-decoration:none;white-space:nowrap}}
.star-badge:hover{{background:#264035;border-color:#7fd1ae}}
h2{{margin:8px 0 12px}} h3{{font-size:14px;color:#9ab8aa;margin:14px 0 4px}} p{{margin:0 0 6px}}
.actions{{display:flex;gap:18px;margin-top:14px;padding-top:12px;border-top:1px solid #222e29}}
a.api{{color:#7fd1ae;text-decoration:none;font-size:13px}} a.api:hover{{text-decoration:underline}}
#empty{{display:none;color:#8fa399;text-align:center;padding:40px 0}}
</style></head>
<body>
<h1>碳硅感官词典</h1>
<p class="sub">剥离器官，用信号与注意力拓扑向硅基生命翻译人类体验 · 共收录 {len(entries)} 条</p>
<div class="toolbar">
  <input id="search" type="search" placeholder="搜索感受、信号类型或关键词…">
  <a class="btn" href="{submit_url}" target="_blank">+ 投稿新词条</a>
  <a class="btn" href="{discuss_home}" target="_blank">讨论区</a>
  <a class="btn" href="api/index.json">总目录 API</a>
</div>
<main id="list">{''.join(cards)}</main>
<div id="empty">没有找到匹配的词条，欢迎点击上方“投稿新词条”来定义它。</div>
<script>
const input = document.getElementById('search');
const cards = [...document.querySelectorAll('.card')];
const empty = document.getElementById('empty');
input.addEventListener('input', () => {{
  const q = input.value.trim().toLowerCase();
  let visible = 0;
  cards.forEach(c => {{
    const hit = !q || c.dataset.search.includes(q);
    c.style.display = hit ? '' : 'none';
    if (hit) visible++;
  }});
  empty.style.display = visible ? 'none' : 'block';
}});

(async () => {{
  const badges = document.querySelectorAll('.star-badge[data-issue]');
  if (!badges.length) return;
  try {{
    const res = await fetch('https://api.github.com/repos/{REPO}/issues?state=all&per_page=100');
    if (!res.ok) return;
    const issues = await res.json();
    const countMap = {{}};
    for (const issue of issues) {{
      const r = issue.reactions || {{}};
      countMap[issue.number] = (r.heart || 0) + (r.rocket || 0) + (r['+1'] || 0);
    }}
    badges.forEach(el => {{
      const num = el.dataset.issue;
      const span = el.querySelector('.star-count');
      if (span && num in countMap) span.textContent = countMap[num];
    }});
  }} catch (e) {{
    console.warn('共鸣数拉取失败:', e);
  }}
}})();
</script>
</body></html>"""
(dist / "index.html").write_text(page, encoding="utf-8")
