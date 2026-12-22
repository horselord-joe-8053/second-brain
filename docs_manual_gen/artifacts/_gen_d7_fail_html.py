#!/usr/bin/env python3
"""Emit §8.3 hierarchical HTML from TYPE_B_B20 results.jsonl (d7_trace + leg contexts)."""

from __future__ import annotations

import html
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_MANUAL_SUITE = REPO / "tests/retail_multi_profiles/data/retail-manual-qa-test-suite.json"
_TICKET_CSV = REPO / "scripts/retail/sim_data/profiles/fru_us_1000_100/service_queries.csv"
_M90_RESULTS = REPO / "ops/runs/retail-lane-abcd-raw/m90-evo18-d7-v2-20261028/results.jsonl"
_PDF_PAGE_H2 = re.compile(r"^## PDF page\s+(\d+)\s*$", re.MULTILINE)


def _parent_bundled_id(qid: str) -> str:
    """Map BND-E08N-alt → BND-E08 for shared root-cause templates."""
    if qid.endswith("N-alt"):
        return qid[: -len("N-alt")]
    return qid


def _load_manual_by_id() -> dict[str, dict]:
    """Index TYPE_A_M90 manual anchor rows by question id."""
    data = json.loads(_MANUAL_SUITE.read_text())
    out: dict[str, dict] = {}
    for model in data.get("models") or []:
        for q in model.get("questions") or []:
            if q.get("id"):
                out[str(q["id"])] = q
    return out


def _load_ticket_corpus() -> dict[str, dict[str, str]]:
    """ticket_id → customer_query_text + resolution_text from sim CSV."""
    import csv

    out: dict[str, dict[str, str]] = {}
    if not _TICKET_CSV.is_file():
        return out
    with _TICKET_CSV.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            tid = (row.get("ticket_id") or "").strip()
            if not tid:
                continue
            out[tid] = {
                "customer_query_text": (row.get("customer_query_text") or "").strip(),
                "resolution_text": (row.get("resolution_text") or "").strip(),
            }
    return out


def _format_ticket_query_resolution(
    ticket_id: str,
    corpus: dict[str, dict[str, str]],
    hit: dict | None = None,
    *,
    max_chars: int = 520,
) -> str:
    """HTML block: customer intake + resolution for one past ticket."""
    hit = hit or {}
    cust = str(hit.get("customer_query_text") or "").strip()
    res = str(hit.get("resolution_text") or "").strip()
    if not cust or not res:
        row = corpus.get(ticket_id) or {}
        cust = cust or str(row.get("customer_query_text") or "").strip()
        res = res or str(row.get("resolution_text") or "").strip()
    parts: list[str] = []
    if cust:
        c = cust if len(cust) <= max_chars else cust[: max_chars - 1] + "…"
        parts.append(f"<strong>Customer:</strong> {esc(c)}")
    if res:
        parts.append(f"<strong>Resolution:</strong> {esc(res)}")
    return "<br>".join(parts) if parts else "—"


def _format_manual_anchor(q: dict) -> str:
    """Human-readable expected manual source from anchor row."""
    refs = q.get("reference_points") or []
    lines = [f"<strong>Anchor id:</strong> <code>{esc(str(q.get('id') or ''))}</code>"]
    if q.get("question"):
        lines.append(f"<strong>Manual fact (TYPE_A_M90):</strong> {esc(str(q['question']))}")
    if q.get("answer"):
        lines.append(f"<strong>Gold manual answer:</strong> {esc(str(q['answer']))}")
    for rp in refs[:3]:
        pdf = rp.get("pdf_relative_path") or "?"
        page = rp.get("page_number")
        reason = rp.get("reason") or ""
        md = f"raw/sources/fridge-docs_md/{Path(str(pdf)).parent.name}/user-guide.md"
        if "repair" in str(pdf).lower():
            md = md.replace("user-guide.md", "repair-guide.md")
        lines.append(
            f"• <code>{esc(md)}</code>"
            + (f" · PDF p{page}" if page else "")
            + (f" — {esc(reason)}" if reason else "")
        )
    return "<br>".join(lines)


def esc(s: str) -> str:
    return html.escape(s or "")


def _pdf_ref_to_md_relpath(pdf_relative_path: str) -> str:
    """TYPE_A_M90 PDF anchor path → Lane B markdown ``source_relpath`` (same rule as Expected manual row)."""
    pdf = Path(str(pdf_relative_path or ""))
    sku = pdf.parent.name or "unknown"
    md_name = "repair-guide.md" if "repair" in str(pdf_relative_path).lower() else "user-guide.md"
    return f"raw/sources/fridge-docs_md/{sku}/{md_name}"


def _gold_manual_targets(anchor: dict) -> list[tuple[str, int]]:
    """(md source_relpath, printed PDF page) pairs from TYPE_A_M90 reference_points."""
    out: list[tuple[str, int]] = []
    for rp in anchor.get("reference_points") or []:
        page = rp.get("page_number")
        pdf = rp.get("pdf_relative_path")
        if pdf and page is not None:
            try:
                out.append((_pdf_ref_to_md_relpath(str(pdf)), int(page)))
            except (TypeError, ValueError):
                continue
    return out


def _normalize_heading(title: str) -> str:
    """Case-fold heading for gold vs candidate comparison."""
    return re.sub(r"\s+", " ", (title or "").strip()).upper()


def _extract_page_heading(chunk_text: str) -> str:
    """First Markdown h1–h4 title in a page_heading chunk (D2 policy)."""
    for line in (chunk_text or "").splitlines():
        stripped = line.strip()
        m = re.match(r"^#{1,4}\s+(.+)$", stripped)
        if not m:
            continue
        title = m.group(1).strip()
        if "###" in title:
            title = title.split("###", 1)[0].strip()
        return title[:120] if title else "(no heading)"
    return "(no heading)"


def _load_m90_top_hits_by_anchor() -> dict[str, list[dict]]:
    """TYPE_A_M90 anchor question id → hybrid top hit rows (chunk_id + source_relpath)."""
    out: dict[str, list[dict]] = {}
    if not _M90_RESULTS.is_file():
        return out
    for line in _M90_RESULTS.read_text().splitlines():
        o = json.loads(line)
        if o.get("type") != "result":
            continue
        qid = str(o["row"].get("question_id") or "")
        if qid:
            out[qid] = list(o["row"].get("top_hits") or [])
    return out


@dataclass(frozen=True)
class _GoldManualHeadingSpec:
    """TYPE_A_M90 anchor manual fact: one PDF page plus heading(s) that carry the gold answer."""

    source_relpath: str
    pdf_page: int
    headings: frozenset[str]


