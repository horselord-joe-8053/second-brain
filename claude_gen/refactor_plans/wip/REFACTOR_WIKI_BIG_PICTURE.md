# Does a compiled wiki beat RAG on big-picture questions?

Written with: onlyref skill
Date: 2027-01-01, corrected the same day: the wiki is tested as it is before anything is added to it
Replaces, for this question: `docs_manual_gen/ref_plan/new/REFACTOR_A1_A3_W20_DEMONSTRATION_RECOVERY.md` and the test part of `REFACTOR_A1_WIKI_HG_P3.md` in the same folder. Their results stay as history.

## Outline

- [Background](#background) (context only)

1. [Goal](#1-goal)
2. [What exists now](#2-what-exists-now)
3. [What others found](#3-what-others-found)
4. [Decisions](#4-decisions)
5. [Project facts](#5-project-facts)
6. [Structure](#6-structure)
7. [Phases](#7-phases)
8. [Verification](#8-verification)
9. [Later](#9-later)
10. [Readiness](#10-readiness)

## Background

**This section is context, not work to do.** It records what the user explained on 2027-01-01, and what the files show.

Each folder in `brain/` is one wiki ("vault"): raw documents in `raw/`, pages written by the app in `wiki/`. The raw folders are source data, so no notes belong inside them.

| Folder | What the user explained | What the files show |
|---|---|---|
| `retail` | The original PDFs, with a very basic text extraction that is probably poor | 4 PDFs. The extraction in `raw/parsed/` has scrambled letters in places |
| `retail-txt` | Text taken from the manuals. The result was very limited and of no use | The raw text is nearly complete: it has 95 to 99% of the different words in `retail-md`. But every page is one long line, without headings, lists or tables. **The wiki made from it is what is thin:** 4 source pages of 241 to 636 words and 10 concept pages, from about 56,000 words |
| `retail-md` | Manuals converted to Markdown by a strong ChatGPT model, with pictures of the pages | 4 manuals, 3 news files and 109 pictures of full pages, linked from the manuals. Used by the final tests |
| `retail-md-learned` | **Interpreted, not copied.** ChatGPT was told to act as an experienced refrigerator technician, read the PDFs and write very detailed notes | 32 files, about 56,500 words, with IDs, evidence labels, page numbers and typical customer questions |

The original PDF manuals are in `docs_manual_gen/assets/raw/fridge-docs`.

The user also explained that the original app took too little from each document. That is why they added the detail levels to their fork.

**What we conclude from this:**

- **Good raw text is not enough.** `retail-txt` holds nearly all the words, yet its wiki kept about 3% of them in its source pages. The loss happens in the app, when it writes the pages.
- **The page pictures distorted the old wiki.** The app also processes `png` files, so each of the 109 pictures became its own document. 109 of 116 source pages come from one picture, and 122 of 139 concept pages are based only on pictures. That probably explains many of the thin pages that cover one brand.
- **`retail-md-learned` is not neutral evidence.** An AI had already digested its documents before the wiki saw them. A result there mixes the notes with the wiki.
- **The detail level matters.** The default in the fork is still "low", which allows entity and concept pages of "one short paragraph each". Which level built each folder is not known.

## 1. Goal

**Golden objective (user, 2027-01-02).** A hybrid second brain with two legs, an LLM Wiki and RAG including RRF, that acts as a chief of staff: it answers high-level questions well, and detailed questions well too.

**Sub-objective.** Find out when each leg works better, and prove that the wiki beats RAG in at least some situations. Otherwise one of them would be enough.

**Hypothesis.** The wiki works better for big-picture questions.

**Condition for every change to the wiki: it stays general.** It must work for all kinds of material. A change that only helps the documents or questions of a test does not count.

**The claim we test:** the more documents an answer is spread over, the more a compiled wiki beats RAG.

We ask two questions, one after the other, and report them separately:

1. **Is the wiki good enough as it is?** The unchanged LLM Wiki, with its own search and its links between pages, against RAG.
2. **Only if it falls short: does an extra layer help?** The same wiki plus theme pages that describe patterns across documents. This layer is our addition, not a standard part of LLM Wiki.

Each question gets one of three answers by rules fixed beforehand: **true**, **false**, or **too close to call**.

Out of scope: the smart router, Hermes, the README and the website page.

## 2. What exists now

The wiki is built by a fork of LLM Wiki (repository `llm-wiki`, checked out as `nu_llm_wiki` beside this repository, branch `feature/evo-12-enhance-detail-levels`). The test wiki is `brain/retail-md`.

| Finding | Evidence |
|---|---|
| Pages are linked, mostly within one brand | Links in the text, a `related` field, and merging of pages with the same name. The app's search follows these links. In `brain/retail-md`, 656 of 672 links join pages that share a brand, 2 join different brands, 14 lead nowhere. With three brands and seven documents there was little to connect |
| No step describes a pattern across many documents | `buildGenerationPrompt` in `src/lib/ingest.ts` asks for a source summary, entity pages, concept pages and a log line, for one document at a time. `brain/retail-md` has 0 comparison and 0 synthesis pages, although its `schema.md` lists both |
| Pages are merged only under the same file name | 128 of 139 concept pages cover one brand; 2 cover three |
| The overview is never written | The prompt forbids it and no other code does it. `overview.md` is one line of placeholder text |
| The table of contents loses pages | `updateBoundedRecentIndexSection` keeps the latest 200 lines. In `brain/retail-md`, 75 of 279 pages are missing from it, its sections are empty, and entries are titles without a summary. The AI reads this file to learn what already exists |
| Long documents are read whole but written thin | A document over the limit (at most 300,000 characters) is read in parts. All its pages must then fit in one answer of 8,192 to 32,768 tokens. In `brain/retail-md`, 64,335 words of sources became 11,375 words of concept pages and 4,262 of entity pages |
| The earlier changes in the fork deepen single documents | Detail levels, full copies of sources and the service-manual profile add facts per document. None adds connections between documents |

The old test could not settle the claim: 7 source files; broad questions without a provable answer; and the wiki received about three to four times more text than RAG. On broad briefings the wiki scored 35 and RAG 42 out of 100.

**How the old tests used the app:** the user opened `brain/retail-md` in the LLM Wiki desktop app, which read `raw/sources/` and wrote `wiki/`. The tests then asked the running app over its local connection (`LlmWikiHttpClient` in `scripts/retail/retail_brain/answer_manuals.py`), naming that folder (lane B in `config/retail-ingest-lanes.yaml`). The app returned its 5 best pages.

**Conclusion:** the claim has not been tested properly yet. The links may or may not be enough; the old documents cannot show it.

## 3. What others found

| Source | Finding | What we take from it |
|---|---|---|
| [Cochran 2026](https://arxiv.org/abs/2605.18490), 24 papers, 13 questions | The wiki connected papers much better. A RAG that first splits the question closed most of that gap. The wiki used about 21 times more tokens per question | Test against a **strong** RAG too, and give both sides equal text |
| [Test with 120 company documents](https://wpnews.pro/news/karpathy-s-llm-wiki-vs-rag-vs-pasting-everything-60-questions-on-the-same-120), 60 questions | Wiki 46, RAG 39 and 37, pasting everything 50. The wiki's misses on lookups and two-step questions came from the build, which silently skipped documents | Check that no document is lost. Include "paste everything" |
| [Unbiased evaluation of GraphRAG](https://arxiv.org/abs/2506.06331) | Order and length of answers sway an AI judge. Without those effects, gains shrank or vanished | Judge facts one answer at a time, with an equal length limit |
| [GraphRAG](https://arxiv.org/abs/2404.16130) | Summaries of groups of related facts help with questions about a whole collection | Build theme pages from grouped notes |
| [Summary of a Haystack](https://arxiv.org/abs/2407.01370) | Planted facts in made-up documents make summaries measurable | Plant patterns, so that every answer is provable |

The Cochran paper was read in part and the 120-document article through a mirror. The other three were read as search summaries only.

## 4. Decisions

| # | Decision | By | Why |
|---|---|---|---|
| D1 | Router and mixed questions wait | User | Settle the claim first |
| D2 | New documents and new, more abstract questions | User | The old set was too small and too specific |
| D3 | Test the wiki as it is first. Add theme pages only if it falls short | User | Otherwise we would judge our addition, not the wiki |
| D4 | Four systems: {raw documents, wiki} × {simple search, strong search}. **The wiki uses the app's own search, including its links.** Same AI, embeddings, question splitting, text limit and answer limit | Agent | The links are part of the wiki; replacing its search would switch them off |
| D5 | **Main comparison:** wiki against raw documents, both with strong search | Agent | Beating a weak rival proves little |
| D6 | Text limit 8,000 tokens per question, answer limit 200 words. All systems run again at 24,000 tokens, reported but not used for the verdict | Agent | Shows whether the wiki's gain is only "more fits in" |
| D7 | One extra system for orientation: pasting everything. In the second test, the unchanged wiki runs too | Agent | Shows the ceiling, and what theme pages add |
| D8 | Made-up fridge retailer; facts come from code, wording from an AI. Text files only, no pictures, no notes already digested by an AI | Agent | Provable answers, no private data, and no distortion as in the old folders |
| D9 | The theme prompts never mention retail, the planted patterns or the questions | Agent | Otherwise the test is rigged |
| D10 | Question 1 uses the wiki without any code change. For question 2: at most three builds on practice data, then a freeze. Each test gets new documents, created only after its freeze | Agent | Prevents tuning until it wins |
| D11 | Theme pages go into the wiki fork, in one new module. `ingest.ts` gets as few changes as possible | Agent | Easy to follow, and upstream updates stay possible |
| D12 | RAG runs in memory, without Postgres. The wiki runs in the real desktop app | Agent | Fewer parts on one side; the real thing on the other |
| D14 | "As it is" means branch `feature/evo-12-enhance-detail-levels` with detail level "high", plus embeddings switched on. All settings are recorded. Proposed, waiting for the user | Agent | The user found that the original app extracts too little and added the detail levels for that reason. Embeddings give both sides search by meaning |
| D13 | The long-PDF cleanup gets its own plan after this test | Agent | It improves exact details; this test is about connections |

### Learned while building phases 1 and 2 (2027-01-01)

- About 1 in 8 full-size companies fails its own check, mostly because half of the documents already give an answer. `sound_company` in `check_world.py` therefore takes the first sound one per seed, before any system runs.
- A company has about 30,000 tokens of text. The limit of 8,000 tokens shows a system about a quarter of it, and 24,000 most of it.
- The widths are groups: 3 means 2 to 5 documents, 10 means 6 to 23, 30 means 24 or more. "What should worry the CEO" uses 73.
- The trial of phase 4 has 40 documents and can hold a few questions of width 30.
- Wide questions share documents, so they are not fully independent. That is one more reason for several companies.
- `tantivy`, `pyyaml` and `numpy` were installed beside pytest, in `.venv`.

### Trial of phase 4, result (2027-01-02)

40 documents, 12 questions, 60 answers, 8,000 tokens of text each. Answering and judging cost 0.32 USD, rewording 0.02; building the wiki is billed to the app's key and was not measured.

| System | 1 document (4 questions) | 2 to 5 documents (4) | about 10 documents (4) |
|---|---|---|---|
| raw_simple | 100 | 62 | 88 |
| raw_strong | 100 | 81 | 88 |
| wiki_simple | 100 | 49 | 38 |
| wiki_strong | 100 | 79 | 40 |
| paste_all | 88 | 94 | 75 |

**The gate is not passed, so phase 5 does not start yet.**

- **Judge: 86% agreement (116 of 135 facts), 90% needed.** 40 answers were rated by the agent without seeing system or score. 15 of the 19 differences are in questions about late deliveries (q09, q15, q16, q17). In the other four questions it is 56 of 60 (93%). Contradictions agree in 28 of 40 answers, 18 of 20 outside those questions.
- **Those four questions are unsound in the trial.** Each supplier wrote two letters with two different reasons, so there is no "usual" reason. An answer that says so is right, and was marked as contradicting. `check_world.py` does not look for a tie. In full-size companies the usual reason leads clearly (5 letters against at most 3).
- **Other limits are met:** paste_all 75 on wide questions (at least 70), no system above 95 there.
- **The trial is too small for a verdict.** All documents together are 10,763 tokens, so 8,000 tokens show RAG about 29 of the 40. It hardly has to search.
- **The wiki is about 11 times longer than its sources:** 118,000 tokens. An average source page has 1,571 tokens for a document of 269. Only 3 to 5 pages fit in the limit, and `recurring-appliance-faults` alone has 9,288. This is a real weakness of the wiki at detail level "high", not a fault of the test.

- **Cause, suggested by the user and confirmed in the code:** `src/lib/ingest-detail-prompts.yaml` defines each level by being longer than another ("three to five times the depth of low", "significantly longer than medium"). No level looks at the length of the document. Pages about one document have a median of 920 words for 194 in the original. About a fifth of their words say what the document does *not* say.

**Open before phase 5:** make the checker reject ties; let a wider text limit show how much of the gap is length; decide with the user whether the wiki is tested with shorter pages.

### Design: how long a wiki page may be (user, 2027-01-02)

The user's rule for the detail levels: **a percentage of the document, with a minimum and a maximum.** The percentage fits the page to the document, the minimum protects very short documents, and the maximum protects the space for reading.

Target = percentage of the original, at least the minimum, **never more than the original itself**. Percentages are the user's examples; the other numbers are proposals to be tested.

| Length of the document | Low: 10%, at least 60 | Medium: 30%, at least 100 | High: 50%, at least 150 |
|---|---|---|---|
| 30 words | 30 | 30 | 30 |
| 200 words | 60 | 100 | 150 |
| 2,000 words | 200 | 600 | 1,000 |
| 20,000 words | 2,000 | 6,000 | 10,000 |

**Proposed by the agent:** the maximum applies to **each page**, about 700 words, and not to the whole document. A manual of 20,000 words at "high" then becomes about 15 pages of one topic each, plus a short overview that links to them. Nothing is cut off, and a search reads only the pages it needs. About 8 such pages fit into the limit of 8,000 tokens.

Also needed:

- **The code counts, the AI writes.** It calculates the target and puts it in the prompt as a number of words. After that it measures the page, and asks once for a shorter version if the page is far too long. An AI does not keep to a length reliably by itself.
- **The same maximum for pages that grow,** such as cities, suppliers and faults. They get longer with every document.
- **Keep every fact once.** No second copy in a table, and no list of what the document does not say.

**Built on 2027-01-02** in the wiki app, branch `feature/page-length` (`src/lib/page-length.ts`), for sources whose page stays under 700 words. Longer sources keep the older instructions until splitting is built. Merging had to change too: its prompt said to keep every claim, and the code rejected any version more than 30% shorter, so a page that had grown long could not be condensed.

**Small check with 8 documents, twice** (six repair reports, one supplier letter, one notice):

| | Old wiki | First try | Second try |
|---|---|---|---|
| Words per page about one document | about 1,000 | about 130 | about 130 |
| Key facts missing in the six reports | 0 | 3 (two stores, one city) | 0 |

The first try kept routine steps and dropped places, so the prompts now say what comes first. They do not mention the test's subject or questions. The whole wiki is still 2.4 times as long as these 8 documents (11 times before, with 40). There is no page for Milbrook, although six documents are about it: the app's AI decides which pages exist.

### Work with 8 documents (2027-01-02)

The user's rule: solve everything with about 8 documents before a big batch. Six repair reports, one supplier letter and one notice; 6 big-picture and 5 narrow questions. About 1,000 tokens of text is nearly half of these 8 documents, 2,000 is nearly all of them, so 1,000 is the more realistic setting.

Big-picture questions, points out of 100, systems 2 (`raw_strong`) and 4 (`wiki_strong`):

| Step | Times asked (wiki) | RAG, 1,000 | Wiki, 1,000 | RAG, 2,000 | Wiki, 2,000 |
|---|---|---|---|---|---|
| Short pages and a page per shared name | 1 | 51 | 39 | 94 | 53 |
| Test corrected: no technical header in wiki hits | 2 | 48 | 63 | 88 | 52 |
| Shared pages about causes, results and totals | 2 | 48 | 78 | 88 | 83 |
| **Eight unseen documents, nothing changed** | 2 | **61** | **62** | **86** | **53** |

The RAG numbers of rows 2 and 3 are the same answers; they include those of row 1. Narrow questions, unseen documents: RAG 90 and 100, wiki 95 and 100.

- The gain on the first set was partly fitting: it did not hold on unseen documents. The wiki code was changed while looking at the first set only.
- On unseen documents the wiki is strong where a page covers the question (a city: 100 in all four answers) and weak where none does (one cause behind many complaints, what stores believe, the most expensive model).
- So the next step is pages about what recurs or differs across documents, not only about names.
- The 40-document result of phase 4 had the same header flaw, so its `wiki_strong` score (40 on wide questions) is probably too low.
- Scores move a lot between two runs of the same question (for example 0 and 100), so differences below about 20 points mean little here.
- One generated document (`doc-018`) starts with a stray sentence from the rewording AI, before the document itself. To fix before the next data set.
- Cost of these comparisons: 1.32 USD, without building the wikis.

### Pass rules, fixed now

Score per answer = 100 × planted facts found ÷ (facts expected + statements that contradict the facts). An answer gives at most 8 findings.

The same rules apply to each of the two questions. The verdict uses the wide questions (10 and 30 documents) at 8,000 tokens. The gain is the wiki score minus the raw score per question, with a 97.5% interval from 10,000 paired resamples, drawn within each company.

| Verdict | Rule |
|---|---|
| **True** | Average gain at least 10 points, the interval is above 0, and the gain is positive in all three companies |
| **False** | The whole interval is below 10 points: a gain that matters is ruled out |
| **Too close to call** | Anything else. Then two more companies are added once, and the same rules are applied to all five (the wiki must gain in at least four). After that the result stands |

The strict interval allows for this second look. If the wiki beats only the simple search, the verdict on the claim is not "true", and the report says exactly that.

### Twelve questions with the whole text, and what follows (2027-01-02)

Details: `claude_gen/experiments/wiki_vs_search/README.md`, E12 and E13.

| Learned | How sure | What we do with it |
|---|---|---|
| What the wiki kept, the AI can connect and calculate: 32 of 32 on easy and medium questions, without the one unclear question | Measured, 8 documents | Connecting pages is not the weak point |
| What the wiki dropped cannot be answered: 0 of 12, against 12 of 12 from the originals. These questions were chosen for that | Measured | The loss happens while pages are written. In a hybrid, RAG can go back to the originals |
| Our program counted correct verdicts as zero when the judge replied in another shape | Measured, repaired, 93 of 96 agree | Scores of E04 to E10 are probably too low on both sides. Small differences there mean nothing |
| "Leave out routine steps and courtesies" probably removed remarks that repeat across documents | Likely | The price of short pages. Not changed yet |
| "Report what the source says, and who says it" was in the prompt and was not followed | Measured for one fact | Replace it with a rule for a clear situation (D16) |
| "One problem behind many complaints" had two defensible answers | Measured | A question needs one provable answer. Earlier low scores of that question say little |

| # | New decision | By | Why |
|---|---|---|---|
| D15 | **Results from small to large.** Every step gives a result about the hypothesis. Scarcity comes from a smaller context budget first, and from more documents later | User | Do not wait for the last phase to learn something |
| D16 | Candidate rule for the wiki: *if a source reports a claim that someone disputes or disproves, keep who made it.* Kept only if a manual, a contract and an email thread do not get worse | User's idea, worded by the agent | Depends on the situation, not on the kind of document |
| D17 | The hybrid is tested as a system of its own: half of the same context budget from each side | Agent | It is the golden objective |
| D18 | Measure before changing the wiki | Agent | Otherwise the effect of a change cannot be seen |
| D19 | The app writes `overview.md` itself when its queue is empty. An overview that a person wrote is never changed | Agent | The page existed as an empty template, and questions about the whole had no page |
| D20 | Two names count as one thing only if one contains the other **and** the AI agrees | Agent | A wrong merge does more harm than two pages |
| D21 | After an exam is used to improve something, it counts as practice, and a new one is written | Agent | Scores on practice questions always rise |

## 5. Project facts

| What | Command or fact | Source |
|---|---|---|
| Python | `scripts/py` runs Python 3.12 | `scripts/py` |
| Tests here | `scripts/py -m pytest -q tests/retail_multi_profiles` | `tests/README.md` |
| Tests of this plan | `.venv/bin/python -m pytest -q tests/wiki_vs_search`. Where a phase names `scripts/py -m pytest`, use this environment | `evals/wiki_vs_search/README.md` |
| Existing tests, before and after phase 2 | 90 pass, 3 fail in `tests/retail_multi_profiles`, because the Postgres driver is not installed | Run 2027-01-01 |
| Tests in the fork | `npm run test:mocks`, `npm run typecheck` | its `package.json` |
| Fork packages | Not installed: 877 packages, with 2.3 GB of disk free | Checked 2027-01-01 |
| Start the app | `scripts/brain/llm-wiki.sh start`, with `status` and `stop`. Uses `scripts/restart-dev.sh` of the fork | `scripts/brain/llm-wiki.sh` |
| Add documents | Open the project folder in the app window. Building runs in the window, not through the local connection alone | `docs_manual_gen/SECOND_BRAIN_RUNBOOK.md` |
| App on this computer | Not running, no saved settings, Rust not installed | Checked 2027-01-01 |
| AI settings | Answers `gpt-4o-mini`, judge `gemini-4-carbon`, embeddings `text-embedding-3-small` | `tests/retail_multi_profiles/data/run-config.yaml` |
| Keys | `OPENAI_API_KEY`, `GEMINI_API_KEY`. No `.env` exists here | `.env.example` |

### How to start the wiki app

Worked out from the scripts and the app's code. Way B works on this computer since 2027-01-01; way A was not tried.

**Way A, ready-made app (quick, for the start test and the comparison):**

1. Download `LLM.Wiki_0.6.12_aarch64.dmg` (36 MB) from the releases of `nashsu/llm_wiki`, and copy the app to Applications.
2. Start it with `open -a "LLM Wiki"`. Nothing is compiled, so later starts are ordinary app starts.
3. Once, in the app, by the user: the AI key and model, embeddings on, and under **API + MCP** the local connection on, with a token.
4. Open the company's project folder in the app. New documents are only processed for the project that is open, so each company is opened once.
5. Check: `curl http://127.0.0.1:19828/api/v1/health` answers. Only then does the test begin.

**Way B, the user's fork (for the main test):**

1. Once: install Rust 1.88 or newer, then `npm ci` in the fork.
   Then build the helper, or the compile fails near its end: `npm --prefix mcp-server ci && npm run mcp:build`. The start scripts do not do this.
   On a full disk, switch off debugging information first: `debug = false` under `[profile.dev]` in `src-tauri/.cargo/config.toml` (local file, not in Git). With it, the compiled files passed 10 GB before the app was finished.
2. Once: compile in the foreground with `scripts/restart-dev.sh`, without a time limit, until the window opens.
3. Later: `scripts/brain/llm-wiki.sh start`. Then steps 3 to 5 as above.

**Why starting used to take half an hour:**

| Cause | Evidence | What we do |
|---|---|---|
| Agent programs such as Cursor set their own cache folder, so everything was compiled again | Comment and fix in `scripts/restart-dev.sh`, commit `4254566` of 20 October 2026 | Way A avoids it. For way B the fix is on the branch we use |
| The start script waits only 5 minutes for the first compile. Starting again then stops the compile that is still running | `wait_budget` and `start_app` in `scripts/brain/llm-wiki.sh`, `stop_dev` in `scripts/restart-dev.sh` | Way B compiles once in the foreground, before the script is used |

`llm-wiki.sh` also copies the app's token into two private settings files, one of them for Hermes. The test does not need that, so way A does not use the script.

## 6. Structure

**In this repository, new:** `evals/wiki_vs_search/`, with tests in `tests/wiki_vs_search/`.

| Module | One job |
|---|---|
| `world.py` | Creates a company from a seed: fact table, planted patterns, documents |
| `questions.py` | Creates questions, and computes expected facts from the fact table |
| `check_world.py` | Proves that the documents and questions are sound |
| `search.py` | Simple search over raw documents, and the strong search that works on top of either side |
| `wiki_app.py` | Asks the running app through the existing `LlmWikiHttpClient`, and prepares a project folder per company |
| `answer.py` | Fills the text limit and asks for the answer |
| `score.py` | Matches findings with facts and computes the score |
| `verdict.py` | Applies the pass rules |
| `run.py` | Runs everything, saves each answer, resumes, counts tokens and stops at the spending limit |

Reused from `tests/retail_multi_profiles/lib/`: `raw_chunking.chunk_text_windows`, `raw_embed.embed_texts_batch`, `raw_vector_rank.rank_chunks_vector`, `llm_generate.llm_generate`. From `scripts/retail/retail_brain/`: the Tantivy word search in `lexical_search/` (the user replaced the weak Postgres word search with it on 14 October 2026; `raw_lexical.py` only counts shared words and would be an unfairly weak rival), `rrf.reciprocal_rank_fusion`, `rerank.listwise_rerank`.

- **Simple search:** meaning and word search, merged. For the wiki: one request to the app.
- **Strong search:** an AI splits the question into up to 6 searches, sees the results, may add up to 3 more, and reorders the hits.

**In the wiki fork, only for question 2, new branch `feature/theme-pages`:**

| Module | One job |
|---|---|
| `src/lib/theme-notes.ts` (new) | Turns each document into short notes: subject, event, cause, place, date, amount, source |
| `src/lib/theme-pages.ts` (new) | Groups the notes into themes, writes one page per theme in `wiki/synthesis/`, then the overview |
| `src/lib/wiki-index.ts` (new) | Writes the complete table of contents, with a one-line summary per page |
| `src/lib/ingest.ts` (existing) | Uses the new table of contents instead of the 200-line list |

On a theme page, **code counts and the AI explains**. The page says what happens, how often, where, since when, what contradicts it, and which documents show it.

## 7. Phases

### The way forward (2027-01-02)

This order replaces going straight to phase 5. Phases 5 to 9 stay below as the later proof with a large collection.

- [x] **Step 0.** Repair the judge and check it against answers read by hand
- [x] **Step 1.** E13: RAG, wiki and hybrid with 550 tokens, 18 questions, 3 tries. Right answers: big picture RAG 11, wiki 14, hybrid 13 of 27; lost facts 6, 0, 6 of 9; details 18 of 18 each. Too close to call. The wiki often had the answer, but the search put pages about single repairs first
- [x] **Step 2a.** The wiki search prefers pages that combine many documents (E14), and shows the summaries of several pages before the details of one (E15). Approved by the user as part of the 10 USD allowance
- [x] **Step 2b.** The rule of D16 is built in (E16), together with causes in the first paragraph and proper names only. Who made a wrong claim is still often lost (question q04). The check on a manual is still open; a contract and an email thread were part of the festival exam
- [x] **Step 2c.** Exams with the software frozen: unseen fridge documents, wiki 74 and RAG 35; festival with mixed documents, 68 and 63 (E16)
- [x] **Step 2d.** One page per thing, no dictionary definitions, an overview of everything, which the search knows about (E17, E18)
- [x] **Step 2e.** Third subject with similar documents, frozen again (E19): wiki 62, RAG 46, less than predicted. The wiki invented who paid; a rule reduced that but did not cure it (E20)
- [x] **Step 2g.** Three builds per exam (E21). The averages move by 5 to 9 points. Similar documents: wiki +30 over RAG (+13 to +48, questions and builds). Mixed documents: no lead
- [x] **Step 2h.** Compare new pages with their original before they are written (wiki app `9908260`). No invented payers left in E22
- [x] **Step 2i.** Order by the best matching passage, for both sides. Wiki +7 (0 to +16), RAG +6, details of the cottages 6 to 10 of 12 (E22)
- [x] **Step 2k.** Done (E27). One page per thing: pages for a short and a long name of one company are still both there and contradict each other
- [x] **Step 2l.** Tried in E27 and taken out again: no clear gain. Apply rules: if one document gives a rule, rate or deadline and others give cases, the page says the result and shows the calculation
- [x] **Step 2m.** Done (E27: details 31 to 36 of 36). No overview for questions scored as details
- [x] **Step 2n.** Done. RAG ranks whole chunks in every comparison (E26)
- [ ] **Step 2j.** A new exam with unseen documents for the improved software, frozen, three builds
- [ ] **Step 2f.** The question decides how the hybrid shares its space. Design and reasons: "How the hybrid chooses" below
  - [x] 2f-1. Test the score alone: is it stable, and does it point to the side that answered better? (E23, a few cents)
  - [x] 2f-2. Built in two designs (`share.py`), compared in E24 and E25. Differences are within the noise; to be repeated with the corrected RAG
  - [ ] 2f-3. Write questions with several parts, and see whether the simple version fails on them
  - [ ] 2f-4. Only if it does: split the question, score each part, answer dependent parts in order
- [ ] **Step 3b.** Search the wiki in chunks, like the documents, and use one index for both as the standard hybrid (E30). First repeat it on the three small sets, then decide whether the score of the question is still needed
- [x] **Step 3b-1.** Is the app's search or our reading at fault? The reading (E31). Both routers repeated with the wiki in chunks: 93 and 90, not distinguishable from the wiki alone
- [x] **Step 3b-2.** One clean run: 9 systems, 10 questions, 5 tries each (E32). Chunks 87 to 92%, RAG alone 80%, whole pages 42 to 56%. Routers add nothing on these questions
- [x] **Step 3b-3.** Time and money per question for all nine systems (E33). Wiki and RAG cost the same per question, about 0.33 cents and 12 to 15 seconds. Routers cost more and find no more
- [ ] **Step 3c.** Two more builds of the manuals and more questions, written by someone who does not know the wiki
- [x] **Step 3.** Done (E29, E30). The 7 long files of `brain/retail-md/raw` (4 manuals, 3 news articles, about 64,000 words) in a new vault under `runs/`. Chosen by the user on 2 January 2027: the short sets are too short, and their mixed documents do not resemble one specialized company. No new documents, no PDFs. First the repair guide alone, to measure the time
- [ ] **Step 4.** Hundreds of documents, then the final proof on unseen ones (phases 5 to 9), only if the small steps support it

After each step: result into the notebook, then decide with the user.

### How the hybrid chooses (agreed with the user on 2 January 2027)

**The idea, from the user:** an AI gives every question a number from 1 (pure detail) to 10 (pure big picture). Low numbers go to RAG, high numbers to the wiki, and the middle uses both. A question with several parts is split, each part gets its own number, and the whole question gets one too, so that the connection between the parts is not lost.

| Decision | Reason | Who |
|---|---|---|
| **The question decides, not a fixed half** | With half the space each, one store no longer fitted into the summaries, and "which store cost the most?" was answered wrongly in 2 of 3 tries (E22, e4). Details need the reports that RAG finds: the hybrid had 35 of 35, the wiki 32 of 35 | user and agent |
| **A scale, not two classes** | Many questions are a bit of both. Two classes would force a wrong choice in the middle | user |
| **The number sets the share of the space; no fixed ranges** | It was hard to say where the middle begins and ends. With a sliding share, 5 and 6 are treated almost alike, so an error of one point does little harm | agent, for the user's doubt about the limits |
| **Each side always keeps a little** | If the number is wrong, the better side is still there. How little is to be tested | agent |
| **Start with the whole question only** | The user found the full design more complicated than wanted. Almost no test question so far has several parts, so splitting could not be measured yet | user and agent |
| **Score the whole question, even when it is split later** | Parts asked together explain each other. Scored alone, they lose that | user |
| **Dependent parts are answered in order, and the last step sees the full question** | "Which store cost us the most, and what broke in its last repair?" The second part cannot be searched before the store is known. A number for the whole question alone does not solve this | agent |
| **Test the number before building on it** | An AI may say 4 once and 7 the next time. That costs cents to find out and would spoil everything built on it | agent |

**Changed by the user after the first results (same day):** dividing the space is a half measure, because neither method can then have its full effect. Two designs are compared:

1. **Two tails:** 1 to 3 only RAG, 8 to 10 only the wiki. Between them both run in full and the last step reads both. It costs more, but only for the questions in the middle.
2. **Dial:** the number sets the share, 1 only RAG, 2 about 10% wiki, 9 about 10% RAG, 10 only the wiki.

The user expects the first to be better and wants a question mark behind any result from such a small sample. The decision above that "each side always keeps a little" therefore no longer holds at 1 and 10.

**Not decided:** what happens with a question that needs neither side, and whether the number may look at the first search results.

### Phase 1. The smallest complete test

**Result:** one command takes a tiny company through search, answer, score and verdict, with a pretend AI and no cost.
**Check type:** test-first

| Test, written first | Must fail because | Done when this passes |
|---|---|---|
| `test_end_to_end.py`: "12 documents and 4 questions give a report" | nothing exists | `scripts/py -m pytest -q tests/wiki_vs_search` |
| `test_verdict.py`: invented scores give true, false and too close, including the limits | no verdict code | same |
| `test_score.py`: all facts, none, a contradiction, more than 8 findings, empty answer | no scoring code | same |
| `test_fairness.py`: both sides get the same AI, question splitting, text limit and answer limit | no shared code | same |

- [x] Setup: install pytest in a virtual environment outside Git, and add that folder and `evals/wiki_vs_search/runs/` to `.gitignore`
- [x] Test: the four files above
- [x] Code: thin versions of all modules in section 6
- [x] Comments and docs: a short README in `evals/wiki_vs_search/`

### Phase 2. Documents with provable answers

**Result:** a seed gives a believable company of 120 documents and 40 questions, 10 each for answers spread over 1, 3, 10 and 30 documents.
**Check type:** test-first

Documents: service reports, store notes, supplier emails, meeting notes, complaints and news, 150 to 500 words each. About a third are noise. Planted patterns include: a hidden common cause, a slow trend, a supplier problem seen in several cities, a rule that practice contradicts, a fix that did not last, and a popular explanation that is wrong.

Examples of wide questions: "What are the main reasons customers come back with the same problem?" and "What should worry the CEO most this quarter, and why?"

| Test, written first | Must fail because | Done when this passes |
|---|---|---|
| Same seed gives the same facts; another seed gives other facts | generator is a stub | `scripts/py -m pytest -q tests/wiki_vs_search/test_world.py` |
| Every expected answer follows from the fact table | no such check | same |
| No single document states a wide pattern outright | no such check | same |
| With half its documents removed, a wide question loses at least one expected fact | no such check | same |
| After an AI rewords a document, all its facts are still there, or it is rejected | no such check | same, with a pretend AI |
| Final companies contain at least two kinds of pattern that practice never shows | no such rule | same |

- [x] Test: the six above
- [x] Code: `world.py`, `questions.py`, `check_world.py`
- [x] Comments and docs: the kinds of pattern, without the final seeds

### Phase 3. Get the unchanged wiki running

**Result:** the real app turns a folder of made-up documents into a wiki and answers a search, with no change to its code.
**Check type:** test-first. **Needs the user:** a choice of app version (below), an OK to install it, and the AI key typed into the app by the user.

| Test, written first | Must fail because | Done when this passes |
|---|---|---|
| `test_wiki_app.py`: hits from a pretend app become text within the limit, in the app's order | module is new | `scripts/py -m pytest -q tests/wiki_vs_search` |
| `test_wiki_app.py`: app not running gives a clear message and stops the run | module is new | same |
| `test_wiki_app.py`: every document has a source page, or the build counts as failed | module is new | same |
| Live check: a link between two pages brings the second page into the results | app not installed | `scripts/py -m evals.wiki_vs_search.run --check-app` (new) |

**Which version of the app (open question for the user):**

| Option | Needs | Note |
|---|---|---|
| Original LLM Wiki 0.6.12, ready-made: for a quick start test and as a comparison | A 36 MB download | The version the fork is based on. Truly "as it is". Without the user's changes, which add detail per document and no connections. No commit of the user changes the app's search |
| The user's fork (recommended for the main test) | Rust, 891 Rust packages and the fork's own packages. About 10 GB free is an estimate, not a measurement | Includes the user's changes, above all the detail levels |

- [x] First of all: start the app as described in section 5, stop it, and start it a second time. Record both times. If the second start takes more than 2 minutes, solve that before going on. 2027-01-01, the fork: first start with a full compile 243 s, second start 86 s (the app itself was compiled once more), third start 12 s. Compiled files 5.9 GB
- [x] If the fork is chosen: run `npm run test:mocks` first and record the result. 2027-01-01: 2,056 pass, 1 fails (`i18n-parity.test.ts`: seven labels of the detail-level settings have no translation entry; harmless)
- [x] Test: the four above. Three pass with a stand-in, the live check with the real app
- [x] Code: `wiki_app.py`
- [x] Record the app's version and all settings, without keys. Version 0.6.12, fork commit `ccf915e`; model `gpt-5.6-luna`, context 128K, reasoning auto, for building off; embeddings `text-embedding-3-small`; detail level high, profile default, source page mode summary, one document at a time; template General, language English
- [x] The live check builds 3 small documents. It makes paid calls and belongs to the limit of phase 4. Passed 2027-01-01: 3 of 3 documents have a page, all four searches brought in a page through a link

**Seen in the live check, before any result:**

- 3 documents took 3 min 21 s, so about 67 s each. At that speed 40 documents take about 45 minutes and 120 about 2 hours 15 minutes.
- The wiki joins documents by itself: one page for the model, the supplier and the fault, each naming several jobs.
- All three units had water on the control board. The report that says "water marks on the circuit board" was not linked to the fault page; the other two were. This is the kind of miss to watch in phase 5. Nothing is changed for it now.
- The app's search also returns `wiki/index.md` and `wiki/log.md`. That stays, because the wiki is tested as it is.

### Phase 4. Small paid trial

**Result:** we know the cost, and whether the scoring can be trusted. The wiki is unchanged.
**Check type:** judged. **Needs the user's OK: paid AI calls, limit 5 US dollars.**

One practice company with 40 documents and 12 questions, all systems. Because of its size, the widths are 1, 3 and 10.

- [x] Preparation, free: `real_ai.py` connects the paid AI with a limit in dollars. Tested with made-up replies only
- [x] Before the first call: print the expected cost at the provider's current prices. `--estimate`, 2027-01-01: about 2.50 USD for the trial, about 25 USD for the first test at one text limit. It rests on assumed token counts for building the wiki; check them against the real bill of the trial
- [ ] Decide whether an AI rewords the documents first (D8). `reword` exists, but no command uses it yet
- [ ] The app builds the wiki with the user's key, outside our limit. Set a limit at the provider too
- [ ] Run the trial
- [x] Judge check, passed on 2027-01-02 after the repair: 93 of 96 answers, main fact only, read by the agent who knew the system. The blind check with all facts is still to be repeated before phase 5. Original item: 40 answers are matched by hand, without seeing which system wrote them. The AI judge must agree on at least 90% of the facts; otherwise improve the scoring and repeat
- [ ] Sanity check: pasting everything scores at least 70. Otherwise the questions or documents are at fault
- [ ] Sanity check: no system scores above 95 on the 10-document questions, or they are too easy
- [ ] Report the result and the expected cost of the first test to the user

### Phase 5. First test: the wiki as it is

**Result:** the answer to question 1.
**Check type:** judged, by the pass rules in section 4. **Needs the user's OK: cost taken from phase 4.**

- [ ] `run.py` refuses to start if code or settings differ from `evals/wiki_vs_search/FROZEN.md` (test-first)
- [ ] Freeze: record commits, app settings, AI models, prompts, text limits and pass rules in that file
- [ ] Create three new companies with new seeds: 360 documents and 120 questions, 60 of them wide. `check_world.py` passes before any system runs
- [ ] Build the wikis in the app, then run all systems at 8,000 and 24,000 tokens
- [ ] Repeat the hand check on 40 new answers, with the same 90% mark
- [ ] Apply the rules. If too close, add two companies once
- [ ] For each miss, note the cause: not on a page, page not found, no link to it, or not used in the answer
- [ ] Report to the user. If the verdict is "true", go straight to phase 9

### Phase 6. Theme pages, only if the first test is not "true"

**Result:** building a wiki also writes theme pages, an overview and a complete table of contents, and no document disappears silently.
**Check type:** test-first

| Test, written first | Must fail because | Done when this passes |
|---|---|---|
| `wiki-index.test.ts`: 250 pages give 250 entries with summaries | today's limit is 200 | `npm run test:mocks` |
| `theme-notes.test.ts`: every document has notes; an empty or cut-off AI answer is retried, then reported as an error | module is new | same |
| `theme-pages.test.ts`: five documents on one subject give one page that lists all five, with the count made by code | module is new | same |
| `theme-pages.test.ts`: a note without a theme is listed, not dropped | module is new | same |
| `theme-pages.test.ts`: a second run on unchanged documents makes no AI calls | module is new | same |
| A check that the prompts contain no word from the test's pattern list | prompts are new | same |

- [ ] First read the misses of the first test. If they have another cause than missing connections, stop and tell the user
- [ ] Test: the files above
- [ ] Code: the modules of section 6
- [ ] Comments and docs: a short section in the fork's README

### Phase 7. One round of improvement, then freeze

**Result:** the best theme pages we can build in three attempts, locked.
**Check type:** judged. **Needs the user's OK: cost taken from phase 5.**

- [ ] Use only practice companies, and those of the first test. All of them count as practice from now on
- [ ] At most three builds. Each change is general and gets a normal test first. The strong RAG gets the same three attempts
- [ ] Freeze again, as in phase 5

### Phase 8. Second test: the wiki with theme pages

**Result:** the answer to question 2.
**Check type:** judged, by the same rules. **Needs the user's OK: cost taken from phase 5.**

- [ ] Same steps as phase 5, with three more new companies
- [ ] The unchanged wiki runs on the same questions, to show what the extra layer adds

### Phase 9. Report

**Result:** the user can understand the answer in one minute, and anyone can repeat the test.
**Check type:** check-after

- [ ] `evals/wiki_vs_search/RESULT.md`: one verdict for the standard wiki and, if tested, one for the wiki with our layer, a chart of score by number of documents, cost to build and to ask, three example answers, and the limits of the test
- [ ] Every number in the report is computed from the saved answers
- [ ] A search for keys, private names and personal paths finds nothing
- [ ] Large run files are deleted; the documents, questions and scores stay

## 8. Verification

| Promise | Must also hold |
|---|---|
| The standard wiki is judged unchanged | Its code equals the recorded commit, and its own search and links are used |
| Theme pages, if built, connect documents | They list real sources, and their counts match the notes |
| No document disappears | A failed document stops the build with a clear message |
| The comparison is fair | Same AI, question splitting, text limit and answer limit, proven by a test |
| Answers are provable | Each expected fact points to its documents |
| The rules did not move | `FROZEN.md` is older than the documents of each test |
| The verdict is honest | "False" and "too close" are reported as openly as "true" |
| Spending stays within the limit | `run.py` stops before the limit |
| Existing work still works | The fork's tests give the same result as before, plus the new ones; tests here too |

## 9. Later

| Item | Reason | Urgency | What to do |
|---|---|---|---|
| Long PDFs: write pages part by part, and merge the three overlapping settings (detail level, full copy, service manual) into one | The user is unhappy with this part. It affects details, not this claim | High, next plan | Own plan after the verdict |
| Smart router | Set aside by the user | After the verdict | The result shows which questions belong to the wiki |
| Test with real documents | Made-up documents are cleaner than real ones | Medium | A smaller second test on public documents |
| Update only the themes that a new document touches | A full rebuild is fine for 120 documents | Low | When the collection grows |
| Showcase on the website | Needs the result | After the verdict | Crossover chart in the slideshow |

## 10. Readiness

**First check, 2027-01-01 (complete and true).** Reused functions, commands and file names were compared with both repositories. Found and corrected: pytest is not installed; run files would not have been ignored by Git; the fork has no installed packages and disk space is short.

**Second check, 2027-01-01 (could someone else build it).** Corrected: the trial is too small for 30-document questions, so it uses 1, 3 and 10; the final documents are created only after the freeze; the strong search gets as many improvement attempts as the wiki; a rule for the second look was added.

**Correction, 2027-01-01, after talking with the user.** The first version replaced the app's search with a simple one, which would have switched off the links between pages. It also added theme pages before testing the wiki. Both are corrected, and the phases are now in that order.

**Known limits.** Three companies are few, so the result holds for this kind of document. The documents are made up. The same agent writes the generator and the wiki code, which D9, D10 and the unseen patterns reduce but do not remove. The two sides use different search code, so the test compares whole systems, not only the stored text.

**Phases 1 and 2 are built** (2027-01-01). **Next: phase 3, first checkbox**, after the user has restarted the computer and freed disk space.

**Phase 3 is done** (2027-01-01), and the free preparation of phase 4. **Next: phase 4, the paid trial.**

**Changed on 2027-01-02.** Phase 4 ran; its gate was not passed. The next steps are in "The way forward" in section 7.

**Ready to build: step 1 yes, the later steps no.** Each of them needs a short plan and the user's OK first.
