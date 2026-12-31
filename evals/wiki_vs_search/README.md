# Wiki or direct search for big-picture questions?

A test that compares a compiled wiki with direct search. The more documents an answer is spread over, the more a wiki should help. Plan and pass rules: `claude_gen/refactor_plans/wip/REFACTOR_WIKI_BIG_PICTURE.md`.

**State:** the test itself works with a free pretend AI. The real AI and the real wiki app are not connected yet, so there is no result.

## Try it (free)

```bash
python3.12 -m venv .venv && .venv/bin/python -m pip install pytest pyyaml tantivy numpy
.venv/bin/python -m pytest -q tests/wiki_vs_search
.venv/bin/python -m evals.wiki_vs_search.run --pretend --tiny --out evals/wiki_vs_search/runs/try
```

Every answer is saved at once. The same command continues a stopped run.

## How it works

| File | Job |
|---|---|
| `world.py`, `phrases.py` | Create a made-up fridge retailer from a seed: a table of facts and 120 documents |
| `questions.py` | 40 questions; the expected facts are computed from the table |
| `check_world.py` | Rejects a company if a fact is missing, a document gives the answer away, or half the documents are enough |
| `search.py` | Direct search, and the strong search that works on top of either side |
| `wiki_app.py` | Asks the wiki app, with its own search and links |
| `answer.py`, `score.py` | Same text limit and answer limit for all; the judge does not know who answered |
| `verdict.py` | True, false or too close to call |
| `run.py` | Runs everything and stops before the token limit |

## Patterns hidden in the documents

One defect behind many complaints and most repeat calls, a defect that grows, a wrong belief in the stores, a repair that does not last, a rule nobody follows, a slow supplier with a usual excuse, an expensive model, and a second defect in each city. Final companies replace two of them with patterns that the practice companies never show.