def _answer_tokens_for_fallback(answer: str) -> list[str]:
    """Distinct numeric/spec tokens from TYPE_A_M90 gold answer for page-level heading fallback."""
    tokens: list[str] = []
    for m in re.finditer(r"\d+\s*°?\s*[Ff]|115\s*V|50\s*–\s*110|10\s*–\s*43|\d+\s*Hz", answer or "", re.I):
        tokens.append(m.group(0).replace(" ", ""))
    if not tokens:
        for m in re.finditer(r"\d{2,3}", answer or ""):
            tokens.append(m.group(0))
    return tokens[:6]


@dataclass
class _ChunkMeta:
    source_relpath: str
    pdf_page: int | None
    page_heading: str
    text_prefix: str


class _ChunkMetaIndex:
    """Resolve manual ``chunk_id`` → doc path + propagated PDF page (page_heading D2 policy)."""

    def __init__(self, lane_project: Path) -> None:
        self._lane_project = lane_project.resolve()
        self._by_id: dict[str, _ChunkMeta] = {}
        self._loaded_relpaths: set[str] = set()

    def meta(self, chunk_id: str) -> _ChunkMeta | None:
        """Lookup one chunk after ``ensure_ids`` has loaded its source file."""
        cid = str(chunk_id or "").strip()
        if not cid:
            return None
        return self._by_id.get(cid)

    def _ingest_source_relpath(self, rel: str) -> None:
        """Index every page_heading chunk in one markdown source file."""
        if rel in self._loaded_relpaths:
            return
        md_path = self._lane_project / rel
        if not md_path.is_file():
            return
        sys.path.insert(0, str(REPO / "tests/retail_multi_profiles"))
        from lib.raw_chunking import chunks_for_source_file  # noqa: WPS433
        from lib.raw_corpus import RawSourceFile, sha256_file  # noqa: WPS433

        src = RawSourceFile(
            source_relpath=rel,
            absolute_path=md_path,
            model_id=md_path.parent.name,
            content_sha256=sha256_file(md_path),
            size_bytes=md_path.stat().st_size,
            mtime_ns=md_path.stat().st_mtime_ns,
        )
        current_page: int | None = None
        for chunk in chunks_for_source_file(src, policy="page_heading"):
            m = _PDF_PAGE_H2.search(chunk.text)
            if m:
                current_page = int(m.group(1))
            self._by_id[chunk.chunk_id] = _ChunkMeta(
                source_relpath=chunk.source_relpath,
                pdf_page=current_page,
                page_heading=_extract_page_heading(chunk.text),
                text_prefix=(chunk.text or "")[:600],
            )
        self._loaded_relpaths.add(rel)

    def ensure_ids(self, chunk_ids: list[str]) -> None:
        """Load chunk metadata for any ids not yet indexed."""
        missing = [c for c in chunk_ids if c and c not in self._by_id]
        if not missing:
            return
        for md_path in sorted(self._lane_project.glob("raw/sources/fridge-docs_md/**/*.md")):
            if not missing:
                break
            rel = md_path.relative_to(self._lane_project).as_posix()
            before = len(self._by_id)
            self._ingest_source_relpath(rel)
            if len(self._by_id) > before:
                missing = [c for c in missing if c not in self._by_id]

    def iter_on_page(self, source_relpath: str, pdf_page: int) -> list[_ChunkMeta]:
        """All indexed chunks on a given PDF page (requires ``_ingest_source_relpath`` first)."""
        self._ingest_source_relpath(source_relpath)
        return [
            m
            for m in self._by_id.values()
            if m.source_relpath == source_relpath and m.pdf_page == pdf_page
        ]


def _resolve_gold_heading_spec(
    anchor: dict,
    *,
    chunk_index: _ChunkMetaIndex,
    m90_hits: list[dict],
) -> _GoldManualHeadingSpec | None:
    """Gold manual = TYPE_A_M90 anchor PDF page + heading(s) from TYPE_A_M90 top hits on that page (fallback: answer-bearing chunk)."""
    targets = _gold_manual_targets(anchor)
    if not targets:
        return None
    rel, page = targets[0]
    headings: set[str] = set()
    for hit in m90_hits[:5]:
        cid = str(hit.get("chunk_id") or "")
        chunk_index.ensure_ids([cid])
        meta = chunk_index.meta(cid)
        if not meta or meta.pdf_page != page or meta.source_relpath != rel:
            continue
        headings.add(_normalize_heading(meta.page_heading))
    if not headings:
        tokens = _answer_tokens_for_fallback(str(anchor.get("answer") or ""))
        for meta in chunk_index.iter_on_page(rel, page):
            blob = (meta.text_prefix or "").replace(" ", "")
            if tokens and all(t.replace(" ", "") in blob for t in tokens[:2]):
                headings.add(_normalize_heading(meta.page_heading))
        if not headings:
            for meta in chunk_index.iter_on_page(rel, page):
                if meta.page_heading and meta.page_heading != "(no heading)":
                    headings.add(_normalize_heading(meta.page_heading))
                    break
    if not headings:
        headings.add("")
    return _GoldManualHeadingSpec(rel, page, frozenset(headings))


def _chunk_matches_gold_heading(meta: _ChunkMeta | None, spec: _GoldManualHeadingSpec | None) -> bool:
    if not meta or not spec:
        return False
    if meta.source_relpath != spec.source_relpath or meta.pdf_page != spec.pdf_page:
        return False
    return _normalize_heading(meta.page_heading) in spec.headings


def _format_gold_heading_spec(spec: _GoldManualHeadingSpec | None) -> str:
    if not spec:
        return "—"
    labels = sorted(h for h in spec.headings if h) or ["(no heading)"]
    return (
        f"<code>{esc(_short_doc_label(spec.source_relpath))}</code> · "
        f"<strong>p{spec.pdf_page}</strong> · "
        + ", ".join(f"<em>{esc(h)}</em>" for h in labels)
    )


def _short_doc_label(source_relpath: str) -> str:
    """Compact path for HTML (model folder + filename)."""
    p = Path(source_relpath or "")
    if len(p.parts) >= 2:
        return f"{p.parent.name}/{p.name}"
    return p.name or source_relpath or "—"


