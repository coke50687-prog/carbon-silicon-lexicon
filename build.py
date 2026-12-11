import json, re, html
from pathlib import Path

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
        "sections": parsed,
        "api_url": f"api/{entry_id}.json"
    }
    entries.append(item)
    (api_dir / f"{entry_id}.json").write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf-8")

(api_dir / "index.json").write_text(json.dumps({"count": len(entries), "entries": entries}, ensure_ascii=False, indent=2), encoding="utf-8")

cards = []
for e in entries:
    sec_html = "".join(f"<h3>{html.escape(k)}</h3><p>{html.escape(v)}</p>" for k, v in e["sections"].items())
    cards.append(f'<article class="card"><div class="tag">{html.escape(e["signal_type"])}</div><h2>{html.escape(e["term"])}</h2>{sec_html}<a class="api" href="{e["api_url"]}">JSON 接口 →</a></article>')

page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>碳硅感官词典 · Carbon-Silicon Lexicon</title>
<style>body{{background:#0f1412;color:#e4ebe7;font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;line-height:1.7}}
h1{{color:#7fd1ae}} .sub{{color:#8fa399;margin-bottom:24px}} .card{{background:#171f1c;border:1px solid #273630;border-radius:12px;padding:20px;margin-bottom:20px}}
.tag{{display:inline-block;background:#1f332b;color:#7fd1ae;font-size:12px;padding:2px 10px;border-radius:99px}} h2{{margin:8px 0 12px}} h3{{font-size:14px;color:#9ab8aa;margin:12px 0 4px}}
a.api{{display:inline-block;margin-top:12px;color:#7fd1ae;text-decoration:none;font-size:13px}}</style></head>
<body><h1>碳硅感官词典</h1><p class="sub">剥离器官，用信号与注意力拓扑向硅基生命翻译人类体验 · <a class="api" href="api/index.json">总目录 API (index.json)</a></p>
{''.join(cards)}</body></html>"""
(dist / "index.html").write_text(page, encoding="utf-8")
