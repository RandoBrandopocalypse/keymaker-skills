#!/usr/bin/env python3
"""Compile bookmark history, nightly sweeps, and sprint logs into one HTML + MD ledger.

Zero external dependencies. Generic/public: pass --ledger-json, --nightly-dir,
and/or --sprint-dir. Run --self-test to verify parsers and renderers.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

STATUS_MAP = {
    "A": "APPLIED",
    "P": "STAGED",
    "X": "UNAPPLIED",
    "N": "UNAPPLIED",
    "J": "UNAPPLIED",
}

URL_RE = re.compile(r"https?://(?:x\.com|twitter\.com)/[^\s)|>`]+")
STATUS_ID_RE = re.compile(r"/status/(\d+)")
TAG_RE = re.compile(r"\[([A-Z]{2,6}-[0-9A-Z]{1,6})\]")
SKIP_TAGS = {"SHIPPED", "TODO", "DONE", "WIP"}
META_LINE_RE = re.compile(r"^\s*[-*]\s*(?:Started|Updated|Note)\s*:", re.IGNORECASE)


@dataclass
class LedgerRow:
    key: str
    status: str  # APPLIED | STAGED | BLOCKED | QUEUED | UNAPPLIED
    date: str
    source: str
    title: str
    detail: str
    url: str = ""
    owner: str = ""


def _status_id(url: str) -> str:
    m = STATUS_ID_RE.search(url or "")
    return m.group(1) if m else ""


def _extract_tags(text: str) -> list[str]:
    tags: list[str] = []
    for t in TAG_RE.findall(text):
        if t not in SKIP_TAGS and t not in tags:
            tags.append(t)
    return tags


def _clean_body(line: str) -> str:
    s = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", line).strip()
    s = s.replace("~~", "")
    return re.sub(r"\s+", " ", s)


def parse_ledger_json(path: Path) -> list[LedgerRow]:
    rows: list[LedgerRow] = []
    if not path.exists():
        return rows
    data = json.loads(path.read_text(encoding="utf-8"))
    for item in data:
        st_raw = str(item.get("st", "X")).strip().upper()
        status = STATUS_MAP.get(st_raw, "UNAPPLIED")
        url = str(item.get("url", "")).strip()
        bid = str(item.get("id", "")).strip() or _status_id(url) or str(item.get("card", ""))
        author = str(item.get("author", "")).strip()
        title = str(item.get("title", "")).strip()
        if author and not title.startswith(f"@{author}"):
            title = f"@{author}: {title}"
        rows.append(
            LedgerRow(
                key=f"bm:{bid}" if bid else f"bm:{title[:40]}",
                status=status,
                date=str(item.get("reviewed") or item.get("posted") or "").strip(),
                source=path.name,
                title=title[:160],
                detail=str(item.get("what", "")).strip()[:240],
                url=url,
                owner=str(item.get("owner", "")).strip(),
            )
        )
    return rows


def parse_nightly_dir(nightly_dir: Path, seen_ids: set[str]) -> list[LedgerRow]:
    rows: list[LedgerRow] = []
    if not nightly_dir.exists():
        return rows
    for md_file in sorted(nightly_dir.glob("20*.md")):
        date_str = md_file.stem
        for line in md_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip().startswith("|"):
                continue
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if len(parts) < 4 or parts[0] in {"#", "---"} or set(parts[0]) <= {"-", ":"}:
                continue
            urls = URL_RE.findall(line)
            if not urls:
                continue
            url = urls[0].rstrip(".,;)`")
            sid = _status_id(url)
            if sid and sid in seen_ids:
                continue
            if sid:
                seen_ids.add(sid)
            priority = parts[1].lower()
            if "already covered" in priority or "applied" in priority or "done" in priority:
                status = "APPLIED"
            elif "act now" in priority or "test" in priority or "stage" in priority:
                status = "STAGED"
            else:
                status = "UNAPPLIED"
            title = parts[3][:160]
            detail = parts[4][:240] if len(parts) > 4 else ""
            rows.append(
                LedgerRow(
                    key=f"bm:{sid}" if sid else f"nightly:{date_str}:{parts[0]}",
                    status=status,
                    date=date_str,
                    source=f"nightly/{md_file.name}",
                    title=title,
                    detail=detail,
                    url=url,
                    owner="",
                )
            )
    return rows


def parse_sprint_dir(sprint_dir: Path, existing_rows: list[LedgerRow] | None = None) -> list[LedgerRow]:
    """Parse SHIPPED.md, BLOCKED.md, and QUEUE.md and promote matching bookmarks in place."""
    if not sprint_dir.exists():
        return []
    sprint_date = sprint_dir.name.replace("sprint-", "")

    # 1. Index QUEUE.md tag -> URLs so shipped tags can cross-link to existing bookmark rows.
    queue_tag_urls: dict[str, list[str]] = {}
    queue_path = sprint_dir / "QUEUE.md"
    if queue_path.exists():
        for line in queue_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            tags = _extract_tags(line)
            urls = [u.rstrip(".,;)`") for u in URL_RE.findall(line)]
            if tags and urls:
                for t in tags:
                    queue_tag_urls.setdefault(t, []).extend(urls)

    # 2. Parse SHIPPED.md (collect all status IDs across every line for each tag).
    shipped_by_tag: dict[str, LedgerRow] = {}
    shipped_tag_sids: dict[str, set[str]] = {}
    shipped_sid_detail: dict[tuple[str, str], str] = {}
    shipped_path = sprint_dir / "SHIPPED.md"
    if shipped_path.exists():
        for line in shipped_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not re.match(r"^\s*[-*]\s+", line) or META_LINE_RE.match(line):
                continue
            tags = _extract_tags(line)
            if not tags:
                continue
            body = _clean_body(line)
            urls = [u.rstrip(".,;)`") for u in URL_RE.findall(line)]
            line_sids = {_status_id(u) for u in urls if _status_id(u)}
            line_sids.update(re.findall(r"\b(\d{18,20})\b", line))
            for tag in tags:
                url = urls[0] if urls else (queue_tag_urls.get(tag, [""])[0])
                shipped_tag_sids.setdefault(tag, set()).update(line_sids)
                for sid in line_sids:
                    prev_det = shipped_sid_detail.get((tag, sid), "")
                    if len(body) >= len(prev_det):
                        shipped_sid_detail[(tag, sid)] = body
                cand = LedgerRow(
                    key=f"sprint:{tag}",
                    status="APPLIED",
                    date=sprint_date,
                    source="SHIPPED.md",
                    title=f"[{tag}] {body[:140]}",
                    detail=body[:240],
                    url=url,
                    owner="",
                )
                prev = shipped_by_tag.get(tag)
                if prev is None or len(cand.detail) >= len(prev.detail):
                    shipped_by_tag[tag] = cand

    # 3. Promote existing ledger/nightly rows whose status_id matches any shipped line for a tag.
    promoted_tags: set[str] = set()
    all_shipped_sids: set[str] = set()
    for sids in shipped_tag_sids.values():
        all_shipped_sids.update(sids)
    if existing_rows:
        by_sid: dict[str, LedgerRow] = {}
        for r in existing_rows:
            sid = _status_id(r.url)
            if sid:
                by_sid[sid] = r
        for tag, srow in shipped_by_tag.items():
            matched = False
            explicit_sids = set(shipped_tag_sids.get(tag, set()))
            if explicit_sids:
                candidate_sids = explicit_sids
            else:
                candidate_urls = ([srow.url] if srow.url else []) + queue_tag_urls.get(tag, [])
                candidate_sids = {_status_id(u) for u in candidate_urls if _status_id(u)}
            all_shipped_sids.update(candidate_sids)
            for sid in sorted(candidate_sids):
                if sid in by_sid:
                    target = by_sid[sid]
                    target.status = "APPLIED"
                    target.date = sprint_date
                    if "SHIPPED.md" not in target.source:
                        target.source = f"{target.source} + SHIPPED.md"
                    best_detail = shipped_sid_detail.get((tag, sid), srow.detail)
                    target.detail = f"[{tag}] {best_detail}"[:240]
                    matched = True
            if matched:
                promoted_tags.add(tag)

    rows: list[LedgerRow] = [
        r for tag, r in shipped_by_tag.items() if tag not in promoted_tags
    ]

    # 4. Parse BLOCKED.md (supports both tagged and timestamped bullets).
    blocked_path = sprint_dir / "BLOCKED.md"
    if blocked_path.exists():
        blk_idx = 0
        for line in blocked_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not re.match(r"^\s*[-*]\s+", line) or META_LINE_RE.match(line):
                continue
            body = _clean_body(line)
            if not body:
                continue
            tags = _extract_tags(line)
            blk_idx += 1
            tag = tags[0] if tags else f"BLK-{blk_idx}"
            urls = [u.rstrip(".,;)`") for u in URL_RE.findall(line)]
            rows.append(
                LedgerRow(
                    key=f"blocked:{tag}",
                    status="BLOCKED",
                    date=sprint_date,
                    source="BLOCKED.md",
                    title=f"[{tag}] {body[:140]}",
                    detail=body[:240],
                    url=urls[0] if urls else "",
                    owner="",
                )
            )

    # 5. Parse QUEUE.md (skip struck-through or already-shipped tags).
    if queue_path.exists():
        seen_q: set[str] = set()
        for line in queue_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not re.match(r"^\s*(?:[-*]|\d+\.)\s+", line):
                continue
            if any(tok in line for tok in ("SHIPPED", "CLOSED", "SUPERSEDED", "~~")):
                continue
            tags = _extract_tags(line)
            if not tags:
                continue
            tag = tags[0]
            covered_by_child = any(
                st.startswith(tag) and len(st) > len(tag) and st[len(tag)].isalpha()
                for st in shipped_by_tag
            )
            urls = [u.rstrip(".,;)`") for u in URL_RE.findall(line)]
            line_sids = {_status_id(u) for u in urls if _status_id(u)}
            line_sids.update(re.findall(r"\b(\d{18,20})\b", line))
            already_shipped_by_sid = bool(line_sids) and line_sids.issubset(all_shipped_sids)
            if tag in shipped_by_tag or covered_by_child or already_shipped_by_sid or tag in seen_q:
                continue
            seen_q.add(tag)
            body = _clean_body(line)
            rows.append(
                LedgerRow(
                    key=f"queue:{tag}",
                    status="QUEUED",
                    date=sprint_date,
                    source="QUEUE.md",
                    title=f"[{tag}] {body[:140]}",
                    detail=body[:240],
                    url=urls[0] if urls else "",
                    owner="",
                )
            )

    return rows


def render_markdown(rows: list[LedgerRow]) -> str:
    counts: dict[str, int] = {}
    for r in rows:
        counts[r.status] = counts.get(r.status, 0) + 1
    summary = " · ".join(f"**{k}:** {counts.get(k, 0)}" for k in ["APPLIED", "STAGED", "BLOCKED", "QUEUED", "UNAPPLIED"])
    lines = [
        "# Unified Bookmark Ledger",
        "",
        f"Total entries: **{len(rows)}** ({summary})",
        "",
        "| Status | Date | Source | Item | Detail |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        badge = "✅ APPLIED" if r.status == "APPLIED" else r.status
        title_cell = f"[{r.title}]({r.url})" if r.url else r.title
        title_cell = title_cell.replace("|", "\\|")
        detail_cell = r.detail.replace("|", "\\|")
        lines.append(f"| `{badge}` | {r.date} | `{r.source}` | {title_cell} | {detail_cell} |")
    return "\n".join(lines) + "\n"


def render_html(rows: list[LedgerRow]) -> str:
    counts: dict[str, int] = {}
    for r in rows:
        counts[r.status] = counts.get(r.status, 0) + 1
    statuses = ["ALL", "APPLIED", "STAGED", "BLOCKED", "QUEUED", "UNAPPLIED"]
    buttons = "\n".join(
        f'<button class="btn" data-filter="{s}">{s} ({len(rows) if s == "ALL" else counts.get(s, 0)})</button>'
        for s in statuses
    )
    tr_html = []
    for r in rows:
        esc_title = html.escape(r.title)
        title_html = (
            f'<a href="{html.escape(r.url)}" target="_blank" rel="noopener">{esc_title}</a>'
            if r.url
            else esc_title
        )
        pill_label = "✅ APPLIED" if r.status == "APPLIED" else r.status
        tr_html.append(
            f'<tr data-status="{html.escape(r.status)}">'
            f'<td><span class="pill st-{html.escape(r.status.lower())}">{html.escape(pill_label)}</span></td>'
            f"<td>{html.escape(r.date)}</td>"
            f"<td><code>{html.escape(r.source)}</code></td>"
            f"<td>{title_html}</td>"
            f"<td>{html.escape(r.detail)}</td>"
            "</tr>"
        )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unified Bookmark Ledger</title>
<style>
body{{margin:0;background:#0d1117;color:#e6edf3;font:14px/1.45 -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;padding:24px}}
h1{{margin:0 0 12px;font-size:22px}}
.bar{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px;align-items:center}}
.btn{{background:#161b22;color:#e6edf3;border:1px solid #30363d;border-radius:8px;padding:6px 12px;cursor:pointer}}
.btn.active{{background:#238636;border-color:#2ea043}}
input{{background:#161b22;color:#e6edf3;border:1px solid #30363d;border-radius:8px;padding:6px 10px;min-width:240px}}
table{{width:100%;border-collapse:collapse;background:#161b22;border-radius:10px;overflow:hidden}}
th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #21262d;vertical-align:top}}
th{{background:#1f242c;position:sticky;top:0}}
a{{color:#58a6ff;text-decoration:none}} a:hover{{text-decoration:underline}}
.pill{{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:600;white-space:nowrap}}
.st-applied{{background:#1b4721;color:#7ee787}} .st-staged{{background:#3b2e00;color:#f2cc60}}
.st-blocked{{background:#490202;color:#ff7b72}} .st-queued{{background:#122d4f;color:#79c0ff}}
.st-unapplied{{background:#21262d;color:#8b949e}}
</style></head><body>
<h1>Unified Bookmark Ledger ({len(rows)} entries)</h1>
<div class="bar">{buttons}<input id="q" type="search" placeholder="Filter by keyword, author, or file..."></div>
<table><thead><tr><th>Status</th><th>Date</th><th>Source</th><th>Item</th><th>Detail</th></tr></thead>
<tbody id="rows">{"".join(tr_html)}</tbody></table>
<script>
let cur="ALL";
const q=document.getElementById("q"), rows=[...document.querySelectorAll("#rows tr")];
function apply(){{const s=q.value.toLowerCase();rows.forEach(r=>{{const ok=(cur==="ALL"||r.dataset.status===cur)&&(!s||r.textContent.toLowerCase().includes(s));r.style.display=ok?"":"none";}});}}
document.querySelectorAll(".btn").forEach(b=>b.onclick=()=>{{document.querySelectorAll(".btn").forEach(x=>x.classList.remove("active"));b.classList.add("active");cur=b.dataset.filter;apply();}});
document.querySelector('.btn[data-filter="ALL"]').classList.add("active");
q.oninput=apply;
</script></body></html>
"""


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        lj = t / "ledger.json"
        lj.write_text(
            json.dumps([
                {"id": "1001", "st": "A", "reviewed": "Nov 20", "author": "alice", "title": "CLI tool", "url": "https://x.com/alice/status/1001", "what": "Shipped script"},
                {"id": "1002", "st": "P", "reviewed": "Nov 21", "author": "bob", "title": "Prompt", "url": "https://x.com/bob/status/1002", "what": "Staged patch"},
                {"id": "1004", "st": "X", "reviewed": "Nov 22", "author": "dan", "title": "Pinning", "url": "https://x.com/dan/status/1004", "what": "Unapplied"},
                {"id": "1005", "st": "X", "reviewed": "Nov 22", "author": "eve", "title": "Archives", "url": "https://x.com/eve/status/1005", "what": "Unapplied"},
            ]),
            encoding="utf-8",
        )
        nd = t / "nightly"
        nd.mkdir()
        (nd / "2026-11-25.md").write_text(
            "| # | Priority | Bookmark | Possible use | Next |\n|---|---|---|---|---|\n"
            "| 1 | Act now | https://x.com/carol/status/1003 | Offline guide | Stage |\n"
            "| 2 | Low | https://x.com/alice/status/1001 | Duplicate | Skip |\n",
            encoding="utf-8",
        )
        sd = t / "sprint-2026-11-27"
        sd.mkdir()
        (sd / "QUEUE.md").write_text(
            "1. **[BK-1]** Offline guide (https://x.com/carol/status/1003)\n"
            "2. **[BK-2]** Still queued item\n"
            "- `[BK-3]` Colliding wave tag (https://x.com/eve/status/1005)\n"
            "- `[BK-3]` Canonical tag (https://x.com/dan/status/1004)\n"
            "- `[BK-4]` Duplicate alias for shipped status (https://x.com/dan/status/1004)\n",
            encoding="utf-8",
        )
        (sd / "SHIPPED.md").write_text(
            "- Started: 2026-11-27T01:00:00Z\n"
            "- 02:30 | Round 2 (`[BK-1]`) | Shipped offline_check.py\n"
            "- 03:00 | Round 3 (`[BK-3]`) | Shipped dan pinning (https://x.com/dan/status/1004)\n"
            "- **[BK-9]** Standalone sprint script shipped\n",
            encoding="utf-8",
        )
        (sd / "BLOCKED.md").write_text(
            "- Started: 2026-11-27T01:00:00Z\n"
            "- (2026-11-27 02:15) | OAuth setup | Needs human login\n",
            encoding="utf-8",
        )

        rows = parse_ledger_json(lj)
        seen = {_status_id(r.url) for r in rows if _status_id(r.url)}
        rows.extend(parse_nightly_dir(nd, seen))
        rows.extend(parse_sprint_dir(sd, rows))
        # Expected: 1001 (APPLIED), 1002 (STAGED), 1003 (APPLIED), 1004 (APPLIED), 1005 (UNAPPLIED), BK-9 (APPLIED), BLK-1 (BLOCKED), BK-2 (QUEUED) = 8
        assert len(rows) == 8, f"Expected 8 deduped rows, got {len(rows)}"
        by_id = {_status_id(r.url): r for r in rows if _status_id(r.url)}
        assert by_id["1003"].status == "APPLIED"
        assert by_id["1004"].status == "APPLIED"
        assert by_id["1005"].status == "UNAPPLIED"
        assert not any(r.key == "queue:BK-4" for r in rows)
        md = render_markdown(rows)
        ht = render_html(rows)
        assert "✅ APPLIED" in md and 'data-filter="APPLIED"' in ht
    print(json.dumps({"self_test": "PASS", "deduped_rows": 8}))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build unified HTML + MD bookmark ledger.")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--ledger-json", type=Path)
    parser.add_argument("--nightly-dir", type=Path)
    parser.add_argument("--sprint-dir", type=Path)
    parser.add_argument("--out-html", type=Path)
    parser.add_argument("--out-md", type=Path)
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    rows: list[LedgerRow] = []
    seen_ids: set[str] = set()
    if args.ledger_json:
        rows.extend(parse_ledger_json(args.ledger_json))
        seen_ids.update(_status_id(r.url) for r in rows if _status_id(r.url))
    if args.nightly_dir:
        rows.extend(parse_nightly_dir(args.nightly_dir, seen_ids))
    if args.sprint_dir:
        rows.extend(parse_sprint_dir(args.sprint_dir, rows))

    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(render_markdown(rows), encoding="utf-8")
    if args.out_html:
        args.out_html.parent.mkdir(parents=True, exist_ok=True)
        args.out_html.write_text(render_html(rows), encoding="utf-8")

    counts: dict[str, int] = {}
    for r in rows:
        counts[r.status] = counts.get(r.status, 0) + 1
    print(json.dumps({"total": len(rows), "counts": counts}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