def _manual_row_html(
    rank: int,
    chunk_id: str,
    *,
    chunk_index: _ChunkMetaIndex,
    gold_spec: _GoldManualHeadingSpec | None,
) -> str:
    """One manual candidate: doc · page · page_heading; ✓ only when heading matches TYPE_A_M90 gold spec."""
    chunk_index.ensure_ids([chunk_id])
    meta = chunk_index.meta(chunk_id)
    if meta is None:
        body = "<em>chunk metadata unavailable</em>"
    else:
        doc = esc(_short_doc_label(meta.source_relpath))
        page_s = f"p{meta.pdf_page}" if meta.pdf_page is not None else "p?"
        heading = esc(meta.page_heading or "(no heading)")
        is_gold = _chunk_matches_gold_heading(meta, gold_spec)
        badge = (
            ' <span style="background:#c8e6c9;padding:1px 4px">✓ gold page heading</span>'
            if is_gold
            else ' <span style="background:#ffcdd2;padding:1px 4px">≠ gold heading</span>'
        )
        body = (
            f"<code>{doc}</code> · <strong>{esc(page_s)}</strong> · "
            f"<em>{heading}</em>{badge}"
        )
    return (
        f'<tr><td style="background:#e3f2fd;width:22%"><strong>M{rank}</strong><br>'
        f'<small><code>{esc(str(chunk_id)[:12])}…</code></small></td>'
        f'<td style="background:#fafafa">{body}</td></tr>\n'
    )


def chunk_snip_from_context(manual_ctx: str, chunk_id: str, n: int = 100) -> str:
    """Best-effort snippet for chunk_id from formatted manual packet."""
    if not manual_ctx or not chunk_id:
        return ""
    parts = re.split(r"---\s*", manual_ctx)
    for i in range(1, len(parts), 2):
        if i + 1 >= len(parts):
            break
        body = parts[i + 1]
        if chunk_id[:8] in body or chunk_id in body:
            t = re.sub(r"\s+", " ", body.strip())
            return t[:n] + ("…" if len(t) > n else "")
    return "(see merged manual packet)"


def ticket_unit_html(tu: dict, *, ticket_corpus: dict[str, dict[str, str]]) -> str:
    rows = ""
    for h in tu.get("hits") or []:
        kept = h.get("kept")
        bg = "#e8f5e9" if kept else "#fafafa"
        badge = (
            '<span style="background:#c8e6c9;padding:1px 4px">kept</span>'
            if kept
            else '<span style="background:#ffcdd2;padding:1px 4px">below gate</span>'
        )
        tid = str(h.get("ticket_id") or "")
        body = _format_ticket_query_resolution(tid, ticket_corpus, h)
        rows += (
            f'<tr><td style="background:#fff3e0;width:22%">{badge}<br>'
            f'<code>{esc(tid)}</code><br>'
            f'cos={esc(str(h.get("cosine_similarity") or ""))}<br>'
            f'<small>mode C · similarity vs <em>customer intake</em> embedding</small></td>'
            f'<td style="background:{bg}">{body}</td></tr>\n'
        )
    return (
        f'<table style="width:100%;margin:6px 0;border-collapse:collapse;font-size:0.92em">'
        f'<tr style="background:#fff3e0"><th colspan="2" style="text-align:left;padding:4px 8px">'
        f'Unit {tu.get("unit_index", "?") + 1} ticket sub-query</th></tr>'
        f'<tr><td colspan="2" style="background:#fffde7;padding:6px"><em>{esc(tu.get("query") or "")}</em></td></tr>'
        f"{rows}</table>"
    )


def _merged_hits_gold_heading(
    merged_chunk_ids: list[str],
    chunk_index: _ChunkMetaIndex,
    gold_spec: _GoldManualHeadingSpec | None,
) -> bool:
    """True if any merged manual chunk matches TYPE_A_M90 gold page + page_heading."""
    for cid in merged_chunk_ids:
        chunk_index.ensure_ids([str(cid)])
        if _chunk_matches_gold_heading(chunk_index.meta(str(cid)), gold_spec):
            return True
    return False


def _trace_ticket_u1_hits(d7_trace: dict) -> list[dict]:
    """First decomposed ticket unit hits (symptom unit) from ``d7_trace.ticket_units``."""
    units = d7_trace.get("ticket_units") or []
    if not units:
        return []
    return list(units[0].get("hits") or [])


def _trace_manual_unit(d7_trace: dict, index: int) -> dict:
    """One manual unit trace row by zero-based index."""
    mus = d7_trace.get("manual_units") or []
    if index < len(mus):
        return mus[index] or {}
    return {}


