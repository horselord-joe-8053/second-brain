"""Runs every system on every question, saves each answer, and applies the pass rules.

    .venv/bin/python -m evals.wiki_vs_search.run --pretend --tiny --out <folder>

Only the free pretend mode exists so far. The real AI and the real wiki app come with
phases 3 and 4 of the plan.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from statistics import mean

REPO = Path(__file__).resolve().parents[2]
for _p in (str(REPO), str(REPO / "scripts" / "retail")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from retail_brain.answer_manuals import FixtureWikiClient, LlmWikiHttpClient  # noqa: E402

from .ai import Ai, Metered, PretendAi  # noqa: E402
from .answer import answer, fill_text  # noqa: E402
from .check_world import sound_company  # noqa: E402
from .questions import Question  # noqa: E402
from .score import judge_answer, score  # noqa: E402
from .search import Hit, RawSearch, Searcher, pretend_embed, strong_search  # noqa: E402
from .verdict import Pair, decide  # noqa: E402
from .wiki_app import WikiSearch, check_running, live_check  # noqa: E402
from .world import World  # noqa: E402

SYSTEMS = ("raw_simple", "raw_strong", "wiki_simple", "wiki_strong", "paste_all")
ALL_DOCUMENTS = 10**9  # text limit of the system that reads everything


def hits_for(system: str, question: str, raw: Searcher, wiki: Searcher, world: World, ai: Ai) -> list[Hit]:
    """The texts that one system gives to the answering AI."""
    if system == "paste_all":
        return [Hit(d.key, d.text) for d in world.documents]
    side = raw if system.startswith("raw") else wiki
    return strong_search(side, question, ai) if system.endswith("strong") else side.search(question)


def load_answers(path: Path) -> list[dict]:
    """Read saved answers. A line that was cut off by a crash is dropped and asked again."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            print("one incomplete line dropped; it will be asked again", flush=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return rows


def run_company(name: str, world: World, questions: list[Question], ai: Ai, out: Path, limit: int, rows: list[dict]) -> int:
    """Answer and score what is still missing for one company. Returns the number of new answers."""
    done = {(r["company"], r["question"], r["system"]) for r in rows}
    texts = {d.key: d.text for d in world.documents}
    raw = RawSearch(texts, pretend_embed, out / f"index-{name}")
    wiki = WikiSearch(FixtureWikiClient({f"wiki/sources/{k}.md": t for k, t in texts.items()}))
    new = 0
    with (out / "answers.jsonl").open("a", encoding="utf-8") as file:
        for q in questions:
            for system in SYSTEMS:
                if (name, q.key, system) in done:
                    continue
                room = ALL_DOCUMENTS if system == "paste_all" else limit
                text = fill_text(hits_for(system, q.text, raw, wiki, world, ai), room)
                findings = answer(q.text, text, ai)
                judged = judge_answer(q.text, list(q.facts), findings, ai)
                row = {
                    "company": name, "question": q.key, "kind": q.kind, "width": q.width, "system": system,
                    "score": score(len(q.facts), judged), "found": sorted(judged.found),
                    "expected": len(q.facts), "contradictions": judged.contradictions,
                    "text_tokens": len(text) // 4, "findings": findings,
                }
                file.write(json.dumps(row, ensure_ascii=False) + "\n")
                file.flush()
                rows.append(row)
                new += 1
                print(f"{name} {q.key} {system}: {row['score']:.0f}", flush=True)
    return new


def make_report(rows: list[dict], *, pretend: bool, documents: int, new: int, used: int) -> dict:
    """Averages per system and width, and the verdict for the main comparison."""
    by = {(r["company"], r["question"], r["system"]): r for r in rows}
    pairs = [
        Pair(r["company"], r["width"], r["score"], by[(r["company"], r["question"], "raw_strong")]["score"])
        for r in rows
        if r["system"] == "wiki_strong"
    ]
    widths = sorted({r["width"] for r in rows})
    return {
        "pretend": pretend,
        "note": "Pretend AI: the numbers say nothing about wiki or search." if pretend else "",
        "documents": documents,
        "questions": len(pairs),
        "new_answers": new,
        "tokens_used": used,
        "systems": {
            s: {str(w): round(mean(r["score"] for r in rows if r["system"] == s and r["width"] == w), 1) for w in widths}
            for s in SYSTEMS
        },
        "verdict": asdict(decide(pairs)),
    }


def main(argv: list[str] | None = None) -> dict:
    """Command line entry."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pretend", action="store_true", help="free stand-in AI; proves only that the parts fit")
    p.add_argument("--tiny", action="store_true", help="12 documents and 4 questions")
    p.add_argument("--seeds", default="1", help="practice companies, for example 1,2,3")
    p.add_argument("--limit", type=int, default=8000, help="text limit per question, in tokens")
    p.add_argument("--max-tokens", type=int, default=50_000_000, help="stop before this many tokens")
    p.add_argument("--check-app", type=Path, metavar="PROJECT", help="check a small project built by the real app; the token comes from LLM_WIKI_API_TOKEN")
    p.add_argument("--ask", action="append", default=[], help="a search for --check-app; can be repeated")
    p.add_argument("--out", type=Path)
    a = p.parse_args(argv)
    if a.check_app:
        check_running()
        project = a.check_app.resolve()
        return live_check(project, LlmWikiHttpClient(str(project)), a.ask or ["problems"])
    if not a.out:
        p.error("--out is needed")
    if not a.pretend:
        p.error("the real AI is not connected yet (phases 3 and 4); use --pretend")
    a.out.mkdir(parents=True, exist_ok=True)
    settings = {"tiny": a.tiny, "limit": a.limit, "pretend": a.pretend}
    saved = a.out / "settings.json"
    if saved.exists() and json.loads(saved.read_text()) != settings:
        p.error(f"{a.out} holds answers made with other settings; use another folder")
    saved.write_text(json.dumps(settings))
    ai = Metered(PretendAi(), max_tokens=a.max_tokens)
    rows, new, documents = load_answers(a.out / "answers.jsonl"), 0, 0
    for seed in [int(s) for s in a.seeds.split(",")]:
        world, questions = sound_company(seed, size="tiny" if a.tiny else "full")
        if a.tiny:
            by_width = {w: [q for q in questions if q.width == w] for w in (1, 3, 10)}
            questions = by_width[1][:1] + by_width[3][:1] + by_width[10][:2]
        documents += len(world.documents)
        new += run_company(f"practice-{seed}", world, questions, ai, a.out, a.limit, rows)
    report = make_report(rows, pretend=a.pretend, documents=documents, new=new, used=ai.used)
    (a.out / "report.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
