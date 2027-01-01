"""Runs every system on every question, saves each answer, and applies the pass rules.

    .venv/bin/python -m evals.wiki_vs_search.run --pretend --tiny --out <folder>

--real uses the paid AI and the running wiki app. It needs --max-usd, OPENAI_API_KEY,
LLM_WIKI_API_TOKEN and --wiki-root with one built project per company (practice-1, ...).
--estimate prints the expected cost and sends nothing.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path
from statistics import mean

REPO = Path(__file__).resolve().parents[2]
for _p in (str(REPO), str(REPO / "scripts" / "retail")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from retail_brain.answer_manuals import FixtureWikiClient, LlmWikiHttpClient  # noqa: E402

from .ai import Ai, Metered, PretendAi, tokens  # noqa: E402
from .answer import answer, fill_text  # noqa: E402
from .check_world import check, sound_company  # noqa: E402
from .questions import Question  # noqa: E402
from .real_ai import Budget, OpenAi, estimate  # noqa: E402
from .score import judge_answer, score  # noqa: E402
from .search import Embed, Hit, RawSearch, Searcher, pretend_embed, strong_search  # noqa: E402
from .verdict import Pair, decide  # noqa: E402
from .wiki_app import AppNotReady, WikiSearch, check_running, live_check, unbuilt_documents  # noqa: E402
from .world import World, reword  # noqa: E402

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


def pick_company(seed: int, size: str, texts: Path | None = None) -> tuple[World, list[Question]]:
    """A sound company, with fewer questions if it is small. ``texts`` holds its reworded documents."""
    world, questions = sound_company(seed, size=size)
    if texts:
        new = json.loads(texts.read_text(encoding="utf-8"))
        world = dataclasses.replace(world, documents=tuple(dataclasses.replace(d, text=new[d.key]) for d in world.documents))
        if problems := check(world, questions):
            raise SystemExit(f"{texts} is not sound: {problems}")
    each = {"tiny": {1: 1, 3: 1, 10: 2}, "trial": {1: 4, 3: 4, 10: 4}}.get(size)
    if each:
        questions = [q for w, n in each.items() for q in [q for q in questions if q.width == w][:n]]
    return world, questions


def write_documents(world: World, ai: Ai, file: Path) -> int:
    """Let the AI reword every document and save the texts. Returns how many changed."""
    with ThreadPoolExecutor(4) as pool:
        new = list(pool.map(lambda d: reword(d, ai), world.documents))
    file.write_text(json.dumps({d.key: d.text for d in new}, indent=1, ensure_ascii=False), encoding="utf-8")
    return sum(a.text != b.text for a, b in zip(new, world.documents, strict=True))


def pretend_wiki(world: World) -> Searcher:
    """Stands in for the app: one page per document."""
    return WikiSearch(FixtureWikiClient({f"wiki/sources/{d.key}.md": d.text for d in world.documents}))


def real_wiki(project: Path, world: World) -> Searcher:
    """The running app, after checking that it was built from exactly these documents."""
    sources = {p.stem: p.read_text(encoding="utf-8") for p in (project / "raw" / "sources").glob("*.md")}
    if sources != {d.key: d.text for d in world.documents}:
        raise AppNotReady(f"{project} does not hold the documents of this company")
    if missing := unbuilt_documents(project):
        raise AppNotReady(f"{project}: no page for {', '.join(missing)}")
    return WikiSearch(LlmWikiHttpClient(str(project)))


def run_company(name: str, world: World, questions: list[Question], ai: Ai, out: Path, limit: int, rows: list[dict], wiki: Searcher, embed: Embed) -> int:
    """Answer and score what is still missing for one company. Returns the number of new answers."""
    done = {(r["company"], r["question"], r["system"]) for r in rows}
    texts = {d.key: d.text for d in world.documents}
    raw = RawSearch(texts, embed, out / f"index-{name}")
    new = 0
    with (out / "answers.jsonl").open("a", encoding="utf-8") as file:
        for q in questions:
            for system in SYSTEMS:
                if (name, q.key, system) in done:
                    continue
                room = ALL_DOCUMENTS if system == "paste_all" else limit
                hits = hits_for(system, q.text, raw, wiki, world, ai)
                text = fill_text(hits, room)
                findings = answer(q.text, text, ai)
                judged = judge_answer(q.text, list(q.facts), findings, ai)
                row = {
                    "company": name, "question": q.key, "kind": q.kind, "width": q.width, "system": system,
                    "score": score(len(q.facts), judged), "found": sorted(judged.found),
                    "expected": len(q.facts), "contradictions": judged.contradictions,
                    "text_tokens": len(text) // 4, "read": [h.key for h in hits if h.text[:80] in text], "findings": findings,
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
    p.add_argument("--real", action="store_true", help="the paid AI and the running wiki app")
    p.add_argument("--estimate", action="store_true", help="print the expected cost; sends nothing")
    p.add_argument("--max-usd", type=float, help="with --real: stop before this many US dollars")
    p.add_argument("--wiki-root", type=Path, help="with --real: folder with the built wiki projects")
    p.add_argument("--write-documents", action="store_true", help="with --real: only reword the documents into --wiki-root (practice-1.json, ...)")
    p.add_argument("--size", choices=("tiny", "trial", "full"), default="full", help="12, 40 or 120 documents")
    p.add_argument("--tiny", action="store_const", const="tiny", dest="size", help="same as --size tiny")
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
    seeds = [int(s) for s in a.seeds.split(",")]
    def texts(seed: int) -> Path | None:
        file = a.wiki_root / f"practice-{seed}.json" if a.wiki_root else None
        return file if file and file.exists() else None

    companies = {f"practice-{s}": pick_company(s, a.size, texts(s)) for s in seeds}
    documents = sum(len(w.documents) for w, _ in companies.values())
    if a.estimate:
        usd = sum(estimate(len(w.documents), sum(tokens(d.text) for d in w.documents), len(q), a.limit) for w, q in companies.values())
        return {"documents": documents, "questions": sum(len(q) for _, q in companies.values()), "usd": round(usd, 2)}
    if not a.out:
        p.error("--out is needed")
    if a.pretend == a.real:
        p.error("choose --pretend (free) or --real (paid)")
    key = os.environ.get("OPENAI_API_KEY", "")
    if a.real and not (a.max_usd and a.wiki_root and key):
        p.error("--real needs --max-usd, --wiki-root and the environment variable OPENAI_API_KEY")
    if a.write_documents and a.real:
        a.out.mkdir(parents=True, exist_ok=True)
        ai = OpenAi(Budget(a.max_usd, a.out / "spent.json"), key=key)
        # A second run would change documents that a wiki may already be built from.
        todo = {n: w for s, (n, (w, _)) in zip(seeds, companies.items(), strict=True) if not texts(s)}
        changed = {n: write_documents(w, ai, a.wiki_root / f"{n}.json") for n, w in todo.items()}
        return {"reworded": changed, "usd": round(ai.budget.spent, 4)}
    if a.real:
        check_running()
        wikis = {n: real_wiki((a.wiki_root / n).resolve(), w) for n, (w, _) in companies.items()}
    else:
        wikis = {n: pretend_wiki(w) for n, (w, _) in companies.items()}
    a.out.mkdir(parents=True, exist_ok=True)
    settings = {"size": a.size, "limit": a.limit, "pretend": a.pretend}
    saved = a.out / "settings.json"
    if saved.exists() and json.loads(saved.read_text()) != settings:
        p.error(f"{a.out} holds answers made with other settings; use another folder")
    saved.write_text(json.dumps(settings))
    paid = OpenAi(Budget(a.max_usd, a.out / "spent.json"), key=key) if a.real else None
    ai = Metered(paid or PretendAi(), max_tokens=a.max_tokens)
    embed = paid.embed if paid else pretend_embed
    rows, new = load_answers(a.out / "answers.jsonl"), 0
    for name, (world, questions) in companies.items():
        new += run_company(name, world, questions, ai, a.out, a.limit, rows, wikis[name], embed)
    report = make_report(rows, pretend=a.pretend, documents=documents, new=new, used=ai.used)
    (a.out / "report.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