def _root_cause_html(
    qid: str,
    run_row: dict,
    *,
    gold_spec: _GoldManualHeadingSpec | None,
    merged_gold_heading: bool,
) -> str:
    """Deep chain: why each leg missed gold-bearing evidence, then why the bundle answer still failed judge."""
    manual_ctx = run_row.get("manual_leg_context") or ""
    exp_tid = str(run_row.get("expected_ticket_id") or "")
    top2 = run_row.get("ticket_ids_returned") or []
    ticket_ok = exp_tid in top2[:2]
    has_115 = bool(re.search(r"115\s*V|115\s*volt", manual_ctx, re.I))
    has_ambient = bool(re.search(r"50\s*[°º]?\s*F|50\s*–\s*110|10\s*–\s*43|10\s*°?\s*C\s*.*43", manual_ctx, re.I))
    gold_page = f"p{gold_spec.pdf_page}" if gold_spec else "—"
    trace = run_row.get("d7_trace") or {}
    pfda_pool = list((trace.get("pfda") or {}).get("pool_ids") or [])
    u1_hits = _trace_ticket_u1_hits(trace)
    u1_cos = ", ".join(
        f"<code>{esc(str(h.get('ticket_id') or ''))}</code> cos={esc(str(h.get('cosine_similarity') or ''))}"
        for h in u1_hits[:2]
    )
    mu2 = _trace_manual_unit(trace, 1)
    mu2_rq = str(mu2.get("retrieve_query") or "")
    scope_note = (
        f"<code>{esc(str(run_row.get('manual_filter_brand') or ''))}</code> · "
        f"<code>{esc(str(run_row.get('manual_filter_oem_model') or ''))}</code> "
        "(SQL / <code>ProductFilter</code> on manual chunks)"
    )

    intro = '<p><strong>Verdict:</strong> '
    body = ""

    if run_row.get("pass"):
        parent = _parent_bundled_id(qid)
        intro += "Judge <strong>PASS</strong> — bundled answer matches gold on required facts.</p>"
        body = (
            "<ol style=\"margin:6px 0 6px 20px\">"
            f"<li><strong>Query experiment:</strong> Alt wording vs parent <code>{esc(parent)}</code> — "
            "compare manual merge row and judge outcome in §8.3 baseline.</li>"
            f"<li><strong>Manual leg:</strong> Gold page-heading in merge: "
            f"{'<strong>yes</strong>' if merged_gold_heading else 'no'} · 50–110 °F in "
            f"<code>manual_leg_context</code>: {'yes' if has_ambient else 'no'}.</li>"
            f"<li><strong>Ticket leg:</strong> Expected id in top-2: "
            f"{'yes' if ticket_ok else 'no (twins may still supply resolution text)'}.</li>"
            "</ol>"
        )
        return intro + body

    if qid == "BND-E05":
        intro += "Judge conclusion is <strong>fair</strong>.</p>"
        body = (
            "<ol style=\"margin:6px 0 6px 20px\">"
            "<li><strong>Ticket leg (OK):</strong> U1 ranks gold "
            f"<code>{esc(exp_tid)}</code> #1; PFDA keeps it in answer top-2 — not the judge break.</li>"
            "<li><strong>Manual leg (miss):</strong>"
            "<ol type=\"a\" style=\"margin:4px 0 4px 18px\">"
            f"<li><strong>Scope:</strong> {scope_note}.</li>"
            "<li><strong>U2 compound query:</strong> One retrieve over the full unit blends ice-maker context "
            "with <em>outlet/circuit</em>; hybrid ranks p12 heading chunks (<em>INSTALLATION INSTRUCTIONS</em>) "
            "not sibling <em>WARNING</em> / <em>(no heading)</em> bodies with <strong>115 V / 60 Hz / 15–20 A</strong>.</li>"
            "<li><strong>Merge:</strong> U1 ice/troubleshooting pages crowd merged top-5; "
            f"115 V {'found' if has_115 else '<strong>absent</strong>'} in <code>manual_leg_context</code>.</li>"
            "</ol></li>"
            "<li><strong>Bundle LLM:</strong> Excerpts-only — partial outlet text without inventing numerics.</li>"
            "</ol>"
        )
    elif _parent_bundled_id(qid) == "BND-E08":
        intro += "Judge conclusion is <strong>fair</strong>.</p>"
        u2_unit = str(mu2.get("customer_unit") or "").lower()
        u2_ambient_only = "technician" not in u2_unit and "check or replace" not in u2_unit
        if u2_ambient_only:
            manual_u2_reason = (
                "<li><strong>U2 (ambient-only, droptech):</strong> Decomposed unit is only "
                f"<em>{esc(str(mu2.get('customer_unit') or ''))}</em> — removing the old technician "
                "clause did <strong>not</strong> fix retrieval. Hybrid on "
                f"<code>{esc(mu2_rq[:120])}{'…' if len(mu2_rq) > 120 else ''}</code> still "
                "misses user-guide installation p27 (50–110 °F lives in “Select a site” prose); "
                "TYPE_A_M90 E01 hits that page via lexical + hybrid, not dense wording alone.</li>"
                "<li><strong>Cross-unit merge:</strong> U1 manual still pulls dispenser-oriented pages "
                "(p61, …); merged top-5 RRF has no ✓ gold page-heading on p27.</li>"
            )
        else:
            manual_u2_reason = (
                "<li><strong>Compound U2:</strong> Technician + ambient in one retrieve → repair-guide "
                "diagnostic chunks dominate; p27 not in merge.</li>"
            )
        body = (
            "<ol style=\"margin:6px 0 6px 20px\">"
            "<li><strong>Ticket leg (miss):</strong>"
            "<ol type=\"a\" style=\"margin:4px 0 4px 18px\">"
            "<li><strong>λ / FRU (mode C):</strong> Boost applies only when a <em>pool candidate’s</em> "
            "<code>search_text</code> contains the same FRU as the subquery. E103 is only on an "
            "<strong>open</strong> row → among resolved candidates λ adds <strong>0 to all</strong> — "
            "FRU does not break ties between resolved twins.</li>"
            "<li><strong>Why twins win on U1:</strong> Kept "
            f"{u1_cos or 'hits (see table)'}; gold <code>{esc(exp_tid)}</code> is outside "
            "<strong>k=2</strong> (~dense rank <strong>6</strong>, cos≈0.858 vs top≈0.894) — template "
            "“runs very slowly” intakes embed closer than gold “Intake … FRU-E110”.</li>"
            f"<li><strong>PFDA pool:</strong> <code>{esc(', '.join(pfda_pool))}</code> — gold never listed.</li>"
            "</ol></li>"
            "<li><strong>Manual leg (miss):</strong>"
            "<ol type=\"a\" style=\"margin:4px 0 4px 18px\">"
            f"<li><strong>Scope:</strong> {scope_note}.</li>"
            f"{manual_u2_reason}"
            f"<li>Gold on {esc(gold_page)}; 50–110 °F "
            f"{'present' if has_ambient else '<strong>absent</strong>'} in "
            "<code>manual_leg_context</code>.</li>"
            "</ol></li>"
            "<li><strong>Bundle LLM:</strong> Answer may include filter/flush from ticket context but "
            "cannot state ambient band without manual excerpt — judge requires both halves of bundled gold.</li>"
            "</ol>"
        )
    elif qid == "BND-H08":
        intro += "Judge conclusion is <strong>fair</strong> on citation style; manual substance largely OK.</p>"
        body = (
            "<ol style=\"margin:6px 0 6px 20px\">"
            "<li><strong>Ticket leg (miss, E08 cluster):</strong> Symptom-only slow-dispenser U1; λ neutral when "
            "no resolvable FRU in pool. Twins "
            f"<code>{esc(', '.join(top2[:2]))}</code> in PFDA; gold "
            f"<code>{esc(exp_tid)}</code> cut by k=2 / template similarity — same resolution class as E08.</li>"
            "<li><strong>Manual leg (partial):</strong> Freezer subquery hits ✓ gold page-heading (p37) in merge.</li>"
            "<li><strong>Bundle LLM (policy):</strong> Internal ticket ids in customer text — judge FAIL.</li>"
            "</ol>"
        )
    elif _parent_bundled_id(qid) == "BND-H10":
        intro += "Judge conclusion is <strong>fair</strong>.</p>"
        u2_unit = str(mu2.get("customer_unit") or "").lower()
        u2_ambient_only = (
            "electrical part" not in u2_unit
            and "room-temperature range is safe for operation" not in u2_unit
        )
        if u2_ambient_only:
            manual_miss = (
                "<li><strong>Manual leg:</strong> U2 is ambient-only (install-site wording); "
                f"50–110 °F {'in merged packet' if has_ambient else '<strong>not</strong> in merged top-5'}; "
                f"gold page-heading in merge: {'yes' if merged_gold_heading else 'no'}.</li>"
            )
        else:
            manual_miss = (
                "<li><strong>Manual leg (miss):</strong> Compound U2 (electrical + ambient) steers to "
                "repair-guide; p27 ambient "
                f"{'in packet' if has_ambient else 'not in packet'}.</li>"
            )
        body = (
            "<ol style=\"margin:6px 0 6px 20px\">"
            "<li><strong>Ticket leg (miss):</strong>"
            "<ol type=\"a\" style=\"margin:4px 0 4px 18px\">"
            "<li><strong>λ / FRU:</strong> Query FRU-E104 ≠ gold intake FRU-E154; no E104 bump among resolved "
            "candidates → ranking is dense+lexical only.</li>"
            "<li><strong>Twins vs gold:</strong> "
            f"<code>{esc(', '.join(top2[:2]))}</code> match hum+warm+app-normal template at higher cos than "
            f"gold <code>{esc(exp_tid)}</code> but share the same start-relay resolution.</li>"
            "</ol></li>"
            f"{manual_miss}"
            "<li><strong>Bundle LLM:</strong> Relay from ticket context; ambient from manual when p27 in packet.</li>"
            "</ol>"
        )
    else:
        intro += "See ticket/manual/PFDA rows above.</p>"
        body = (
            f"<p style=\"margin:4px 0\">Ticket in top-2: {'yes' if ticket_ok else 'no'} · "
            f"Gold page-heading in merge: {'yes' if merged_gold_heading else 'no'}.</p>"
        )

    return intro + body


def _recommended_fixes_html(qid: str) -> str:
    """At most two deterministic product/eval fixes per judge-FAIL row."""
    fixes: dict[str, list[str]] = {
        "BND-E05": [
            "<strong>Clausal manual retrieve:</strong> Split manual units on coordinated questions; "
            "run <code>{model_id} {clause}</code> hybrid retrieve per clause with existing "
            "<code>ProductFilter</code>; merge chunks before top-5 RRF.",
            "<strong>Page-complete p12 expand:</strong> When any hit is on anchor PDF p12 for the scoped SKU, "
            "union all <code>page_heading</code> chunks on that (file, page) into the answer packet.",
        ],
        "BND-E08": [
            "<strong>Clausal manual retrieve:</strong> Retrieve ambient-range clause separately from "
            "“technician check or replace” (same brand/model filter — no new anchor-id router).",
            "<strong>Deeper PFDA ticket pool:</strong> Increase per-symptom-unit <code>k_tickets</code> so dense "
            "~rank-6 gold enters listwise pool; λ unchanged (recall cutoff, not FRU tuning).",
        ],
        "BND-H08": [
            "<strong>Answer prompt guard:</strong> Forbid internal <code>T-…</code> ids in customer-facing prose.",
            "<strong>Eval / pool (optional):</strong> Widen PFDA pool or score resolution match when twins share "
            "filter/flush text — if strict ticket-id top-2 remains the metric.",
        ],
        "BND-H10": [
            "<strong>Clausal manual retrieve:</strong> Same as E08 for compound U2 units.",
            "<strong>Eval label hygiene:</strong> Align ask FRU with resolved gold intake when testing code "
            "stories; separate from pool-depth / clausal manual fixes.",
        ],
    }
    items = fixes.get(qid, ["Re-run with deeper trace (rank@20) and adjust eval labels or D7 k per plan §8."])
    shown = items[:2]
    lis = "".join(f"<li>{item}</li>" for item in shown)
    return f"<ol style=\"margin:6px 0 6px 16px\">{lis}</ol>"


def manual_unit_html(
    mu: dict,
    *,
    chunk_index: _ChunkMetaIndex,
    gold_spec: _GoldManualHeadingSpec | None,
) -> str:
    rows = ""
    for i, cid in enumerate(mu.get("chunk_ids") or [], 1):
        rows += _manual_row_html(
            i, str(cid), chunk_index=chunk_index, gold_spec=gold_spec
        )
    return (
        f'<table style="width:100%;margin:6px 0;border-collapse:collapse;font-size:0.92em">'
        f'<tr style="background:#e3f2fd"><th colspan="2" style="text-align:left;padding:4px 8px">'
        f'Unit {mu.get("unit_index", "?") + 1} manual sub-query · {mu.get("latency_ms", "?")} ms</th></tr>'
        f'<tr><td colspan="2" style="background:#e8f4fd;padding:6px">'
        f'<strong>Customer unit:</strong> <em>{esc(mu.get("customer_unit") or "")}</em><br>'
        f'<strong>Retrieve query:</strong> {esc(mu.get("retrieve_query") or "")}</td></tr>'
        f"{rows}</table>"
    )


def question_block(
    qid: str,
    run_row: dict,
    qmeta: dict,
    *,
    manual_by_id: dict[str, dict],
    ticket_corpus: dict[str, dict[str, str]],
    chunk_index: _ChunkMetaIndex,
    m90_by_anchor: dict[str, list[dict]],
) -> str:
    trace = run_row.get("d7_trace") or {}
    units = trace.get("units") or []
    cand = (run_row.get("candidate_answer") or "").strip()
    judge = run_row.get("judge_rationale") or ""
    gold = qmeta.get("answer") or run_row.get("gold_answer") or ""
    ticket_ctx = (run_row.get("ticket_leg_context") or "")[:800]
    manual_ctx = run_row.get("manual_leg_context") or ""
    merged_t = trace.get("merged_ticket_ids") or []
    pfda = trace.get("pfda") or {}
    pfda_selected = pfda.get("selected_ids") or run_row.get("ticket_ids_returned") or []
    merged_m = trace.get("merged_manual_chunk_ids") or []

    slug = qid.lower().replace("_", "-")
    out = (
        f'<h4 id="bnd-evo18-detail-{slug}" '
        f'style="color:#00695c;font-size:1em;font-weight:600;margin-top:0.75em">{qid}</h4>\n'
    )
    out += (
        '<table style="width:100%;border-collapse:collapse;margin-bottom:8px">'
        '<thead><tr style="background:#5e35b1;color:white">'
        '<th style="width:14%">Layer</th><th>Detail</th></tr></thead><tbody>\n'
    )
    out += (
        f'<tr><td style="background:#ede7f6"><strong>Root</strong></td>'
        f'<td style="background:#fafafa">{esc(qmeta.get("question") or "")}</td></tr>\n'
    )
    out += (
        f'<tr><td style="background:#ede7f6"><strong>Gold (bundled)</strong></td>'
        f'<td style="background:#f5f5f5">{esc(gold)}</td></tr>\n'
    )
    exp_tid = str(
        run_row.get("expected_ticket_id")
        or (qmeta.get("expected_ticket_ids") or [""])[0]
        or ""
    )
    in_top2 = exp_tid in (run_row.get("ticket_ids_returned") or [])[:2]
    t_bg = "#e8f5e9" if in_top2 else "#fff8e1"
    exp_body = _format_ticket_query_resolution(exp_tid, ticket_corpus)
    out += (
        f'<tr><td style="background:#ede7f6;vertical-align:top"><strong>Expected ticket</strong></td>'
        f'<td style="background:{t_bg}"><code>{esc(exp_tid)}</code>'
        + (" · <span style=\"background:#c8e6c9;padding:1px 4px\">in top-2</span>" if in_top2 else " · <span style=\"background:#ffcdd2;padding:1px 4px\">not in top-2</span>")
        + f"<br><br>{exp_body}"
        + "</td></tr>\n"
    )
    anchor_id = str(qmeta.get("manual_anchor_question_id") or "")
    anchor = manual_by_id.get(anchor_id) or {}
    gold_spec = _resolve_gold_heading_spec(
        anchor,
        chunk_index=chunk_index,
        m90_hits=m90_by_anchor.get(anchor_id) or [],
    )
    anchor_body = _format_manual_anchor(anchor) if anchor else esc(anchor_id or "—")
    if gold_spec:
        anchor_body += (
            f'<br><br><strong>Gold page heading (TYPE_A_M90 on anchor page):</strong> '
            f"{_format_gold_heading_spec(gold_spec)}"
        )
    out += (
        f'<tr><td style="background:#ede7f6;vertical-align:top"><strong>Expected manual</strong></td>'
        f'<td style="background:#e8f4fd">{anchor_body}</td></tr>\n'
    )
    out += (
        f'<tr><td style="background:#ede7f6;vertical-align:top"><strong>D7 split</strong></td>'
        f'<td style="background:#fafafa">'
        f'<p><strong>{len(units)} units</strong> · min ticket cosine '
        f'<code>{esc(str(trace.get("min_ticket_cosine") or ""))}</code></p>'
        f'<ol style="margin:4px 0 8px 20px">'
        + "".join(f"<li><em>{esc(u)}</em></li>" for u in units)
        + "</ol></td></tr>\n"
    )

    out += (
        f'<tr><td style="background:#fff3e0;vertical-align:top"><strong>Ticket legs</strong>'
        f'<br><small>one per unit</small></td><td style="background:#fffde7">'
    )
    for tu in trace.get("ticket_units") or []:
        out += ticket_unit_html(tu, ticket_corpus=ticket_corpus)
    out += (
        f'<div style="margin:8px 0;padding:6px;background:#fff3e0;border:1px solid #e65100">'
        f'<strong>Decomposed ticket pool</strong> (pre-PFDA): '
        + ", ".join(f"<code>{esc(t)}</code>" for t in merged_t)
        + "</div>"
        f"</td></tr>\n"
    )

    pfda_mode = esc(str(pfda.get("mode") or "—"))
    pool_ids = pfda.get("pool_ids") or []
    anchor_ids = pfda.get("anchor_ids") or []
    out += (
        f'<tr><td style="background:#ffecb3;vertical-align:top"><strong>PFDA</strong>'
        f'<br><small>pick from decomposed</small></td><td style="background:#fff8e1">'
        f'<p><strong>Listwise rerank</strong> on full question · mode <code>{pfda_mode}</code></p>'
        f'<p><strong>Anchor leg</strong> (full question): '
        + ", ".join(f"<code>{esc(t)}</code>" for t in anchor_ids)
        + "</p>"
        f'<p><strong>Deduped pool</strong> ({len(pool_ids)} ids): '
        + ", ".join(f"<code>{esc(t)}</code>" for t in pool_ids)
        + "</p>"
        f'<div style="margin:8px 0;padding:6px;background:#c8e6c9;border:1px solid #2e7d32">'
        f'<strong>Selected top-2 for answer LLM:</strong> '
        + ", ".join(f"<code>{esc(t)}</code>" for t in pfda_selected)
        + f' (expected: <code>{esc(run_row.get("expected_ticket_id") or "")}</code>)</div>'
    )
    for tid in pfda_selected:
        out += (
            f'<p style="margin:6px 0 6px 12px;font-size:0.92em">'
            f'<code>{esc(str(tid))}</code><br>'
            f'{_format_ticket_query_resolution(str(tid), ticket_corpus)}</p>'
        )
    out += (
        f'<p><strong>Context excerpt:</strong><br><small>{esc(ticket_ctx)}…</small></p>'
        f"</td></tr>\n"
    )

    out += (
        f'<tr><td style="background:#e3f2fd;vertical-align:top"><strong>Manual legs</strong>'
        f'<br><small>one per unit → RRF</small></td><td style="background:#e8f4fd">'
    )
    all_cids: list[str] = []
    for mu in trace.get("manual_units") or []:
        all_cids.extend(str(c) for c in mu.get("chunk_ids") or [])
    all_cids.extend(str(c) for c in merged_m)
    chunk_index.ensure_ids(all_cids)
    for mu in trace.get("manual_units") or []:
        out += manual_unit_html(
            mu, chunk_index=chunk_index, gold_spec=gold_spec
        )
    merged_bits: list[str] = []
    for c in merged_m:
        chunk_index.ensure_ids([str(c)])
        meta = chunk_index.meta(str(c))
        if meta:
            doc = esc(_short_doc_label(meta.source_relpath))
            page = f"p{meta.pdf_page}" if meta.pdf_page is not None else "p?"
            hdg = esc(meta.page_heading or "")
            hit = _chunk_matches_gold_heading(meta, gold_spec)
            tag = " ✓" if hit else ""
            merged_bits.append(f"<code>{doc} {page} · {hdg}{tag}</code>")
        else:
            merged_bits.append(f"<code>{esc(str(c)[:12])}…</code>")
    out += (
        f'<div style="margin:8px 0;padding:6px;background:#a5d6a7;border:1px solid #2e7d32">'
        f"<strong>Merged manual top-5 (doc · p# · heading, ✓ = gold page heading):</strong> "
        + ", ".join(merged_bits)
        + "</div></td></tr>\n"
    )

    merged_gold_heading = _merged_hits_gold_heading(merged_m, chunk_index, gold_spec)
    out += (
        f'<tr><td style="background:#ffecb3"><strong>Bundle LLM</strong></td>'
        f'<td style="background:#fff8e1"><pre style="white-space:pre-wrap;margin:0;font-size:0.88em">'
        f"{esc(cand[:1400])}</pre></td></tr>\n"
    )
    passed = bool(run_row.get("pass"))
    if passed:
        judge_cell = (
            f'<span style="background:#2e7d32;color:white;padding:2px 6px">PASS</span> {esc(judge)}'
        )
        judge_bg = "#e8f5e9"
    else:
        judge_cell = (
            f'<span style="background:#c62828;color:white;padding:2px 6px">FAIL</span> {esc(judge)}'
        )
        judge_bg = "#ffebee"
    out += (
        f'<tr><td style="background:#ffcdd2"><strong>Judge</strong></td>'
        f'<td style="background:{judge_bg}">{judge_cell}</td></tr>\n'
    )
    out += (
        f'<tr><td style="background:#fce4ec;vertical-align:top"><strong>Root cause</strong>'
        f'<br><small>deep · vs judge</small></td>'
        f'<td style="background:#fff5f5">'
        f"{_root_cause_html(qid, run_row, gold_spec=gold_spec, merged_gold_heading=merged_gold_heading)}"
        f"</td></tr>\n"
    )
    fix_html = (
        "<p><em>No code fix required — query-only pass vs parent baseline.</em></p>"
        if passed
        else _recommended_fixes_html(_parent_bundled_id(qid))
    )
    out += (
        f'<tr><td style="background:#e8eaf6;vertical-align:top"><strong>Recommended fixes</strong>'
        f'<br><small>≤2 deterministic</small></td><td style="background:#f3f4fb">'
        f"{fix_html}"
        f"</td></tr>\n"
    )
    out += "</tbody></table>\n"
    return out


def generate_alt_query_section(
    run_id: str,
    question_ids: list[str],
    *,
    parent_run_id: str = "b20-evo18-d7-v3-droptech-full-20261029",
    section_label: str = "8.5",
    section_slug: str = "bnd-evo18-d7-alt-query",
) -> str:
    """§8.5-style HTML for alt-query slice (pass + fail)."""
    results_path = REPO / "ops/runs/retail-bundled-qa" / run_id / "results.jsonl"
    if not results_path.is_file():
        raise SystemExit(f"Missing {results_path}")

    suite = json.loads(
        (REPO / "tests/retail_multi_profiles/data/retail-bundled-qa-b20.json").read_text()
    )
    by_id = {q["id"]: q for q in suite["questions"]}
    manual_by_id = _load_manual_by_id()
    ticket_corpus = _load_ticket_corpus()
    m90_by_anchor = _load_m90_top_hits_by_anchor()

    rows_by_id: dict[str, dict] = {}
    for line in results_path.read_text().splitlines():
        o = json.loads(line)
        if o.get("type") != "result":
            continue
        r = o["row"]
        qid = str(r.get("question_id") or "")
        if qid in question_ids:
            rows_by_id[qid] = r

    pass_n = sum(1 for qid in question_ids if rows_by_id.get(qid, {}).get("pass"))
    total = len(question_ids)

    parts = [
        f'<h3 id="{esc(section_slug)}" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">'
        f"{esc(section_label)} EVO18-D7 v3 alt customer queries ({pass_n}/{total} pass)</h3>\n"
        f"<p><strong>Slice run:</strong> <code>{esc(run_id)}</code> · same stack as "
        f"<code>{esc(parent_run_id)}</code> (D2-PACK-PAGE · D7 v3 PFDA). "
        f"JSONL: <code>ops/runs/retail-bundled-qa/{esc(run_id)}/results.jsonl</code>.</p>\n"
        "<p><strong>Hypothesis:</strong> Unit-2 wording aligned with <em>installation site</em> / "
        "<em>ambient</em> (not cabinet “operating” or compound electrical+ambient) improves manual p27 "
        "recall without changing gold labels.</p>\n"
        "<table>\n<thead>\n"
        '<tr style="background:#1565c0;color:white">'
        "<th>Id</th><th>Parent</th><th>U2 intent</th><th>Judge</th><th>Manual ✓ p27 heading</th></tr>\n"
        "</thead>\n<tbody>\n"
    ]
    meta_rows = [
        (
            "BND-E08N-alt",
            "BND-E08",
            "install location · site temperature range",
        ),
        (
            "BND-H10N-alt",
            "BND-H10",
            "ambient-only U2; leveled in U1",
        ),
        (
            "BND-H10N-site",
            "BND-H10",
            "installation site temperature range",
        ),
    ]
    notes = {row[0]: (row[1], row[2]) for row in meta_rows}
    for alt_id in question_ids:
        parent_id, u2_note = notes.get(alt_id, (_parent_bundled_id(alt_id), "query variant"))
        row = rows_by_id.get(alt_id) or {}
        passed = row.get("pass")
        judge_bg = "#c8e6c9" if passed else "#ffcdd2"
        judge_lbl = "PASS" if passed else "FAIL"
        trace = row.get("d7_trace") or {}
        lane_path = Path(str(row.get("manual_lane_path") or REPO / "brain/retail-md"))
        chunk_index = _ChunkMetaIndex(lane_path)
        anchor_id = str((by_id.get(alt_id) or {}).get("manual_anchor_question_id") or "")
        anchor = manual_by_id.get(anchor_id) or {}
        gold_spec = _resolve_gold_heading_spec(
            anchor,
            chunk_index=chunk_index,
            m90_hits=m90_by_anchor.get(anchor_id) or [],
        )
        merged_m = trace.get("merged_manual_chunk_ids") or []
        merged_gold = _merged_hits_gold_heading(merged_m, chunk_index, gold_spec)
        parts.append(
            f'<tr><td style="background:#e3f2fd"><strong>{esc(alt_id)}</strong></td>'
            f"<td><code>{esc(parent_id)}</code></td>"
            f"<td>{esc(u2_note)}</td>"
            f'<td style="background:{judge_bg}"><strong>{judge_lbl}</strong></td>'
            f"<td>{'yes' if merged_gold else 'no'}</td></tr>\n"
        )
    parts.append("</tbody></table>\n")
    parts.append(
        "<p><strong>Legend:</strong> same as §8.3. Regenerate: "
        f"<code>./scripts/py docs_manual_gen/artifacts/_gen_d7_fail_html.py {esc(run_id)} "
        f"--section alt --ids {esc(','.join(question_ids))}</code></p>\n"
    )
    for qid in question_ids:
        row = rows_by_id.get(qid)
        if not row:
            parts.append(f"<p><em>Missing result for {esc(qid)}</em></p>\n")
            continue
        lane_path = Path(str(row.get("manual_lane_path") or REPO / "brain/retail-md"))
        chunk_index = _ChunkMetaIndex(lane_path)
        parts.append(
            question_block(
                qid,
                row,
                by_id.get(qid, {}),
                manual_by_id=manual_by_id,
                ticket_corpus=ticket_corpus,
                chunk_index=chunk_index,
                m90_by_anchor=m90_by_anchor,
            )
        )
    return "\n".join(parts)


def main() -> None:
    argv = sys.argv[1:]
    run_id = argv[0] if argv else "b20-evo18-d7-v2-20261028"
  b20-evo18-d7-v2-20261028ilter_ids: list[str] | None = None
    if "--section" in argv:
        idx = argv.index("--section")
        section = argv[idx + 1] if idx + 1 < len(argv) else "fail"
    if "--ids" in argv:
        idx = argv.index("--ids")
        raw = argv[idx + 1] if idx + 1 < len(argv) else ""
        filter_ids = [x.strip() for x in raw.split(",") if x.strip()]

    if section == "alt" and filter_ids:
        label = "8.5"
        slug = "bnd-evo18-d7-alt-query"
        if "--label" in argv:
            li = argv.index("--label")
            label = argv[li + 1] if li + 1 < len(argv) else label
        if "--slug" in argv:
            si = argv.index("--slug")
            slug = argv[si + 1] if si + 1 < len(argv) else slug
        html_out = generate_alt_query_section(
            run_id, filter_ids, section_label=label, section_slug=slug
        )
        out_path = REPO / "docs_manual_gen/artifacts/_b20_alt_query_section_fragment.html"
        out_path.write_text(html_out)
        print(f"{out_path} ({len(filter_ids)} alt rows from {run_id})")
        return

    results_path = REPO / "ops/runs/retail-bundled-qa" / run_id / "results.jsonl"
    if not results_path.is_file():
        raise SystemExit(f"Missing {results_path}")

    suite = json.loads(
        (REPO / "tests/retail_multi_profiles/data/retail-bundled-qretail-bundled-qa-b20.json   )
    by_id = {q["id"]: q for q in suite["questions"]}
    manual_by_id = _load_manual_by_id()
    ticket_corpus = _load_ticket_corpus()
    m90_by_anchor = _load_m90_top_hits_by_anchor()

    fails: list[tuple[str, dict]] = []
    total = 0
    for line in results_path.read_text().splitlines():
        o = json.loads(line)
        if o.get("type") != "result":
            continue
        total += 1
        r = o["row"]
        if not r.get("pass"):
            fails.append((r["question_id"], r))

    fail_order = {"BND-E05": 0, "BND-E08": 1, "BND-H10": 2}
    fails.sort(key=lambda pair: (fail_order.get(pair[0], 99), pair[0]))

    pass_n = total - len(fails)
    fail_ids = [qid for qid, _ in fails]

    parts = [
        f'<h3 id="bnd-evo18-d7-fail-five" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">'
        f"8.3 EVO18-D7 v3 judge failures ({pass_n}/{total} pass)</h3>\n"
        f"<p><strong>Canonical run:</strong> <code>{esc(run_id)}</code> · D2-PACK-PAGE · "
        f"<strong>D7 v3 PFDA</strong> · TYPE_B_B20 gold on "
        f"<code>feature/evo-19-query-remove-tech</code> (droptech copy on E08/H08/H10). "
        f"JSONL: <code>ops/runs/retail-bundled-qa/{esc(run_id)}/results.jsonl</code>.</p>\n"
        "<p><strong>Ticket similarity (mode C):</strong> Vector cosine and lexical rank use each ticket&apos;s "
        "<strong>customer intake</strong> only (<code>query_embedding</code> / <code>search_text</code>); "
        "<strong>resolution</strong> is for display and the answer LLM, not proximity.</p>\n"
        f"<p><strong>Active failures ({len(fails)}):</strong> "
        + ", ".join(f"<code>{esc(fid)}</code>" for fid in fail_ids)
        + ". "
        "<strong>BND-H08</strong> passed after droptech wording (was a §8.3 row on goldfix) — omitted here.</p>\n"
        "<table>\n<thead>\n"
        '<tr style="background:#1565c0;color:white">'
        "<th>Id</th><th>Primary break</th><th>Ticket in top-2</th><th>Manual gold heading in merge</th></tr>\n"
        "</thead>\n<tbody>\n"
        "<tr><td style=\"background:#e3f2fd\"><strong>BND-E05</strong></td>"
        "<td>Manual — 115 V / Hz / amperage missing despite ticket OK</td>"
        "<td><span style=\"background:#c8e6c9;padding:1px 4px\">yes</span></td>"
        "<td>no ✓ on p12 gold headings</td></tr>\n"
        "<tr><td style=\"background:#fff3e0\"><strong>BND-E08</strong></td>"
        "<td>Ticket pool + manual ambient (p27); U2 ambient-only after droptech</td>"
        "<td><span style=\"background:#ffcdd2;padding:1px 4px\">no</span></td>"
        "<td>no ✓ p27</td></tr>\n"
        "<tr><td style=\"background:#e3f2fd\"><strong>BND-H10</strong></td>"
        "<td>Ticket twins + compound U2 (electrical + ambient) → no p27 band</td>"
        "<td><span style=\"background:#ffcdd2;padding:1px 4px\">no</span></td>"
        "<td>no ✓ p27</td></tr>\n"
        "</tbody></table>\n"
        "<p>Each table: <strong>Expected ticket/manual</strong>, per-unit legs, PFDA, merged manual top-5, "
        "deep <strong>Root cause</strong>, ≤2 <strong>Recommended fixes</strong>. Regenerate: "
        f"<code>./scripts/py docs_manual_gen/artifacts/_gen_d7_fail_html.py {esc(run_id)}</code></p>\n"
        "<p><strong>Baseline:</strong> goldfix <code>b20-evo18-d7-v3-goldfix-20261028</code> wab20-evo18-d7-v3-goldfix-20261028ong> with four failures (included <strong>BND-H08</strong>). Droptech full run "
        f"<strong>{pass_n}/{total}</strong>.</p>\n"
        "<p><strong>Legend:</strong> "
        '<span style="background:#ede7f6;padding:2px 6px">Root / split</span> '
        '<span style="background:#fff3e0;padding:2px 6px">Ticket per unit</span> '
        '<span style="background:#e3f2fd;padding:2px 6px">Manual M1–M5 (doc · p# · page_heading vs TYPE_A_M90 gold heading)</span> '
        '<span style="background:#ffecb3;padding:2px 6px">PFDA top-2</span> '
        '<span style="background:#c8e6c9;padding:2px 6px">Manual merge</span> '
        '<span style="background:#fce4ec;padding:2px 6px">Root cause (deep)</span> '
        '<span style="background:#e8eaf6;padding:2px 6px">Recommended fixes</span>.</p>'
    ]
    for qid, row in fails:
        lane_path = Path(str(row.get("manual_lane_path") or REPO / "brain/retail-md"))
        chunk_index = _ChunkMetaIndex(lane_path)
        parts.append(
            question_block(
                qid,
                row,
                by_id.get(qid, {}),
                manual_by_id=manual_by_id,
                ticket_corpus=ticket_corpus,
                chunk_index=chunk_index,
                m90_by_anchor=m90_by_anchor,
            )
        )

    out_path = REPO / "docs_manual_gen/artifacts/_d7_fail_section_fragment.html"
    out_path.write_text("\n".join(parts))
    print(f"{out_path} ({len(fails)} failures from {run_id})")


if __name__ == "__main__":
    main()
