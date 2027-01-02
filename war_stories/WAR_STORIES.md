<h1 id="war-stories-title" style="color:#0d47a1;font-size:1.5em;font-weight:700;border-bottom:2px solid #90caf9;padding-bottom:0.25em;margin-top:0">War stories — portable collection</h1>

Lessons that travel across projects (RAG, eval, agent UX). Project-specific Samsung wiring also references **`docs_manual_gen/ref_plan/completed/REFACTOR_SAMSUNG_RETAIL_SERVICE_BRAIN.md`**.

<h2 id="war-stories-outline" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">Document outline</h2>

1. [Story index](#story-index)
2. [Story 1 — Ticket vs wiki planes + D6 A/B gates](#war-story-1)
3. [Story 2 — Embed once, share vectors for A/B](#war-story-2)
4. [Story 3 — Operator load: empty CSV timestamps and eval `.env` parity](#war-story-3)
5. [Story 4 — Hybrid RRF beside RAG: BM25-class lexical + dense + fuse, not overlap hacks](#war-story-4)
6. [Story 5 — Pin python3.12; do not call python3](#war-story-5)
7. [Story 6 — One keyword switch, external engines stay optional](#war-story-6)
8. [Story 7 — Split a corpus into profiles: derive paths from one switch](#war-story-7)
9. [Story 8 — Long ticket text found no manual page: score only matchable words](#war-story-8)
10. [Story 9 — "Garbage" PDF text was a shifted font, not noise](#war-story-9)
11. [Story 10 — An inherited env default silently disabled the fault-code boost](#war-story-10)
12. [Story 11 — Three lexical arms: overlap, Postgres FTS, Tantivy](#war-story-11)
13. [Story 12 — Bundled answers keep separate legs](#war-story-12)
14. [Story 13 — Rerank the deep list, then keep five per ask](#war-story-13)
15. [Story 14 — Rust “fearless concurrency” still needs PDFium fences](#war-story-14)
16. [Story 15 — Map large PDFs before cross-document synthesis](#war-story-15)
17. [Story 16 — Let the judge describe quality; let code compute the score](#war-story-16)
18. [Story 17 — Reading more is not the same as searching better](#war-story-17)
19. [Story 18 — Check the exam before grading the students](#war-story-18)
20. [Story 19 — An alarm for stopping does not hear slowing down](#war-story-19)
21. [Story 20 — Count what went in before judging what came out](#war-story-20)
22. [Story 21 — A spending limit must outlive the program](#war-story-21)
23. [Story 22 — A missing certificate is no reason to stop checking](#war-story-22)
24. [Story 23 — Not every build needs its debugging information](#war-story-23)
25. [Story 24 — A fresh copy shows what the build takes for granted](#war-story-24)
26. [Story 25 — Count the work, not the files](#war-story-25)
27. [Story 26 — A summary can be longer than what it summarizes](#war-story-26)
28. [Story 27 — A question about the usual case needs a usual case](#war-story-27)
29. [Story 28 — A guard against losing text can also guard the clutter](#war-story-28)
30. [Story 29 — A preview should show the content, not the label](#war-story-29)
31. [Story 30 — What matters across documents is invisible in each one](#war-story-30)
32. [Story 31 — A search box should accept the way people write](#war-story-31)
33. [Story 32 — An answer you cannot read is not a zero](#war-story-32)
34. [Story 33 — A smaller piece can forget what it belongs to](#war-story-33)
35. [Story 34 — A search finds the best few, but a total needs them all](#war-story-34)
36. [Story 35 — To compare things, you have to see them side by side](#war-story-35)
37. [Story 36 — A part that looks complete is easily taken for the whole](#war-story-36)
38. [Story 37 — A mistake in a summary is copied, not corrected](#war-story-37)
39. [Story 38 — Before you call it chance, compare the good run with the bad one](#war-story-38)
40. [Story 39 — A good answer on page two is worthless if only page one is judged](#war-story-39)
41. [Story 40 — A long summary needs a search of its own](#war-story-40)
39. [About the project](#about-project)

---

<h2 id="story-index" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">Story index</h2>

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>#</th><th>Title</th><th>Gist</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd">1</td><td><a href="#war-story-1">Split ticket PG from manual wiki; promote hybrid search only on recall + precision</a></td><td>Two indexes; D6 needs literal recall up and wrong-fix reuse flat.</td></tr>
<tr><td style="background:#e3f2fd">2</td><td><a href="#war-story-2">Embed the cabinet once; both A and B read the same stored vectors</a></td><td>Live models jitter; freeze docs and queries. Hash mock is for CI only.</td></tr>
<tr><td style="background:#e3f2fd">3</td><td><a href="#war-story-3">Operator PG load: CSV null timestamps and eval `.env` parity</a></td><td>Empty CSV cells ≠ SQL NULL; embed script and eval must load the same `.env`.</td></tr>
<tr><td style="background:#e3f2fd">4</td><td><a href="#war-story-4">Hybrid RRF beside RAG: inverted lexical + dense + fuse</a></td><td>Normalize index text once; vectors for paraphrase; reject O(n) overlap on condensed strings.</td></tr>
<tr><td style="background:#e3f2fd">5</td><td><a href="#war-story-5">Pin python3.12; do not call python3</a></td><td>System python3 stays 3.9. A word-boundary match also hits python3.12.</td></tr>
<tr><td style="background:#e3f2fd">6</td><td><a href="#war-story-6">One keyword switch, external engines stay optional</a></td><td>Default verify runs the embedded index. ParadeDB and OpenSearch are faked unless their URL is set.</td></tr>
<tr><td style="background:#e3f2fd">7</td><td><a href="#war-story-7">Split a corpus into profiles: derive paths from one switch</a></td><td>Local config kept old paths; anchored gitignore patterns changed meaning after the move.</td></tr>
<tr><td style="background:#e3f2fd">8</td><td><a href="#war-story-8">Long ticket text found no manual page: score only words the pages can match</a></td><td>Unseen words got max IDF and zeroed every page; gold from author anchors, not the scorer.</td></tr>
<tr><td style="background:#e3f2fd">9</td><td><a href="#war-story-9">"Garbage" PDF text was a shifted font, not noise</a></td><td>GE glyphs sit 29 code points low; decode before collapsing whitespace.</td></tr>
<tr><td style="background:#e3f2fd">10</td><td><a href="#war-story-10">An inherited env default silently disabled the fault-code boost</a></td><td>Phone-era SAM-E prefix default; new entry points read the domain config.</td></tr>
<tr><td style="background:#e3f2fd">11</td><td><a href="#war-story-11">Three lexical arms: overlap, Postgres FTS, Tantivy</a></td><td>Cheap overlap stayed fast but failed relevance: common words supplied 66% of a gold chunk’s score.</td></tr>
<tr><td style="background:#e3f2fd">12</td><td><a href="#war-story-12">Bundled answers keep separate legs</a></td><td>Manuals and past tickets stay different indexes; concat a fixed top-k, do not pretend chunks share one score.</td></tr>
<tr><td style="background:#e3f2fd">13</td><td><a href="#war-story-13">Rerank the deep list, then keep five per ask</a></td><td>A reranker that only sees the already-cut top 5 cannot recover a hit at fused rank 12.</td></tr>
<tr><td style="background:#e3f2fd">14</td><td><a href="#war-story-14">Rust “fearless concurrency” still needs PDFium fences</a></td><td>LLM Wiki Tauri backend: `spawn_blocking`, global PDFium mutex, `catch_unwind`, per-project queue locks—Java analogues named.</td></tr>
<tr><td style="background:#e3f2fd">15</td><td><a href="#war-story-15">Map large PDFs before cross-document synthesis</a></td><td>Four complete manuals overflowed one context; extract bounded evidence per PDF, then synthesize with hashes and resumable artifacts.</td></tr>
<tr><td style="background:#e3f2fd">16</td><td><a href="#war-story-16">Let the judge describe quality; let code compute the score</a></td><td>Replace harsh binary rubrics with blinded dimensions, deterministic weights and caps, and independent-provider review flags.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">17</td><td><a href="#war-story-17">Reading more is not the same as searching better</a></td><td>Two searches were compared while one got three to four times more text. Cap the text, hide the source, and only then compare.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">18</td><td><a href="#war-story-18">Check the exam before grading the students</a></td><td>4 of 40 generated test sets could be answered from half the evidence. Code now proves each question before any system sees it.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">19</td><td><a href="#war-story-19">An alarm for stopping does not hear slowing down</a></td><td>A build ran at a fraction of its speed for an hour while the progress watch stayed silent. Compare the pace with a small trial.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">20</td><td><a href="#war-story-20">Count what went in before judging what came out</a></td><td>109 page pictures sat beside 7 documents, and each became its own "document". Most of the wiki described pictures.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">21</td><td><a href="#war-story-21">A spending limit must outlive the program</a></td><td>A limit kept in memory starts again at zero after every restart. Keep the amount in a file, and check before the call.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">22</td><td><a href="#war-story-22">A missing certificate is no reason to stop checking</a></td><td>Every request failed, although the network was fine. The Python installation simply had no list of trusted certificates.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">23</td><td><a href="#war-story-23">Not every build needs its debugging information</a></td><td>A Rust debug build passed 10 GB before it was finished. One local setting reduced the whole folder to 5.9 GB.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">24</td><td><a href="#war-story-24">A fresh copy shows what the build takes for granted</a></td><td>A Tauri build failed near its end because a helper program, which Git ignores, had never been built.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">25</td><td><a href="#war-story-25">Count the work, not the files</a></td><td>Equal documents took 29 or 258 seconds. The time followed the number of wiki pages each one changed: one AI call per page, one after another.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">26</td><td><a href="#war-story-26">A summary can be longer than what it summarizes</a></td><td>A prompt asked for pages "significantly longer than medium" and ignored the length of the source. The wiki became 11 times as long as its documents.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">27</td><td><a href="#war-story-27">A question about the usual case needs a usual case</a></td><td>Two letters gave two different reasons, yet the answer key named one as "usual". Honest answers were marked wrong.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">28</td><td><a href="#war-story-28">A guard against losing text can also guard the clutter</a></td><td>The code that updates wiki pages rejected good short versions along with bad ones.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">29</td><td><a href="#war-story-29">A preview should show the content, not the label</a></td><td>A search step chose pages by their first 300 characters, and on wiki pages those were metadata.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">30</td><td><a href="#war-story-30">What matters across documents is invisible in each one</a></td><td>A city appeared in six of eight documents and got no page, because each document was judged alone.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">31</td><td><a href="#war-story-31">A search box should accept the way people write</a></td><td>An apostrophe in an ordinary question crashed the keyword search.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">32</td><td><a href="#war-story-32">An answer you cannot read is not a zero</a></td><td>A judge model sometimes replied in another format. The program ignored the reply and counted a correct answer as wrong.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">33</td><td><a href="#war-story-33">A smaller piece can forget what it belongs to</a></td><td>Splitting short reports into smaller pieces made RAG worse, because the cost stayed and the product name was gone.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">34</td><td><a href="#war-story-34">A search finds the best few, but a total needs them all</a></td><td>When every document counts, picking some of them gives a confident wrong total. Adding them up beforehand helped a lot, but only for that kind of question.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">35</td><td><a href="#war-story-35">To compare things, you have to see them side by side</a></td><td>One or two complete pages filled the whole space that the model could read. Showing the first paragraph of several pages made comparisons possible.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">36</td><td><a href="#war-story-36">A part that looks complete is easily taken for the whole</a></td><td>A perfect overview page changed nothing, until the search was told what it covers. Before that, a true answer about one model was passed off as true for the company.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">37</td><td><a href="#war-story-37">A mistake in a summary is copied, not corrected</a></td><td>An AI filled in who had paid a bill. The guess then appeared on seven pages and looked like a fact with many sources.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">38</td><td><a href="#war-story-38">Before you call it chance, compare the good run with the bad one</a></td><td>Three wikis from the same reports scored 100, 8 and 100 on one question. Much of the "chance" was one wrong guess that could be fixed.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">39</td><td><a href="#war-story-39">A good answer on page two is worthless if only page one is judged</a></td><td>The ranking step saw only the first 300 characters of each page, so the page with the right total was passed over.</td></tr>
<tr><td style="background:#e3f2fd;color:#212121">40</td><td><a href="#war-story-40">A long summary needs a search of its own</a></td><td>An AI-written wiki held nearly all the answers about three long manuals, but its pages had grown so long that the assistant ran out of room before reaching them.</td></tr>
</tbody>
</table>

---

<h2 id="war-story-1" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">1. Split ticket PG from manual wiki; promote hybrid search only on recall + precision</h2>

**creation:** 261010-131600  
**last_updated:** 261010-131600  
**keywords:** rag, pgvector, tsvector, eval, ab-test, llm-wiki, second-brain, design, retrieval  
**difficulty:** 5  
**significance:** 8  

<h3 id="war-story-1-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">1.1 Context</h3>

A retail “Second Brain” needed **~100k service tickets** plus **six PDF manuals** for three phone models. The temptation was one search index over everything, or exporting ticket themes into the same wiki compiler used for PDFs.

<h3 id="war-story-1-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">1.2 Root Cause</h3>

**Tickets** and **manuals** differ in shape and risk: tickets are OLTP rows with statuses and PII boundaries; manuals are curated documents. Mixing them in one vector index blurs **“reuse a past resolution”** vs **“read the official guide”** and makes eval ambiguous.

<h3 id="war-story-1-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">1.3 Key Insight</h3>

Use **two retrieval planes**: PostgreSQL (+ pgvector, optional tsvector + RRF) for tickets; Nashsu LLM Wiki hybrid search for compiled **`brain/retail/wiki/`** PDFs only. The agent routes: **semantic ticket search → else wiki**—not a third “theme playbook” layer in V1.

Promotion of **V1.1 hybrid ticket search** (decision **D6**) must pass **both**:

- **Recall (right ticket in top results)** — especially **literal-token** queries (SKU, model code, copied error text) where the lexical leg earns its keep.
- **Precision (don’t confidently wrong-fix)** — **false reuse** (applying another case’s resolution) must not **increase** on **paraphrase** eval rows; falling back to manuals is acceptable when similarity is weak.

A **50-row smoke corpus** validates plumbing; it is **not** enough to flip D6 defaults—need larger held-out gold and frozen DB before production promotion.

<h3 id="war-story-1-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">1.4 Resolution</h3>

- Locked **D1–D7** in `docs_manual_gen/todos/TODO_SAMSUNG_RETAIL_STRUCTURED_DATA_AND_WIKI.md` and **`REFACTOR_SAMSUNG_RETAIL_SERVICE_BRAIN.md`**.
- **Eval anti-leakage:** `generate_eval_from_manifest.py` builds **paraphrase** queries linked to `source_ticket_id`; pytest rejects verbatim copy of stored ticket text.
- **Prep scripts** under `cursor_gen/retail_v11_prep/` (Docker PG, load, embed, `--postgres` A/B)—external deps **stop + prompt** via `lib/require_external.sh`.
- **Phased corpus:** **50** tickets for implementation shakeout; **90** total (`COUNT=90`, same seed preserves first 50) immediately before A/B—not for D6 promotion at that size.
- **User-facing prose rule:** `.cursor/rules/abbr-first-use-expand.mdc` — plain language + glosses for abbreviations and jargon.

```text
# Phased generation (repo root)
COUNT=50  bash cursor_gen/retail_v11_prep/02_generate_corpus.sh   # implement / wire
COUNT=90  bash cursor_gen/retail_v11_prep/02_generate_corpus.sh   # pre-A/B (superset)
bash cursor_gen/retail_v11_prep/03_pg_up_and_load.sh
bash cursor_gen/retail_v11_prep/04_run_ab_postgres.sh
```

<h3 id="war-story-1-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">1.5 Takeaway</h3>

When OLTP history and document KB coexist, **split indexes and split eval suites**; promote retrieval upgrades only when **recall gains on literal queries** do not buy **more wrong confident answers** on paraphrases. Generate eval gold with **deterministic scripts**, not chat tuned to the ranker you hope to pass.

---

<h2 id="war-story-2" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">2. Embed the cabinet once; both A and B read the same stored vectors</h2>

**creation:** 261010-143500  
**last_updated:** 261010-143500  
**keywords:** design, system design, embeddings, pgvector, ab-test, eval, determinism, hash-mock  
**difficulty:** 4  
**significance:** 8  

<h3 id="war-story-2-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">2.1 Context</h3>

A ticket-search A/B compared **vector-only** search (arm A) with **vector plus keyword blend** (arm B). Live embedding APIs (for example Gemini embedding models) are built to capture **meaning**, not to promise bit-identical floats on every HTTP call. A checksum-style **hash mock** (`hash_embed`) already existed so continuous integration could run without API keys. The open question was whether a **real** model could still support a fair, repeatable A/B—or whether only the mock was “deterministic enough.”

<h3 id="war-story-2-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">2.2 Root Cause</h3>

Nondeterminism is not “embeddings cannot be used in tests.” It is **calling the model again** between arms, or letting each arm embed the **question** on its own. Two nearly identical vectors still change neighbor order on close calls. A hash mock removes that jitter by ignoring meaning entirely, so a green A/B on the mock does **not** answer whether paraphrases retrieve the right past ticket.

A second, separate failure mode: writing the exam answer key from “whoever is nearest after embedding.” That makes the test agree with the current vectors by construction. Fair vectors do not fix a rewritten answer key.

<h3 id="war-story-2-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">2.3 Key Insight</h3>

**Embed once, store, share.** Turn each stored ticket into numbers **one time**, write them into Postgres, and pin the model id and dimension. Run arm A and arm B against **those same rows**. Also embed each **exam question once** and feed **that same question vector** into both arms. Keyword search (the extra leg in arm B) does not need embeddings; only the vector leg must be frozen.

The hash function is a **mock embedding**: same interface (a list of floats, cosine distance), **no semantic model**. Use it for plumbing tests. Use the frozen real cabinet for any decision about whether hybrid search should become the default.

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Approach</th><th>Same numbers every rerun?</th><th>Tests real “similar meaning”?</th><th>Use for</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd">Re-call API on every search</td><td style="background:#ffebee">No — small float drift</td><td style="background:#fff3e0">Yes, but A and B may not see the same question vector</td><td style="background:#ffebee">Not for A/B</td></tr>
<tr><td style="background:#e3f2fd">Hash mock (<code>hash_embed</code>)</td><td style="background:#e8f5e9">Yes</td><td style="background:#ffebee">No — barcode of the text</td><td style="background:#fff3e0">CI / offline wiring</td></tr>
<tr><td style="background:#e3f2fd"><strong>Real embed once, shared</strong></td><td style="background:#e8f5e9">Yes, if docs <em>and</em> queries stay stored</td><td style="background:#e8f5e9">Yes</td><td style="background:#e8f5e9"><span style="background:#2e7d32;color:white;padding:1px 4px">recommended</span> operator A/B</td></tr>
</tbody>
</table>

**Caveats (the shared cabinet is effective only if these hold):**

- **Questions too.** Document vectors alone are not enough if each arm re-embeds the user question live.
- **One model generation.** Pin model id, dimension, and normalization. Do not fill `NULL` rows later with a newer model.
- **Text prep frozen.** Changing lowercase/strip rules after storage makes new questions disagree with old tickets.
- **Answer key stays independent.** Gold ticket ids come from the scenario, not from “top neighbor after embed.”
- **Incomplete batches.** A failed API run must not leave half the table on model A and half on model B.
- **Vendor and privacy.** Text leaves the machine; synthetic data still needs a pinned vendor contract. Cost scales with corpus size, not with how many times you rerun A vs B.

<h3 id="war-story-2-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">2.4 Resolution</h3>

```mermaid
graph TD
  G[Write exam from ticket stories] --> L[Load tickets into Postgres]
  L --> E[Call embedding model once per ticket]
  E --> S[(Store vectors plus keyword index)]
  Q[Embed each exam question once] --> S
  S --> A[Arm A: vector search only]
  S --> B[Arm B: vector plus keywords]
  A --> C{Compare both to same answer key}
  B --> C

  style G fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style L fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style E fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style S fill:#ede7f6,stroke:#5e35b1,stroke-width:1px,font-size:9px
  style Q fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style A fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style B fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style C fill:#ffebee,stroke:#c62828,stroke-width:1px,font-size:9px
```

**Continuous integration mock** — **`second_brain`** · `scripts/retail/retail_brain/embeddings.py` (hash stand-in, not a meaning model):

```python
def hash_embed(text: str, dims: int = 32) -> List[float]:
    """Same text always yields the same floats. Not a semantic embedding."""
    digest = hashlib.sha256(text.strip().lower().encode("utf-8")).digest()
    vals: List[float] = []
    for i in range(dims):
        b = digest[i % len(digest)]
        vals.append((b / 127.5) - 1.0)
    norm = math.sqrt(sum(v * v for v in vals)) or 1.0
    return [v / norm for v in vals]
```

**Operator protocol** (real model; both arms read storage):

```text
1. Generate tickets + exam JSONL (answer key from stories, fixed seed).
2. Load Postgres. Embed each ticket once; store vector + model id.
   Embed each exam question once; store that vector beside the exam row.
3. Arm A and arm B: never call the embedding API.
   Vector leg uses stored ticket vectors and the stored question vector.
   Arm B additionally uses the keyword index built from the same text.
4. Score both arms against the unchanged answer key.
5. Re-run is deterministic until model id, text prep, or stored vectors change.
```

Today’s loader (`scripts/retail/embed_service_queries.py`) still calls `hash_embed` so local smoke tests need no API. **Promotion A/B** switches that step to a pinned live model with the store-once rule above; the hash path stays for tests that only prove wiring. Plan: `docs_manual_gen/ref_plan/completed/REFACTOR_SAMSUNG_RETAIL_SERVICE_BRAIN.md` (decision on shared embeddings; role split of exam author vs search coder deferred to a later slice).

<h3 id="war-story-2-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">2.5 Takeaway</h3>

Freeze **document and question** vectors from **one** embedding pass and point both A/B arms at that cabinet; keep checksum mocks for CI and keep the answer key independent of neighbor lists.

---

<h2 id="war-story-3" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">3. Operator PG load: CSV null timestamps and eval `.env` parity</h2>

**creation:** 261010-164800  
**last_updated:** 261010-164800  
**keywords:** postgres, csv, operator, embeddings, eval, second-brain  
**difficulty:** 3  
**significance:** 5  

<h3 id="war-story-3-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">3.1 Context</h3>

Phase 6 loaded synthetic tickets from CSV into Postgres, embedded rows with Gemini, then ran `--postgres` eval for V1 vs V1.1.

<h3 id="war-story-3-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">3.2 Root Cause</h3>

Open tickets used an **empty string** for `closed_at` in CSV. Postgres rejected `''` for `timestamptz`. Separately, `embed_service_queries.py` loaded repo `.env` but `eval_ticket_search.py` did not—query embeddings failed at runtime despite a successful embed step. A third issue: **language drift** — Portuguese ticket text with hard-coded `'english'` tsvector left the hybrid lexical leg empty.

<h3 id="war-story-3-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">3.3 Resolution</h3>

Map blank timestamp fields to **SQL NULL** in `load_service_queries.py`. Call `load_repo_env(ROOT)` in the Postgres eval entrypoint so **load, embed, and search** share the same embedding config. Introduce **`RETAIL_MARKET`** (`retail_brain/market.py`) so seed copy, eval paraphrases, `to_tsvector`, and `plainto_tsquery` share one Postgres text config (default **AU** / `english`).

<h3 id="war-story-3-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">3.4 Takeaway</h3>

Operator scripts are part of the product surface: treat CSV edge cases, `.env` loading, and **market locale** as **one contract** across every path that embeds or full-text searches tickets.

---

<h2 id="war-story-4" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">4. Hybrid RRF beside RAG: inverted lexical + dense + fuse (not overlap hacks)</h2>

**Payoff (read this first):** Ticket **RAG (retrieval-augmented generation: fetch similar past cases before the model answers)** needs **two retrieval legs** in production: **dense vectors** for customer paraphrase, and an **inverted lexical index** (BM25-class full-text, e.g. Postgres `tsvector` + GIN) on **index text you control once per ticket**. Fuse ranked lists with **RRF (reciprocal rank fusion: add scores from rank position, not raw similarity)**—optionally **rerank** top candidates with a cross-encoder. Do **not** scan every row counting **% token overlap** on LLM-condensed strings at query time; that is neither best practice nor scalable. Batch LLM enrichment of index copy is fine **offline**; infinite live boilerplate stripping is not the whole answer.

**creation:** 261010-234500  
**last_updated:** 261010-234500  
**keywords:** rag, hybrid-search, rrf, bm25, pgvector, tsvector, eval, design, retrieval, second-brain  
**difficulty:** 6  
**significance:** 9  

<h3 id="war-story-4-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.1 Context</h3>

Samsung retail **Second Brain** stores ~90–100k-scale **service tickets** in Postgres with **pgvector** embeddings and an optional **V1.1** mode: vector leg + lexical leg + **RRF**. Manual PDFs stay on a **separate wiki plane** (story #1). Eval uses **paraphrase questions** (anti-leakage): stored tickets carry `"Customer reports: … Case ref ITM-… / T-…"`, while exam queries sound like live callers and omit case refs.

After Phase 6 A/B with real Gemini embeddings, **strict recall@1** was ~95% on vectors—but **every eval row reported an empty lexical leg**, so **hybrid top-1 identical to vector-only**. Hybrid was wired; it was not **contributing**.

<h3 id="war-story-4-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.2 What industry practice actually looks like</h3>

Modern **hybrid retrieval** stacks (Elasticsearch/OpenSearch **RRF**, Azure AI Search hybrid, Vespa, many RAG tutorials) converge on the same shape:

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Stage</th><th>Role</th><th>Typical tech</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd">① Lexical</td><td style="background:#e8f5e9">Exact/rare tokens, SKUs, error codes, product strings</td><td style="background:#e8f5e9">Inverted index — BM25 or Postgres FTS (`tsvector`, GIN)</td></tr>
<tr><td style="background:#e3f2fd">② Dense</td><td style="background:#e8f5e9">Paraphrase, vague customer wording</td><td style="background:#e8f5e9">Embedding + ANN (pgvector, HNSW, etc.)</td></tr>
<tr><td style="background:#e3f2fd">③ Fuse</td><td style="background:#fff3e0">Merge two rank lists without calibrating scores</td><td style="background:#fff3e0">RRF (Cormack et al.; widely adopted in OpenSearch 2.x+)</td></tr>
<tr><td style="background:#e3f2fd">④ Rerank (optional)</td><td style="background:#ede7f6">Precision on top 20–50</td><td style="background:#ede7f6">Cross-encoder or LTR model</td></tr>
</tbody>
</table>

**References (external):**

- [OpenSearch — Reciprocal rank fusion](https://opensearch.org/docs/latest/search-plugins/search-relevance/rrf/) — productized RRF over lexical + neural legs.
- [Azure AI Search — Hybrid search (BM25 + vectors)](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview) — official hybrid overview.
- [Cormack, Clarke, Büttcher — Reciprocal Rank Fusion outperforms Condorcet (2009)](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) — original RRF paper.

**RAG** here means: retrieve ticket (or wiki) chunks **before** the agent composes an answer—not “vectors only.” Hybrid is how you keep **both** “SM-A156” keyword signal **and** “my phone gets hot and dies by lunch” semantic signal.

<h3 id="war-story-4-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.3 Root cause in our stack</h3>

```mermaid
graph TD
  A[Stored ticket prose] --> B{What gets indexed?}
  B -->|Before fix| C[raw customer_query_text]
  C --> D[to_tsvector english]
  E[Paraphrase exam query] --> F[plainto_tsquery live text]
  D --> G{token overlap?}
  F --> G
  G -->|prefix + Case ref only on index| H[lexical leg empty]
  I[Vector leg] --> J[recall ok alone]
  H --> K[RRF adds nothing]
  J --> K

  style A fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style H fill:#ffebee,stroke:#c62828,stroke-width:1px,font-size:9px
  style K fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style J fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
```

Three reinforcing bugs:

1. **Index/query asymmetry** — FTS built from boilerplate-heavy stored text; exams omit `"Customer reports:"` and `"Case ref …"`.
2. **Weak query parser** — `plainto_tsquery` on unnormalized paraphrase vs `websearch_to_tsquery` on normalized text.
3. **Corpus twins** — cyclic issue templates produced duplicate `(model, body)` rows; strict gold expects a single ticket id (vectors tie).

<h3 id="war-story-4-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.4 Anti-pattern we rejected</h3>

A tempting shortcut: **LLM-condense every ticket to a short string**, then at query time **scan all rows** and pick max **% word overlap**.

| Approach | Verdict |
|----------|---------|
| O(n) overlap on condensed strings | <span style="background:#ffcdd2;padding:2px 4px">⚠</span> No inverted index; latency scales with cabinet size; brittle to live prefixes |
| Infinite regex strip at query time | <span style="background:#ffcdd2;padding:2px 4px">⚠</span> Cannot enumerate all future boilerplate |
| Batch LLM `search_text` at ingest | <span style="background:#c8e6c9;padding:2px 4px">✓</span> Valid **offline** enrichment (controlled once per ticket) |
| FTS on normalized `search_text` + dense + RRF | <span style="background:#c8e6c9;padding:2px 4px">✓</span> Matches industry hybrid shape |

<h3 id="war-story-4-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.5 Resolution (code anchors)</h3>

**Finite normalize at embed time** (`scripts/retail/retail_brain/text_normalize.py`):

```python
def search_text_for_fts(raw: str, *, market: str | None = None) -> str:
    """Index/query text for the lexical leg: drop prefix and case-ref trailer."""
    core = strip_market_prefix(raw or "", market=market)
    return strip_case_ref_suffix(core)
```

**Embed path** writes both vector (full prose for semantics) and lexical index (normalized body):

```python
fts_body = search_text_for_fts(text or "")
cur.execute(
    """
    UPDATE service_queries
    SET query_embedding = %s::vector,
        search_text = %s,
        query_tsv = to_tsvector(%s, coalesce(%s, ''))
    WHERE ticket_id = %s
    """,
    (emb_literal, fts_body, ts_cfg, fts_body, tid),
)
```

**Search path** — same normalize on the live query; inverted lookup via Postgres:

```python
q = fts_query_text(query)
# ...
AND query_tsv @@ websearch_to_tsquery(%s, %s)
ORDER BY ts_rank_cd(query_tsv, websearch_to_tsquery(%s, %s)) DESC
```

**RRF** unchanged in spirit — fuse vector rank list with lexical rank list (`retail_brain/rrf.py`):

```python
def reciprocal_rank_fusion(ranked_lists: Sequence[Sequence[str]], k: int = 60) -> List[Tuple[str, float]]:
    scores: Dict[str, float] = {}
    for ranked in ranked_lists:
        for rank, doc_id in enumerate(ranked, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))
```

**Seed** adds store/city so strict eval ids are not confounded by identical templates.

```mermaid
graph LR
  T[Ticket CSV] --> N[search_text_for_fts at embed]
  N --> GIN[GIN tsvector]
  T --> V[query_embedding Gemini]
  Q[Live paraphrase] --> EQ[fts_query_text]
  Q --> EV[query embedding]
  EQ --> LEX[lexical rank]
  EV --> VEC[vector rank]
  LEX --> RRF[RRF fuse]
  VEC --> RRF
  RRF --> TOP[top-k tickets to agent]

  style T fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style GIN fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style V fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style RRF fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style TOP fill:#ede7f6,stroke:#5e35b1,stroke-width:1px,font-size:9px
```

**Plan + parent link:** [`REFACTOR_RETAIL_RRF_STRIP_FLUFF.md`](../docs_manual_gen/ref_plan/completed/REFACTOR_RETAIL_RRF_STRIP_FLUFF.md) under [`REFACTOR_SAMSUNG_RETAIL_SERVICE_BRAIN.md`](../docs_manual_gen/ref_plan/completed/REFACTOR_SAMSUNG_RETAIL_SERVICE_BRAIN.md) Phase 5.1.

<h3 id="war-story-4-sec-6" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.6 Promotion rule (D6) unchanged</h3>

Turning hybrid on by default still requires **D6 (promotion rule: don’t enable hybrid search by default until tests show a clear upside)** evidence: literal **recall@1 (does the right ticket rank first?)** up or flat, and **false reuse (confidently applying another customer’s wrong answer)** not worse on paraphrase stratum (test questions worded differently from stored ticket text). Phase 5.1 makes the lexical leg **measurable**; operator must **re-embed** (`03_pg_up_and_load.sh`) before the next A/B.

<h3 id="war-story-4-sec-7" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">4.7 Takeaway</h3>

**RAG over tickets is hybrid by default in mature systems:** dense for language variation, inverted lexical for tokens that actually appear, **RRF** to combine ranks without score calibration. Control **index text once** (finite strip + optional offline LLM enrich); let **vectors** carry live paraphrase. That is the course we ship on `feature/rrf-strip-fluff`—not query-time LLM fluff stripping and not O(n) overlap scans.

---

<h2 id="war-story-5" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">5. Pin python3.12; do not call python3</h2>

**creation:** 261012-192500  
**last_updated:** 261012-192500  
**keywords:** python, cpython, abi, wheels, macos, path, scripts  
**difficulty:** 4  
**significance:** 7  

<h3 id="war-story-5-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">5.1 Context</h3>

A native search library published wheels for CPython 3.12 only. The Mac's `python3` was Apple's 3.9.6. Homebrew could not install 3.12: it saw an ancient Xcode and no longer ships Intel bottles.

<h3 id="war-story-5-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">5.2 Root Cause</h3>

`python3` is not a version pin. It is whatever is first on `PATH`, often the OS interpreter. A scanner that looks for the token `python3` with a word boundary also matches the start of `python3.12`, so a rename to the longer name still looks like the old command.

<h3 id="war-story-5-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">5.3 Key Insight</h3>

Call the minor version by name (`python3.12`) through one wrapper, and leave the system `python3` untouched. Install a relocatable CPython build when the package manager cannot bottle that ABI.

<h3 id="war-story-5-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">5.4 Resolution</h3>

`scripts/py` execs `python3.12` from `PATH` or `~/.local/bin`. Product shell scripts and shebangs use that wrapper or `python3.12`. The 3.12 tree is a python-build-standalone install under `~/.local/share/cpython-3.12`, not a replacement of `/usr/bin/python3`.

```bash
# second-brain · scripts/py
exec python3.12 "$@"
```

Verified with `python3.12 -m pytest -q tests/` (64 passed before the keyword-index tests, then the full suite including them).

<h3 id="war-story-5-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">5.5 Takeaway</h3>

When a wheel exists for one ABI only, pin that interpreter by its full name and do not treat `python3` as “the Python we installed.”

---

<h2 id="war-story-6" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">6. One keyword switch, external engines stay optional</h2>

**creation:** 261012-193000  
**last_updated:** 261012-193000  
**keywords:** design, system design, search, bm25, tantivy, opensearch, postgres  
**difficulty:** 5  
**significance:** 7  

<h3 id="war-story-6-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">6.1 Context</h3>

Ticket search needed several keyword engines (embedded Tantivy and bm25x, plus ParadeDB and OpenSearch) so production can change later and the repo can teach the differences. Postgres had to remain the ticket store.

<h3 id="war-story-6-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">6.2 Root Cause</h3>

An environment variable feels like a pure code switch, but ParadeDB is a different database image and OpenSearch is a separate Java process. Pointing the retail Postgres container at them would drop pgvector or add an always-on JVM. A doc sketch of a native library is also not a stable API until the installed wheel is inspected.

<h3 id="war-story-6-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">6.3 Key Insight</h3>

One protocol (`rebuild` + `search_ids`) can hide four clients. Default tests run only the in-process engine. External clients are real code paths with a fake cursor or fake HTTP transport. Missing index or URL raises; it does not fall back to full-text search and pretend the leg worked.

<h3 id="war-story-6-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">6.4 Resolution</h3>

`RETAIL_LEXICAL_BACKEND` defaults to `tantivy`. `lexical_ids()` delegates and no longer sends a tsquery. bm25x 0.3.1 accepts `BM25(index=..., method="lucene")` and `search(..., k=, subset=)`; ticket ids are stored beside the index in `tickets.json` because the extension's `load` does not return them. ParadeDB uses `RETAIL_PARADEDB_URL`. OpenSearch uses `RETAIL_OPENSEARCH_URL`.

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Backend</th><th>Unit test</th><th>Live service in verify</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd">tantivy, bm25x</td><td style="background:#e8f5e9">Temp directory</td><td style="background:#e8f5e9">No</td></tr>
<tr><td style="background:#e3f2fd">parade_db, open_search</td><td style="background:#fff3e0">Fake cursor / fake HTTP</td><td style="background:#ffebee">No, unless the URL is set outside verify</td></tr>
</tbody>
</table>

<h3 id="war-story-6-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">6.5 Takeaway</h3>

A config switch is honest only when the default path runs without the optional daemons, and a missing daemon fails loudly instead of silently searching the system of record with a different algorithm.

---

<h2 id="war-story-7" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">7. Split a corpus into profiles: derive paths from one switch</h2>

**creation:** 261015-050000  
**last_updated:** 261015-050000  
**keywords:** design, config, migration, gitignore, multi-tenant, llm wiki  
**difficulty:** 4  
**significance:** 6  

<h3 id="war-story-7-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">7.1 Context</h3>

`brain/` held the personal LLM Wiki project at its root, with a retail project nested at `brain/retail/`. The goal was two sibling brain-profiles (`brain/personal`, `brain/retail`), one active at a time via `BRAIN_PROFILE`, default retail.

<h3 id="war-story-7-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">7.2 Root Cause</h3>

Two silent traps. (1) The gitignored machine config `config/brain-stack.yaml` still set `wiki_vault: "brain/wiki"` and `obsidian.vault_path: "brain/wiki"`; a loader that merges local over example would keep pointing tools at a folder that no longer exists. (2) In `.gitignore`, a pattern with a slash in the middle is **anchored** to the file's directory: `raw/sources/**/*.pdf` in `brain/.gitignore` only ever matched `brain/raw/…`. That is why nested retail PDFs were committable — moving the personal tree would have silently started committing personal binaries.

<h3 id="war-story-7-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">7.3 Key Insight</h3>

Make the profile the **only** input: `brains_dir` + profile → `brain_root` → `wiki_vault` → Obsidian vault, all derived and never read from local overrides. Treat the legacy `brain_root: "brain"` as the parent dir. Rewrite ignore rules per profile (`personal/raw/sources/**/*.pdf`) and check `git status` shows only renames after the move.

<h3 id="war-story-7-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">7.4 Resolution</h3>

`scripts/brain/brain_stack.py` gained `resolve_brain_profile()` (env → yaml `active_brain_profile` → `retail`; unknown names raise) and a side-effect-free `profile-env` CLI; shell scripts `source scripts/brain/brain-profile-env.sh`. Hermes pid/log moved to repo `.cache/hermes/` so switching profiles between start and stop cannot lose the pid. Desktop app state (LLM Wiki `app-state.json`, Obsidian `obsidian.json`) is re-pointed by hand after the move.

<h3 id="war-story-7-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">7.5 Takeaway</h3>

When one folder becomes several, every dependent path must be computed from the single switch, and every ignore pattern must be re-read with its anchor in mind.

---

<h2 id="war-story-8" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">8. Long ticket text found no manual page: score only words the pages can match</h2>

**creation:** 261015-053000  
**last_updated:** 261015-053000  
**keywords:** retrieval, scoring, idf, pdf, eval, gold  
**difficulty:** 5  
**significance:** 7  

<h3 id="war-story-8-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">8.1 Context</h3>

The answer bundle's manual leg searches a page index of the fridge PDFs with the new ticket's text. Unit tests on short synthetic queries passed; the first run over 32 real FRU tickets returned **no manual hit at all** for 21 rows.

<h3 id="war-story-8-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">8.2 Root Cause</h3>

Page score = IDF-weighted share of query words present on the page. Words on **no** page (city names, `FRU-E406`, "Ticket context") received the *highest* IDF, so every page's share fell under the 0.2 floor. Secondary noise: fault-code sentences ("Display showed … on the service menu") pulled ranking toward display pages, and "drips" never matched "dripping".

<h3 id="war-story-8-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">8.3 Key Insight</h3>

A word that appears on no page cannot tell pages apart — drop it from the denominator instead of treating it as maximally important. Gold must be independent of the scorer: author-owned `manual_anchors` per issue (phrases a correct page contains), not pages the search itself returned.

<h3 id="war-story-8-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">8.4 Resolution</h3>

`pdf_pages._score` counts only indexed tokens; `tokenize` applies a light suffix stemmer; ties break on query bigrams then term density (TOC pages contain every word). `answer_bundle.manual_query` drops fault-code sentences; `manual_leg` drops the model code. Manual gold@±1 page went 9/30 → 27/30 with the fixture wiki.

<h3 id="war-story-8-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">8.5 Takeaway</h3>

Test retrieval on the real query shape early; synthetic short queries hide denominator effects that long, noisy inputs expose immediately.

---

<h2 id="war-story-9" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">9. "Garbage" PDF text was a shifted font, not noise</h2>

**creation:** 261015-053000  
**last_updated:** 261015-053000  
**keywords:** pdf, extraction, encoding, data quality  
**difficulty:** 4  
**significance:** 5  

<h3 id="war-story-9-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">9.1 Context</h3>

`pypdf` extracted the GE manual with runs like `$XWRPDWLF,FHPDNHU` — exactly the troubleshooting headings ("Interior light does not work", "Door not closing properly") the answer bundle needs.

<h3 id="war-story-9-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">9.2 Root Cause</h3>

An embedded font maps glyphs 29 code points below their characters (`$`+29 = `A`; space → `\x03`). The bytes were intact; 19,190 `\x03` "spaces" survived extraction. Collapsing whitespace first would have destroyed `\x1c`–`\x1f` (the digit 9, `:`, `;`).

<h3 id="war-story-9-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">9.3 Resolution</h3>

`build_pdf_page_index.repair_shifted_glyphs` decodes before cleaning: runs containing a shifted control char always decode; bare one-word runs decode only if the result is a manual word and the original is not (keeps `TROUBLESHOOTING`, part numbers). Test pins both cases; the committed index asserts no `\x03` remains.

<h3 id="war-story-9-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">9.4 Takeaway</h3>

Before discarding unreadable extraction, count the control characters — a constant offset is a cipher you can undo, and the clean step must run after the repair.

---

<h2 id="war-story-10" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">10. An inherited env default silently disabled the fault-code boost</h2>

**creation:** 261015-053000  
**last_updated:** 261015-053000  
**keywords:** config, defaults, hybrid search, live test  
**difficulty:** 3  
**significance:** 6  

<h3 id="war-story-10-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">10.1 Context</h3>

The first live answer run (Postgres + Gemini) showed `code_in_query` rows no better in `rrf_term_boosted` than in `vector_only`, although the ABC ladder had shown mode C lifting them from 0.15 to 0.65.

<h3 id="war-story-10-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">10.2 Root Cause</h3>

`RETAIL_FAULT_CODE_PREFIX` defaults to the phone-era `SAM-E`. The ops scripts export `FRU-E`; the new CLI and live test did not, and `.env` had no entry — so no FRU code was ever recognised and the boost never fired, with no error.

<h3 id="war-story-10-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">10.3 Resolution</h3>

The answer CLI and live test default the prefix from the company profile (`fault_code_prefix: FRU-E`); the bundle's own `fault_code` field reads the profile directly. Same-issue@2 on `code_in_query` went 3/9 → 5/9.

<h3 id="war-story-10-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">10.4 Takeaway</h3>

When a domain moves (phones → fridges), grep every env default for the old domain; a new entry point must take domain constants from the domain config, not from whatever the shell happened to export.

---

<h2 id="war-story-11" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">11. Three lexical arms: overlap, Postgres FTS, Tantivy</h2>

**creation:** 261026-201800  
**last_updated:** 261027-172100  
**keywords:** design, system design, bm25, tantivy, tsvector, lexical search, rrf, postgres  
**difficulty:** 6  
**significance:** 8  

<h3 id="war-story-11-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">11.1 Context</h3>

Hybrid search always has a **keyword leg** beside vectors. Story 4 already says that leg should be an inverted index, not a scan of every row. This stack then grew **two** keyword implementations at once:

- Manual chunks (about **200** rows per lane after SKU filter) score tokens in Python (`raw_lexical.py`).
- Historical tickets (**1000** rows, FRU profile) score keywords with **Tantivy** on disk, then fuse with pgvector using reciprocal rank fusion. Mode C also boosts fault codes such as `FRU-E###`.

Postgres already stores `tsvector` columns (`manual_chunks.chunk_tsv`, ticket `query_tsv`) but the live rankers do not use them for the hybrid keyword list. A restest on 2026-10-26 of the 100-row FRU eval reproduced the published ladder: **recall@1 0.25 → 0.44 → 0.54** for vector-only, normal fusion, and term-boosted fusion. The lexical leg was nonempty on **100/100** hybrid rows. Dropping Tantivy “to match the manuals” would throw away that ladder without a new measurement.

The small-pool exception then failed on a bundled Samsung question. The expected page-27 installation chunk really contained **50–110°F (10–43°C)** as searchable text, but ranked **48th of 59** lexically. Its fused full-pool diagnostic rank was **45**; production admitted only the top 20 lexical and vector candidates, so the gold chunk never reached reciprocal rank fusion.

<h3 id="war-story-11-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">11.2 Root Cause</h3>

The manual pool is small enough that an O(pool) overlap score is cheap and easy to debug. Ticket search was tuned against a **BM25-class** index plus a code boost. Those constraints are different. Treating “we already wrote a Python scorer” as a reason to delete Tantivy confuses **implementation convenience** with **the metric the ticket contract cares about** (strict top-1 ticket id, especially `code_in_query`, which only moves under the boost: **0.15 → 0.65**).

The Python scorer is not BM25. It sums, per query token, `1 + log(1 + hits − 1)` inside one chunk. It does **not** divide by document length, use inverse document frequency across the corpus, remove stop words, or deduplicate repeated query tokens. Rare codes and common words compete on the same scale.

For the failed Samsung chunk, **`the` contributed 18.20 points**, **`a` 5.89**, and **`and` 5.58**: those three words supplied about **66%** of its 44.68-point lexical score. The loop visits every occurrence in the query, so five copies of `the` score the same chunk term five times. A troubleshooting chunk containing repeated common words plus `food`, `warm`, `room`, and `temperature` reached **60.54** and ranked first, even though it did not contain the requested operating range.

**second_brain** · `tests/retail_multi_profiles/lib/raw_lexical.py`

```python
def lexical_score(query: str, chunk_text: str) -> float:
    """Sum of query term hits in chunk (log-damped repeat hits)."""
    # Repeated query terms score repeatedly; there is no IDF, stop-list, or length norm.
    q_tokens = tokenize(query)
    c_tokens = tokenize(chunk_text)
    freq: dict[str, int] = {}
    for t in c_tokens:
        freq[t] = freq.get(t, 0) + 1
    score = 0.0
    for qt in q_tokens:
        hits = freq.get(qt, 0)
        if hits:
            score += 1.0 + math.log1p(hits - 1)
    return score
```

<h3 id="war-story-11-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">11.3 Key Insight</h3>

Pick the lexical arm from **ranking quality, token rarity, corpus size, and the eval you refuse to regress**—not from how many services you wish you had.

<span style="background:#ffebee;padding:2px 4px">A small pool makes an O(n) scan cheap; it does not make naive relevance scoring correct.</span>
<span style="background:#fff3e0;padding:2px 4px">One database, need SQL filters → Postgres full-text is the middle step.</span>
<span style="background:#e3f2fd;padding:2px 4px">Proven BM25 + field boosts on a larger set → keep the sidecar until an A/B replaces it.</span>

<h3 id="war-story-11-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">11.4 Resolution</h3>

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Arm</th><th>What it computes</th><th>Where this repo uses it</th><th>Keep when</th><th>Risk</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd"><strong>In-process overlap</strong></td><td>Token hits inside one string, log-damped repeats</td><td style="background:#ffebee">Current manual PG hybrid (`rank_chunks_lexical`)</td><td>Only deterministic fixtures where ranking quality is not being evaluated</td><td style="background:#ffebee">Common and repeated words dominate even in a 59-chunk product pool</td></tr>
<tr><td style="background:#e3f2fd"><strong>Postgres <code>tsvector</code></strong></td><td>Document vectors + <code>tsquery</code>, optional <code>ts_rank</code>, GIN index ([Postgres text search](https://www.postgresql.org/docs/current/textsearch-intro.html))</td><td style="background:#fff3e0">Columns exist; hybrid rank path does not read them</td><td>You want keyword search in the same database as vectors and row filters, and you will retune</td><td style="background:#fff3e0">English config, ranking defaults, and phrase behavior differ from Tantivy BM25</td></tr>
<tr><td style="background:#e3f2fd"><strong>Tantivy</strong></td><td>On-disk inverted index, BM25-class scores ([Tantivy](https://github.com/quickwit-oss/tantivy))</td><td style="background:#e8f5e9">Ticket keyword leg; recommended manual keyword leg</td><td>The ABC ladder (0.25 / 0.44 / 0.54) must stay and manuals need real relevance scoring</td><td style="background:#fff3e0">Separate ticket/manual indexes must be rebuilt and synchronized from Postgres</td></tr>
</tbody>
</table>

```mermaid
graph TD
  Q[Query tokens] --> M{Which corpus?}
  M -->|Manual chunks| P[Tantivy BM25 manual index]
  M -->|1000 tickets| T[Tantivy BM25 plus optional FRU-E boost]
  P --> R[RRF with vector ranks]
  T --> R
  R --> H[Top hits]
  style Q fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style P fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style T fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style R fill:#ede7f6,stroke:#5e35b1,stroke-width:1px,font-size:9px
  style H fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
```

**Updated decision after the Samsung failure:** keep separate physical indexes but reuse one Tantivy backend contract. The ticket index stores `ticket_id`, model, and ticket text. The manual index stores **`manual_chunk_id`**, brand, OEM model, source path, and chunk text. Postgres remains authoritative; each disposable index rebuilds from its own rows. This unifies BM25 behavior without pretending tickets and manual passages share one schema or one score.

Background on why fusion uses ranks rather than raw scores: [Cormack, Clarke, and Büttcher, Reciprocal Rank Fusion (SIGIR 2009)](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf). Story 4 covers the empty-lexical-leg failure mode; this story covers **which index** is allowed to be “simple.”

<h3 id="war-story-11-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">11.5 Takeaway</h3>

A cheap token-overlap loop can prove wiring, but it cannot stand in for relevance: even 59 filtered chunks need rarity weighting, length normalization, and a measured BM25 regression.

---

<h2 id="war-story-12" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">12. Bundled answers keep separate legs</h2>

**creation:** 261026-201800  
**last_updated:** 261026-201800  
**keywords:** design, system design, rag, hybrid search, orchestration, eval  
**difficulty:** 7  
**significance:** 9  

<h3 id="war-story-12-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">12.1 Context</h3>

A support question often needs **two kinds of evidence**: what the **manual** says (temperatures, pressures, button sequences) and what a **past ticket** actually did (which part was replaced). The product already runs those as separate searches and stores both hit lists in one JSON document (`retail_answer.v1` from `build_answer_bundle`). It does **not** yet generate one judged answer from both lists, and it does **not** put manual chunks and ticket rows in one ranked index.

Two designs compete:

- **Separate legs.** Each corpus keeps its own ingest, filters, and ranker. An orchestrator takes a fixed top-k from each leg and builds one prompt.
- **One chunk index.** Convert every source to chunks in Postgres and run one hybrid query, hoping scores are comparable.

Vendor write-ups of multi-source assistants describe the first shape: route or fan out to **specialized stores**, then synthesize. Examples: [LangChain multi-source router](https://docs.langchain.com/oss/python/langchain/multi-agent/router-knowledge-base), [Azure agentic RAG](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-agentic) (the agent chooses indexes instead of one fixed corpus), [AWS Bedrock multi knowledge-base routing](https://aws.amazon.com/blogs/machine-learning/build-observable-enterprise-agentic-retrieval-using-managed-amazon-bedrock-knowledge-base-with-aws-cloudformation/), and [Pinecone multi-knowledge-base orchestration](https://docs.pinecone.io/guides/marketplace/kat-overview).

<h3 id="war-story-12-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">12.2 Root Cause</h3>

Chunks from different legs are **not** interchangeable units:

| Difference | Manual chunk | Historical ticket |
|------------|--------------|-------------------|
| Source | PDF or markdown guide | A closed service row |
| Text | Procedure prose | Customer wording plus a short resolution |
| Filter | Model / SKU on the file | `model_filter` plus optional fault-code boost |
| Success metric | Judge pass on a gold sentence (M90) | recall@1 on a ticket id (T100 / ABC) |
| Score meaning | Rank inside the manual pool | Rank inside the ticket pool |

A single reciprocal-rank list across both pools would compare those ranks as if they were the same kind of relevance. They are not. A shared embedding dimension does not fix that.

Per-leg LLM listwise rerank made this worse for manuals: three M90 reruns of the same Postgres hybrid-plus-rerank profile scored **36, 34, then 35** out of 60 answerable questions, with retrieval sets often identical and only order or judge text moving. That is a poor control for a bundled experiment.

<h3 id="war-story-12-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">12.3 Key Insight</h3>

Unify at **context assembly**, not at **the index**. Keep leg-specific scoring (including a fault-code boost that manuals do not need). Send a **boring, fixed packet** to the answer model: top **5** manual hits (same as the manual benchmark) and top **2** ticket hits (the bundle default already in code).

<span style="background:#e8f5e9;padding:2px 4px">Same math (RRF) may be reused. Same index must not be.</span>

<h3 id="war-story-12-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">12.4 Resolution</h3>

```mermaid
graph TD
  Q[One question] --> ML[Manual leg: PG hybrid RRF top 5]
  Q --> TL[Ticket leg: vector plus Tantivy top 2]
  ML --> C[Labeled concat]
  TL --> C
  C --> A[One answer call]
  A --> J[Judge vs gold that cites both sources]
  style Q fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style ML fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
  style TL fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
  style C fill:#ede7f6,stroke:#5e35b1,stroke-width:1px,font-size:9px
  style A fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
  style J fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
```

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Choice</th><th>Separate legs + fixed concat</th><th>One homogeneous chunk index</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd"><strong>Leg-specific rules</strong></td><td style="background:#e8f5e9">Fault-code boost, SKU filter, wiki vs raw manuals stay local</td><td style="background:#ffebee">Boosts and filters become special cases inside one ranker</td></tr>
<tr><td style="background:#e3f2fd"><strong>Regression</strong></td><td style="background:#e8f5e9">M90 and ticket recall@1 stay valid controls</td><td style="background:#fff3e0">A blended score hides which corpus regressed</td></tr>
<tr><td style="background:#e3f2fd"><strong>Later rerank</strong></td><td style="background:#e8f5e9">Optional profiles: inside one leg, on the merged packet, or both — after a baseline</td><td style="background:#fff3e0">Rerank has nothing stable to compare against</td></tr>
<tr><td style="background:#e3f2fd"><strong>Industry fit</strong></td><td style="background:#e8f5e9">Matches multi-knowledge-base orchestration in the references above</td><td style="background:#fff3e0">Fits when every document is the same genre</td></tr>
</tbody>
</table>

What “deterministic merge” means **today** is narrower than an answer. `bundle_to_json` sorts keys so the **evidence** document is stable. It does not write the customer-facing paragraph. The next implementation step is the concat prompt and a 20-row gold file whose answers each require **one ticket resolution and one manual fact**. That file is `tests/retail_multi_profiles/data/retail-bundled-qa-b20.json`. Per-leg LLM rerank stays off for that baseline. Unified rerank of the merged packet is a later profile, not the first one.

Wiki-based manual retrieval remains a **different manual engine** (compiled pages over HTTP). It is another manual leg, not a reason to chunk tickets into the wiki.

<h3 id="war-story-12-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">12.5 Takeaway</h3>

Bundle search by concatenating fixed tops from separate indexes; do not rank a manual paragraph against a ticket resolution on one fused list until each leg has its own regression score.

---

<h2 id="war-story-13" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">13. Rerank the deep list, then keep five per ask</h2>

**Payoff (read this first):** If the right manual chunk is fused rank 12, a reranker that only reads the top 5 never sees it. Retrieve about 20, rerank that list, keep 5 for that subquery, and do not fuse those keeps back into one global 5.

**creation:** 261030-033700  
**last_updated:** 261030-033700  
**keywords:** rerank, cross-encoder, listwise, rrf, manual-rag, second-brain  
**difficulty:** 4  
**significance:** 7  

<h3 id="war-story-13-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">13.1 Context</h3>

A Samsung user-guide sentence (“Select a site … 50 °F … 110 °F”) sat at fused rank 12 for an ambient-temperature paraphrase. Production kept 5 chunks per file-capped hybrid list, then RRF-merged subqueries down to 5 again.

<h3 id="war-story-13-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">13.2 Root Cause</h3>

The listwise helper can read the question and the snippets, but the manual caller invoked it only after `top_k` had already dropped rank 12. A second global merge then let the other subquery’s chunks crowd the temperature hit out of the answer packet.

<h3 id="war-story-13-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">13.3 Resolution</h3>

For a probe row, hybrid search uses depth 20, then either a local cross-encoder or the existing listwise chat call reorders that 20, and each subquery keeps its own 5. Those lists are unioned. The default bundled profile still searches at depth 5 with no manual rerank.

<h3 id="war-story-13-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">13.4 Takeaway</h3>

Rerank the candidate pool you hope contains the answer. A second cutoff after that can delete the win. On the 2026-10-30 probe, listwise moved page 27 from rank 12 to rank 1, and the MiniLM cross-encoder left it outside the five. The answer packet still missed the sentence because an 8000-character manual budget filled first.

---

<h2 id="war-story-14" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">14. Rust “fearless concurrency” still needs PDFium fences</h2>

**Payoff (read this first):** Memory-safe Rust does not make PDFium thread-safe. After Tauri commands went `async` on Tokio’s multi-thread runtime, concurrent `read_file` calls could interleave in C and crash with `EXC_BAD_ACCESS`; the fix is explicit fences—`spawn_blocking`, a global PDFium mutex, panic guards, and per-wiki queue locks—not the slogan.

**creation:** 261018-194500  
**last_updated:** 261018-201200  
**keywords:** rust, concurrency, tauri, tokio, pdfium, mutex, spawn_blocking, panic, java, ffi, design, llm-wiki, nu_llm_wiki  
**difficulty:** 6  
**significance:** 8  

<h3 id="war-story-14-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">14.1 Context</h3>

**LLM Wiki** (`nu_llm_wiki`) is the React ingest wiki in this ecosystem; its **desktop shell** is **Tauri 2** with a **Rust** backend (`nu_llm_wiki/src-tauri/`) that reads PDFs, watches `raw/sources/`, runs subprocess CLIs, and serves a local API. Python eval and Second Brain RAG live elsewhere—this story is about the **process boundary** where native I/O meets a multi-threaded async runtime.

**Java mapping (where this code would live):** Think **Electron/Swing UI + a local Spring Boot or embedded Jetty** sidecar, except the “sidecar” is one OS process: the WebView is the frontend, Rust is the **controller/service layer**, and PDFium is **JNI into a vendor `.dylib`**. You would not run `Files.readAllBytes` + PDF parse on a **Netty event-loop thread**; you would not share one JNI handle across threads without a lock; you would register **WatchService** listeners that enqueue work instead of doing disk writes in the callback.

Rust’s **fearless concurrency** is often misread as “concurrency is easy.” For a Java reader the accurate reading is: **`Send` / `Sync` + ownership** catch many bugs the JVM only catches at runtime (or never, with data races on non-`volatile` fields). **`unsafe` C**, **`Executor` vs event loop**, and **`Error` you cannot catch** (native crash) still need the same fences you already use—`synchronized`, bounded pools, poison handling, generation counters—not a different religion.

<h3 id="war-story-14-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">14.2 Root Cause</h3>

Three forces collided in production-shaped dev on macOS ARM64—each has a direct Java-shaped reading:

1. **Tauri commands became `async fn`** on Tokio’s **multi-thread** runtime → like marking a **Spring `@Async` or WebFlux** handler async but still running a **blocking** `PDDocument.load` on the **same worker pool** that serves other requests. Two concurrent `read_file` calls can land on **different threads** (not the old “single command thread” mental model).
2. **PDFium via `pdfium-render`** → same class of bug as a **non-thread-safe JNI wrapper** around a C PDF library: two `synchronized`-free calls from different threads → **SIGSEGV** / **`EXC_BAD_ACCESS`**, not a tidy `IOException`.
3. **Parser panics** on bad bytes → morally similar to native code faulting, or to a library throwing **`AssertionError`** / **`OutOfMemoryError`** you did not anticipate: if it escapes the RPC boundary, the **whole JVM** (here: whole desktop app) is at risk unless you **isolate** or **fence**.

None of that is fixed by “Rust is memory safe.” **Safe Rust cannot make unsafe C thread-safe**—exactly as **the JVM cannot make a broken JNI library thread-safe** without your lock discipline.

<h3 id="war-story-14-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">14.3 Key Insight</h3>

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Java habit</th><th>What Rust adds in LLM Wiki</th><th>Where</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd"><code>ExecutorService.submit()</code> for blocking work</td><td><strong><code>spawn_blocking</code></strong></td><td><code>read_file</code>, writes in <code>fs.rs</code></td></tr>
<tr><td style="background:#e3f2fd"><code>synchronized(pdfium)</code></td><td>Global <code>Mutex&lt;()&gt;</code> + poison recovery</td><td><code>lock_pdfium()</code> in <code>fs.rs</code></td></tr>
<tr><td style="background:#e3f2fd">Per-tenant <code>ReentrantLock</code></td><td><code>OnceLock&lt;BTreeMap&lt;…, Arc&lt;Mutex&lt;()&gt;&gt;&gt;&gt;</code></td><td><code>with_queue_lock</code> in <code>file_sync.rs</code></td></tr>
<tr><td style="background:#e3f2fd"><code>ConcurrentHashMap&lt;String, Process&gt;</code></td><td><code>Arc&lt;Mutex&lt;HashMap&lt;…, Child&gt;&gt;&gt;</code> + <code>tokio::spawn</code></td><td><code>ClaudeCliState</code> in <code>claude_cli.rs</code></td></tr>
<tr><td style="background:#e3f2fd">Fence around JNI</td><td><code>catch_unwind</code> → <code>Err(String)</code></td><td><code>panic_guard.rs</code>, watcher worker</td></tr>
<tr><td style="background:#e3f2fd"><code>volatile</code> generation stamp</td><td><code>AtomicU64</code> watcher generation</td><td><code>file_sync.rs</code></td></tr>
</tbody>
</table>

**Mental model for Java readers:**

- **`Arc<Mutex<T>>`** ≈ shared object behind a **`ReentrantLock`** (or `Collections.synchronizedMap` when the critical section is tiny)—`Arc` is reference counting like **many handles to one heap object**; the mutex is still yours to order correctly.
- **`spawn_blocking`** ≈ **`executor.submit(Runnable)`** on a **fixed blocking pool**, while the “reactor” thread goes back to polling I/O—same reason Netty uses **`BlockingTaskExecutor`** or you offload to **`ForkJoinPool.commonPool()`** for CPU/blocking work (with care).
- **`OnceLock`** ≈ **`static volatile boolean initialized` + `synchronized` init-once** (safe publication of the PDFium bind)—like **double-checked locking done once** for a native library handle.
- **`catch_unwind` → `Result::Err`** ≈ there is **no** `catch (Throwable)` that saves you from JNI segfault; this is the closest Rust gets to turning **unexpected failure** into an **API error string**—still weaker than **`ProcessBuilder` in a child JVM** for untrusted PDFs.

Ownership is **compile-time thread confinement**: sharing mutable state without `Arc<Mutex<_>>` / channels usually **does not compile**—where Java might let you pass the same `ArrayList` into two threads and fail later at runtime.

```mermaid
flowchart TB
  subgraph ui [WebView React]
    A[Ingest / Sources UI]
  end
  subgraph tokio [Tokio async runtime]
    B[Tauri command async fn]
  end
  subgraph blocking [Blocking thread pool]
    C[run_guarded + PDF/Office extract]
    D[lock_pdfium Mutex]
    E[PDFium C library]
  end
  subgraph os_thread [Dedicated OS thread]
    F[notify watcher recv loop]
    G[with_queue_lock per project]
  end
  A -->|IPC| B
  B -->|spawn_blocking| C
  C --> D --> E
  F --> G
```

Read the diagram left-to-right like a **Java desktop app**: UI thread posts to a **service**; the service must **`executor.submit`** blocking JNI work; file events go to a **queue + worker**, not the `WatchService` callback thread.

<h3 id="war-story-14-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">14.4 Resolution</h3>

Each subsection below is **Rust mechanism → Java habit you already know**. Snippets add `// Java:` comments at the decision points.

#### 14.4.1 Async surface, blocking guts (`read_file`)

**Pattern:** public API stays **non-blocking** (`async` / `Future`); heavy I/O runs on a **blocking pool**. In Java you would write `return CompletableFuture.supplyAsync(() -> parsePdf(path), blockingExecutor);` and never touch PDF bytes on the thread that runs **WebSocket ping/pong** or **SSE flush**.

```rust
// nu_llm_wiki/src-tauri/src/commands/fs.rs (opening of read_file)
#[tauri::command]
pub async fn read_file(path: String, extract_images: Option<bool>) -> Result<String, String> {
    // Java: same reason you don't call PDDocument.load on the Netty EventLoop —
    // async fn only *looks* non-blocking; the body still runs on a tokio worker.
    tauri::async_runtime::spawn_blocking(move || {
        // Java: like wrapping the whole service method in try/catch for
        // AssertionError from a bad library — see panic_guard (14.4.3).
        run_guarded("read_file", || {
            let p = Path::new(&path);
            // Java: Optional cache → ifPresent return; else switch on extension.
            // ... cache hit, then match ext: "pdf" => extract_pdf_text(...), etc.
        })
    })
    .await // Java: future.get() / join() — wait for blocking pool, not for PDF on event loop
    .map_err(|e| format!("read_file blocking task join error: {e}"))? // pool/task failed to run
}
```

#### 14.4.2 Serialize every PDFium entry (C rules beat the type system)

**Pattern:** one **static native binding** + **one monitor** for all JNI/C entry. Java would use `private static final Object PDFIUM_LOCK = new Object();` and `synchronized (PDFIUM_LOCK) { nativeExtract(...); }` around **every** call—including page loops—because the vendor library documents **no concurrent use**.

Why **`std::sync::Mutex`** here and **`tokio::sync::Mutex`** elsewhere: this lock is taken **only inside `spawn_blocking`**, never held while **awaiting** I/O—Java equivalent: **never call `wait()` while holding a lock** you need for another thread’s JNI call.

```rust
// nu_llm_wiki/src-tauri/src/commands/fs.rs
// Java: static native library handle — initialize once (Initialization-on-demand holder idiom).
static PDFIUM: OnceLock<Result<Pdfium, String>> = OnceLock::new();

// Java: global monitor for all pdfium JNI — without it, two @Async workers = segfault.
static PDFIUM_LOCK: Mutex<()> = Mutex::new(());

pub(crate) fn lock_pdfium() -> MutexGuard<'static, ()> {
    // Java: ReentrantLock after unexpected Error — here "poisoned" mutex after panic.
    // Team judged pdfium has no cross-call Java-style static mutable state to corrupt.
    PDFIUM_LOCK
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}
```

```rust
// nu_llm_wiki/src-tauri/src/commands/extract_images.rs (extract_pdf_images)
pub fn extract_pdf_images(path: &str, options: &ExtractOptions)
    -> Result<Vec<ExtractedImage>, String>
{
    // Java: synchronized (PDFIUM_LOCK) { try (PDDocument doc = load...) { iterate pages } }
    // Guard must cover *entire* native session, not just load_pdf_from_file().
    let _guard = crate::commands::fs::lock_pdfium();
    let pdfium = crate::commands::fs::pdfium()?;
    let doc = pdfium.load_pdf_from_file(path, None)
        .map_err(|e| format!("Failed to open PDF '{path}': {e}"))?;
    // ... walk pages / image objects ...
}
```

#### 14.4.3 Panic fence at the Tauri command boundary

**Pattern:** turn **Rust panic** (unwind) into **`Result::Err`** at the RPC edge—closest Java analogy is catching **`Exception`** at the controller and returning **400/500 JSON**, **not** catching **`Error`** from broken JNI (segfault still kills the process).

```rust
// nu_llm_wiki/src-tauri/src/panic_guard.rs
pub fn run_guarded<T, F>(label: &str, f: F) -> Result<T, String>
where
    F: FnOnce() -> Result<T, String>,
{
    match catch_unwind(AssertUnwindSafe(f)) {
        Ok(r) => r, // Java: normal return or thrown IOException → handled Result::Err
        Err(payload) => Err(report(label, payload)), // Java: catch (Exception e) → error DTO
    }
}

fn report(label: &str, payload: Box<dyn Any + Send>) -> String {
    // Java: e.getMessage() when panic payload is a String; else generic error id.
    let msg = if let Some(s) = payload.downcast_ref::<String>() {
        s.clone()
    } else if let Some(s) = payload.downcast_ref::<&str>() {
        (*s).to_string()
    } else {
        "(non-string panic payload)".to_string()
    };
    eprintln!("[panic_guard] command '{label}' panicked: {msg}"); // Java: log.error + MDC
    format!("Internal error in {label}: {msg}") // Java: ProblemDetail / @ControllerAdvice body
}
```

**Limitation (honest “fearless”):** `AssertUnwindSafe` is a **team assertion** the closure leaves no broken **Rust** invariants—like documenting “this `synchronized` block is re-entrant safe.” Panic **inside PDFium FFI** can still corrupt C heaps (**JNI segfault class**). Stronger Java pattern: **spawn a short-lived child process** to parse untrusted PDFs; LLM Wiki chose in-process fences for desktop latency.

#### 14.4.4 Source watch: channel, OS thread, per-project locks, generation stamp

**Pattern:** **WatchService / inotify callback thread** does almost nothing—`try_send` into a **bounded queue**; one **consumer thread** batches paths and writes queue JSON under a **per-tenant lock**. **Generation stamp** ≈ `volatile long listenerEpoch` checked before commit so a **restarted watcher** does not apply stale events (like invalidating an old `Future` after `shutdownNow()`).

```rust
// nu_llm_wiki/src-tauri/src/commands/file_sync.rs (abbreviated)
// Java: private static final AtomicLong WATCHER_EPOCH = new AtomicLong();
static WATCHER_GENERATION: AtomicU64 = AtomicU64::new(0);

let watcher_generation = WATCHER_GENERATION.fetch_add(1, Ordering::SeqCst) + 1;
// Java: synchronized(projectRootLock) { reset queue state } before registering new WatchKey
with_queue_lock(&root, || reset_processing_tasks(&root, &project_id))?;

// Java: new ArrayBlockingQueue<>(8192) — drop/backpressure if UI saves flood the watcher
let (tx, rx) = mpsc::sync_channel::<PathBuf>(8_192);
std::thread::spawn(move || {
    // Java: single-threaded consumer Runnable — NOT the WatchService callback thread
    let mut pending = BTreeSet::<PathBuf>::new();
    loop {
        match rx.recv_timeout(Duration::from_millis(700)) {
            Ok(path) => { pending.insert(path); /* coalesce burst like draining queue.drainTo */ }
            Err(RecvTimeoutError::Timeout) => { /* idle: periodic full rescan */ }
            Err(RecvTimeoutError::Disconnected) => break,
        }
        // Java: try { handleChanges(); } catch (Throwable t) { log; keep consumer alive; }
        let result = catch_unwind(AssertUnwindSafe(|| {
            handle_changed_paths(/* … */, watcher_generation, paths)
        }));
    }
});

fn is_active_watcher_generation(generation: u64) -> bool {
    // Java: if (epoch != WATCHER_EPOCH.get()) return; // stale watch registration
    WATCHER_GENERATION.load(Ordering::SeqCst) == generation
}
```

```rust
// nu_llm_wiki/src-tauri/src/commands/file_sync.rs
fn queue_lock_for(root: &Path) -> Arc<Mutex<()>> {
    let key = path_key(root); // Java: tenantId = canonicalPath.toString()
    let mut locks = QUEUE_LOCKS
        .get_or_init(|| Mutex::new(BTreeMap::new()))
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner());
    // Java: short synchronized(registry) { locks.computeIfAbsent(tenantId, k -> new ReentrantLock()) }
    locks.entry(key).or_insert_with(|| Arc::new(Mutex::new(()))).clone()
}

fn with_queue_lock<T>(root: &Path, f: impl FnOnce() -> Result<T, String>) -> Result<T, String> {
    let lock = queue_lock_for(root);
    let _guard = lock.lock().unwrap_or_else(|poisoned| poisoned.into_inner());
    // Java: lock.lock(); try { readJsonQueue(); mutate(); writeJsonQueue(); } finally { unlock }
    f()
}
```

#### 14.4.5 Async subprocess registry (Claude CLI)

**Pattern:** **`ProcessBuilder` + `ConcurrentHashMap<String, Process>`** for cancel-by-id; **async stdout** on helper tasks (like **`process.getInputStream()` on an executor**). Critical detail: **do not hold the map lock across `Process.waitFor()`**—same as not holding `synchronized(children)` while blocking on exit, or **`claude_cli_kill`** cannot remove the process.

```rust
// nu_llm_wiki/src-tauri/src/commands/claude_cli.rs (abbreviated)
#[derive(Default)]
pub struct ClaudeCliState {
    // Java: ConcurrentHashMap<String, Process> but async: lock().await = await mutex
    children: Arc<Mutex<HashMap<String, Child>>>,
}

state.children.lock().await.insert(stream_id.clone(), child);
// Java: executor.submit(() -> IOUtils.lineIterator(stdout, UTF_8).forEachRemaining(emit))

tokio::spawn(async move {
    // … emit stdout lines to webview …
    // Java: Process p = map.remove(id); then p.waitFor() — never waitFor inside map sync
    let child_opt = children.lock().await.remove(&stream_id_task);
    let exit_code = if let Some(mut child) = child_opt {
        child.wait().await.ok().and_then(|s| s.code())
    } else {
        None // claude_cli_kill won the race — like destroyForcibly() already called
    };
});
```

#### 14.4.6 What Rust did not solve in this app

| Problem | Rust fence | Java-shaped equivalent |
| --- | --- | --- |
| PDFium thread safety | Global `lock_pdfium` | `synchronized(PDFIUM_MONITOR)` on every JNI call |
| Parser panics | `run_guarded` / watcher `catch_unwind` | `@ControllerAdvice` for `Exception`; child process for untrusted parse |
| Stale watcher after rebind | `WATCHER_GENERATION` | `AtomicLong epoch` checked before applying events |
| Disk-full failed rebuild | Ops / monitoring | Same — no language fixes full disk |
| TS ingest orchestration | `withProjectLock` in JS | Per-tenant `Lock` in JavaScript — same idea, no `Send`/`Sync` |

<h3 id="war-story-14-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">14.5 Takeaway</h3>

For a Java reader auditing **`nu_llm_wiki`’s Rust`, read it as **a desktop service layer you already know**, with sharper compile-time rules:

| If you see… | Think Java… |
| --- | --- |
| `async fn` + `spawn_blocking` | WebFlux/Netty handler + `supplyAsync` on blocking executor |
| `lock_pdfium` | Global monitor around non-thread-safe JNI |
| `run_guarded` | Controller boundary catching `Exception` → error JSON (not segfault) |
| `with_queue_lock` | Per-tenant `ReentrantLock` around queue file |
| `WATCHER_GENERATION` | Invalidation generation on listener re-register |
| `ClaudeCliState` | `ConcurrentHashMap` of `Process` + stream pump executors |

**Fearless concurrency** = fewer **silent shared-mutation** bugs at compile time. **Fearful concurrency** = still yours wherever **C, blocking, and panics** meet **many threads**—document the fences in `spawn_blocking`, `lock_pdfium`, `panic_guard`, and `with_queue_lock` instead of hiding behind the slogan. Eval/RAG concurrency stays in **Python**; this story is only the **desktop native** layer.

---

<h2 id="war-story-15" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">15. Map large PDFs before cross-document synthesis</h2>

**creation:** 261111-220300<br>
**last_updated:** 261111-220300<br>
**keywords:** design, system design, PDF, LLM, context window, map-reduce, evaluation, provenance, resume<br>
**difficulty:** 6<br>
**significance:** 8

<h3 id="war-story-15-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">15.1 Context</h3>

An evaluation author needed to create 20 broad, cross-brand questions from four original refrigerator manuals. A strong multimodal model was asked to read all four PDFs in one structured-output request so every gold answer stayed grounded in the original documents.

<h3 id="war-story-15-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">15.2 Root Cause</h3>

The PDFs totaled tens of megabytes and included long, multilingual manuals. The request passed file-upload validation but failed with `context_length_exceeded`. File attachments do not remove context limits: PDF extraction, layout interpretation, and repeated language pages still consume the model’s input budget.

A second trap appeared after the staged run succeeded: a substring guard intended to reject questions mentioning “RAG” also rejected the ordinary word “storage.” Safety validation must use token boundaries, not raw substring membership.

<h3 id="war-story-15-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">15.3 Key Insight</h3>

For large cross-document authoring, separate **source reading** from **cross-source reasoning**. Map each original PDF into a bounded, source-addressable evidence packet; then reduce those packets into the final structured artifact. Preserve raw responses and hashes at both stages so retrying synthesis does not repeat expensive PDF reads.

<h3 id="war-story-15-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">15.4 Resolution</h3>

```mermaid
graph LR
 A[Four original PDFs] --> B[One evidence call per PDF]
 B --> C[Bounded evidence packets]
 C --> D[One cross-document synthesis]
 D --> E[Schema validation]
 E --> F[Human review + frozen hash]

 style A fill:#e3f2fd,stroke:#1976d2,stroke-width:1px,font-size:9px
 style B fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
 style C fill:#ede7f6,stroke:#5e35b1,stroke-width:1px,font-size:9px
 style D fill:#fff3e0,stroke:#e65100,stroke-width:1px,font-size:9px
 style E fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
 style F fill:#e8f5e9,stroke:#2e7d32,stroke-width:1px,font-size:9px
```

The authoring module records source SHA-256 hashes, versioned prompts, provider response ids, raw responses, compact packets, and append-only progress. A `--resume` path reuses the four packets and repeats only final synthesis. Stable source ids are injected from repository paths instead of trusting model-generated document titles.

The validator uses word-boundary matching for forbidden architecture labels, so `RAG` is rejected while `storage` remains valid. Mocked tests cover one-PDF request boundaries, four-packet synthesis, safe overwrite, resume artifacts, and schema distribution before live calls.

<h3 id="war-story-15-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">15.5 Takeaway</h3>

When source documents can overflow one model context, **map first, reduce second, and checkpoint between them**. Treat source identity, hashes, and retry boundaries as part of correctness—not merely as operator convenience.

---

<h2 id="war-story-16" style="color:#1565c0;margin-top:1.35em;margin-bottom:0.5em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px">16. Let the judge describe quality; let code compute the score</h2>

**creation:** 261111-232800<br>
**last_updated:** 261111-232800<br>
**keywords:** design, system design, evaluation, LLM judge, rubric, partial credit, blinding, calibration<br>
**difficulty:** 5<br>
**significance:** 8

<h3 id="war-story-16-sec-1" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">16.1 Context</h3>

A retrieval comparison used one binary judge decision per answer. Semantically close answers failed whenever they omitted one rubric bullet, while citation formatting and factual correctness were mixed into the same result.

<h3 id="war-story-16-sec-2" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">16.2 Root Cause</h3>

The model was asked to perform three jobs at once: interpret criteria, choose pass/fail severity, and aggregate the result. Any strict interpretation of one bullet could erase otherwise useful evidence. The same model family that authored the answer key could also introduce self-preference, and arm labels could create position or architecture bias.

<h3 id="war-story-16-sec-3" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">16.3 Key Insight</h3>

Use the model for the qualitative task it handles well—classifying dimensions and explaining criterion coverage. Keep weights, thresholds, critical-claim caps, and compatibility decisions in deterministic code. The model’s confidence remains a review signal, not a calibrated probability.

<h3 id="war-story-16-sec-4" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">16.4 Resolution</h3>

The judge now returns 0–4 correctness, completeness, grounding, unsupported-claim, and citation dimensions plus per-criterion `met`, `partly_met`, or `not_met`. Code computes the frozen 0–100 score:

- correctness: 40%;
- completeness: 25%;
- manual grounding: 25%;
- supported-claims component: 10%.

A non-critical omission only lowers dimensions. A missed critical claim caps the score at 69; a direct critical contradiction caps it at 49. Citation quality stays outside the semantic score. Low-confidence and borderline rows are flagged for review.

Candidates receive opaque deterministic ids, arm labels never enter prompts, task order is seeded, and the question-author provider must differ from the judge provider. A live gold-equals-candidate smoke returned 100/100 from the independent judge.

<h3 id="war-story-16-sec-5" style="color:#00695c;margin-top:1.05em;margin-bottom:0.4em;font-weight:600">16.5 Takeaway</h3>

Ask an LLM judge for **structured observations**, not final policy. Deterministic code should own arithmetic and gates; humans should own uncertain or consequential adjudication.

---

<h2 id="war-story-17" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">17. Reading more is not the same as searching better</h2>

**id:** SB-16  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** RAG, Search Evaluation, LLM Wiki  
**technologies:** Python  
**keywords:** design, system design, RAG, LLM wiki, context budget, token limit, blind evaluation  
**difficulty:** 6  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-17-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">17.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When two search methods feed an AI, give both the same amount of text. Otherwise the test may measure how much was read, not how well it was found.</strong>

<h3 id="war-story-17-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">17.2 The Problem</h3>

The [assistant](#about-project) can answer from an AI-written wiki or from the original documents. An earlier test compared the two on broad questions, but **the wiki side received about three to four times more text than RAG**. The scores were 35 for the wiki and 42 for RAG, out of 100, and **neither number could settle which method was better**.

<h3 id="war-story-17-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">17.3 Context</h3>

It is like an open-book exam in which one student may bring four books and the other only one. Whatever the marks are, they say little about who takes better notes.

The unequal amounts were easy to miss, because the setting looked equal: **both sides returned their five best results**. But a result is not the same size on each side. RAG returns short pieces of a document, while the wiki returns whole pages.

<h3 id="war-story-17-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">17.4 Root Cause</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">"Top 5" limits the number of results, not the amount of text.</strong> The **context budget**, meaning how many tokens the answering model gets to read, was never fixed.

A second difference can sway a result too: if the text shows file names such as `wiki/concepts/...`, the model can tell which side it is reading.

<h3 id="war-story-17-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">17.5 Resolution</h3>

The new test fills the same budget for every system, in the order that its search returned the results:

**second-brain** · `evals/wiki_vs_search/answer.py`

```python
def fill_text(hits: list[Hit], limit: int) -> str:
    parts, seen = [], set()
    room = limit * 4  # the limit in tokens, counted as about 4 characters each
    for hit in hits:
        if hit.text in seen:
            continue
        seen.add(hit.text)
        # File names are left out: they would tell the AI which side it is reading.
        piece = f"[{len(parts) + 1}] {hit.text}\n\n"[:room]  # the last one is cut to fit
        parts.append(piece)
        room -= len(piece)
        if room <= 0:
            break
    return "".join(parts)
```

The number of results no longer matters. **A system with long pages simply fits fewer of them**, which is a real cost of long pages and now counts.

<table>
<thead><tr style="background:#1565c0;color:white"><th style="padding:8px">What is compared</th><th style="padding:8px">Earlier test</th><th style="padding:8px">New test</th></tr></thead>
<tbody>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Text the model reads</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">5 results, any length</td><td style="background:#fff3e0;color:#212121;padding:8px">8,000 tokens for each side</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Extra searches by an AI</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">None</td><td style="background:#fff3e0;color:#212121;padding:8px">The same procedure for both</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Length of the answer</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">Often 100 to 350 words</td><td style="background:#fff3e0;color:#212121;padding:8px">At most 200 words</td></tr>
</tbody>
</table>

**Checked:** automatic tests confirm that the budget is filled but never exceeded (7,900 to 8,000 tokens), that **both sides go through the same search steps**, and that the prompt never names the side. All systems can also run again with 24,000 tokens, to show whether an advantage only comes from fitting more in.

<h3 id="war-story-17-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">17.6 Takeaway</h3>

**Before comparing two ways to search, list everything the answering model receives, and make it equal except for the one thing being tested.** Measure it in tokens, not in number of results.

---

<h2 id="war-story-18" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">18. Check the exam before grading the students</h2>

**id:** SB-17  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** Search Evaluation, AI Eval, Fail-Fast Design  
**technologies:** Python  
**keywords:** design, system design, synthetic data, answer key, test data validation, seeded random, evaluation  
**difficulty:** 7  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-18-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">18.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A test question only measures a skill if it cannot be answered without that skill. That can often be checked by code, before any system takes the test.</strong>

<h3 id="war-story-18-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">18.2 The Problem</h3>

A test was built to show which search is better at connecting facts from many documents. The documents and the answer key were generated by code, so every answer was known. Yet **in 4 of 40 generated test sets, half of the documents were already enough for the full answer** to at least one question.

<h3 id="war-story-18-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">18.3 Context</h3>

The [assistant](#about-project) should answer questions such as "Why are repairs late?", where the evidence is spread over many reports. To test this, code invents a company: first a table of facts, then the reports that mention them, then the questions. The answer key comes from the table.

That seemed safe, because **the answer key was always correct**. But a correct answer does not make a good question.

<h3 id="war-story-18-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">18.4 Root Cause</h3>

The facts are drawn at random from a seed. Sometimes the pattern is so strong that any half of the reports shows it. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">Such a question looks like "connect many documents", but a search that finds only half of them gets full marks.</strong>

Both systems would score well on it, so **a real difference between them would shrink**, and nobody would know why.

<h3 id="war-story-18-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">18.5 Resolution</h3>

Each question now has to prove that it is hard enough. The checker solves it again with only half of its documents, and **rejects the question if the answer stays the same**:

**second-brain** · `evals/wiki_vs_search/check_world.py`

```python
if len(q.documents) > 1:
    half = set(rng.sample(q.documents, len(q.documents) // 2))
    if not facts_change(w, q, half):  # half the evidence, same answer: too easy
        problems.append(f"{q.key} ({q.kind}): half of the documents already give the full answer")
```

An unsound test set is not repaired by hand. The next one is drawn, and **the first sound one is used**:

```python
for n in range(tries):
    w = make_world(seed * 1000 + n, final=final, size=size)
    questions = make_questions(w)
    if not check(w, questions):  # an empty list means: no problem found
        return w, questions
```

This happens **before any system runs**, so the choice cannot favor one of them.

**Checked:** 40 seeds were drawn and examined. 4 test sets were rejected, all for this reason. The checker also looks for a document that gives the summary away, for facts that are missing from the text, and for unrelated documents that mention a defect.

<h3 id="war-story-18-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">18.6 Takeaway</h3>

**Test the test first: remove part of the evidence and see whether the answer changes.** If it does not, the question measures something else.

---

<h2 id="war-story-19" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">19. An alarm for stopping does not hear slowing down</h2>

**id:** SB-18  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** Observability, LLM Wiki  
**technologies:** Python, Tauri, macOS  
**keywords:** background job, progress monitoring, throughput, timer throttling, webview, Tauri, caffeinate, macOS sleep  
**error_signals:** `[Unhandled rejection] Unknown Error: The resource id <n> is invalid.` · `Embedding request failed: error sending request for url`  
**difficulty:** 7  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-19-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">19.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A long job can be in trouble without ever stopping. So watch its pace, and compare it with the pace of a small trial run.</strong>

<h3 id="war-story-19-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">19.2 The Problem</h3>

Forty documents were being turned into a wiki overnight, at an expected pace of about one per minute. **After an hour only about ten were done**, and the progress watch had raised no alarm, because something was still finishing every few minutes.

<h3 id="war-story-19-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">19.3 Context</h3>

The [assistant](#about-project) gets its wiki from a desktop app built with Tauri, which shows its interface in a **webview**, a browser window inside the app. The code that processes the documents runs in that window too.

A small trial with three documents had taken 3 minutes and 21 seconds, or **67 seconds per document**. The watch knew the number of finished documents, but it only asked one question: has nothing changed for eight minutes?

<h3 id="war-story-19-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">19.4 Root Cause</h3>

The screen had turned off one minute after the start. Operating systems and browsers save energy by slowing down windows that nobody can see, and **the timers inside them may then fire only about once a minute**.

The times in the log fit this: while the screen was dark, messages appeared almost exactly one minute apart (12:40:44, 12:41:44), and when the screen came on, four documents were finished in four minutes.

```text
12:40:44 am [vite] (client) [Unhandled rejection] Unknown Error: The resource id 2217474011 is invalid.
12:41:44 am [vite] (client) [Unhandled rejection] Unknown Error: The resource id 3103716051 is invalid.
```

What causes this message itself was not confirmed. It helped here because of its rhythm: **while the screen was off, it came in steps of about a whole minute**. Later, with the window in view, the steps were irregular.

Later the laptop went to sleep as well, which stopped the work almost completely.

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">The job was never stuck, only slow. A check for a standstill could not see that.</strong>

<h3 id="war-story-19-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">19.5 Resolution</h3>

First, the laptop is kept awake for as long as the app is running:

```bash
# -d keeps the screen on, -i and -s prevent sleep, -w ends with the app
caffeinate -dims -w "$APP_PID"
```

That prevents the sleep, but the next slowdown may have another cause. So the watch also needs to check the pace. This function compares the last ten minutes with the small trial:

**second-brain** · progress watch for the wiki build

```python
TRIAL = 67  # seconds per document, measured with three documents

def too_slow(now, window=600, factor=2):
    recent = sum(now - window < t <= now for t in done)  # finish times of the documents
    return recent * TRIAL * factor < window  # less than half the pace of the trial
```

**Checked:** the finish times of that night were played back through both checks.

<table>
<thead><tr style="background:#1565c0;color:white"><th style="padding:8px">Check</th><th style="padding:8px">Question it asks</th><th style="padding:8px">First warning</th></tr></thead>
<tbody>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Standstill</strong></td><td style="background:#ffebee;color:#212121;padding:8px">Has nothing changed for 8 minutes?</td><td style="background:#ffebee;color:#212121;padding:8px">After about 60 minutes</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Pace</strong></td><td style="background:#e8f5e9;color:#212121;padding:8px">Is it less than half as fast as the trial?</td><td style="background:#e8f5e9;color:#212121;padding:8px">After 10 minutes, the earliest possible</td></tr>
</tbody>
</table>

The pace check also noticed when the speed returned. Later it warned again, with the screen on. That time nothing was wrong with the computer: [the documents had simply become more work](#war-story-25). **The alarm says that something changed, not what.**

<h3 id="war-story-19-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">19.6 Takeaway</h3>

**Measure a small run first, and use its pace as the alarm for the long one.** "Still moving" is not the same as "on schedule".

---

<h2 id="war-story-20" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">20. Count what went in before judging what came out</h2>

**id:** SB-19  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** LLM Wiki, Search Evaluation  
**technologies:** Python, Markdown  
**keywords:** LLM wiki, ingestion, data quality, page images, provenance, front matter, source count  
**error_signals:** `yaml.scanner.ScannerError: mapping values are not allowed here`  
**difficulty:** 5  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-20-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">20.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When an AI turns a folder of files into knowledge, first count what it treated as a document. A helper file can quietly become a main source.</strong>

<h3 id="war-story-20-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">20.2 The Problem</h3>

A wiki about fridges had many thin pages, each covering only one brand, and the AI that wrote it seemed to be the reason. But the wiki had been made from seven documents, and **it listed 116 sources: 109 of them were pictures of single pages**.

<h3 id="war-story-20-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">20.3 Context</h3>

The [assistant](#about-project) uses a tool that reads every file in a folder and writes linked wiki pages about it. The fridge manuals had been converted to Markdown, and a picture of each page was kept beside the text, so that a person could check tables and drawings.

For a person, such a picture belongs to its manual. **For the tool, every file in the folder was a source of its own.**

<h3 id="war-story-20-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">20.4 Root Cause</h3>

Each picture was processed alone, without the manual around it. The AI saw one page at a time, so it could hardly write anything that connects several pages.

Every wiki page names its sources in its header, the **front matter**. Counting those shows how far this went:

<table>
<thead><tr style="background:#1565c0;color:white"><th style="padding:8px">Wiki pages</th><th style="padding:8px">Total</th><th style="padding:8px">Based only on pictures</th></tr></thead>
<tbody>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Source pages</strong></td><td style="background:#ffebee;color:#212121;padding:8px">116</td><td style="background:#ffebee;color:#212121;padding:8px">109</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Concept pages</strong></td><td style="background:#ffebee;color:#212121;padding:8px">139</td><td style="background:#ffebee;color:#212121;padding:8px">122</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Entity pages</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">24</td><td style="background:#fff3e0;color:#212121;padding:8px">13</td></tr>
</tbody>
</table>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">Most of the wiki was not about the manuals, but about pictures of them.</strong> Its quality said little about what the tool can do with good documents.

<h3 id="war-story-20-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">20.5 Resolution</h3>

The new test uses text files only. Before any question is asked, code compares what went in with what was built, using the same `sources` line:

**second-brain** · `evals/wiki_vs_search/wiki_app.py`

```python
def unbuilt_documents(project: Path) -> list[str]:
    """Documents without a source page. Anything in this list means the build failed."""
    built: set[str] = set()
    for page in (project / "wiki" / "sources").rglob("*.md"):
        built |= _sources_of(page)  # the files that this page says it is based on
    return sorted(p.name for p in (project / "raw" / "sources").rglob("*.md") if p.name not in built)
```

It guards against the opposite mistake as well: **a document that the build silently skipped**.

The first version of this check raised a false alarm. It read the whole header as YAML, and a title such as `Job 1: Mini` has a colon that makes the header invalid, so good pages looked missing.

```text
yaml.scanner.ScannerError: mapping values are not allowed here
  in "<unicode string>", line 2, column 24:
    title: Report for Job 1: a title with a colon
                           ^
```

It now reads only the `sources` field, and a test with such a title keeps it that way.

**Checked:** in a small trial, three documents went in and all three had a page. A test run stops if the files in the project are not exactly the files of the test.

<h3 id="war-story-20-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">20.6 Takeaway</h3>

**Before blaming the AI for poor output, compare the list of inputs you meant with the list it used.** Counting files takes a minute and can explain a whole class of bad results.

---

<h2 id="war-story-21" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">21. A spending limit must outlive the program</h2>

**id:** SB-20  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** Fail-Fast Design  
**technologies:** Python  
**keywords:** design, system design, LLM API cost, spending limit, token pricing, resumable run, worst-case estimate  
**difficulty:** 4  
**significance:** 7  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-21-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">21.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A spending limit is only real if it is checked before the money is spent, and if it remembers earlier runs.</strong>

<h3 id="war-story-21-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">21.2 The Problem</h3>

A test sends many paid requests to AI models, and it can be stopped and continued later. **A limit kept only in memory would start at zero again after each restart**, so three runs with a limit of 2.50 dollars could cost 7.50.

<h3 id="war-story-21-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">21.3 Context</h3>

It is like a monthly budget that is forgotten every time the wallet is closed.

The tests of the [assistant](#about-project) ask several systems the same questions, and a second model scores each answer. Saved answers are skipped when a run continues. **That makes restarts normal**, which is exactly when a simple counter fails.

<h3 id="war-story-21-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">21.4 Root Cause</h3>

Two things are easy to get wrong:

- **Where the amount is kept.** A variable lives as long as the program, but the bill does not.
- **When the limit is checked.** The price of a call is known only afterwards, because the length of the reply is not known before. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">A check after the call can only report that the limit has been passed.</strong>

<h3 id="war-story-21-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">21.5 Resolution</h3>

The amount is kept in a file beside the answers, and every call must first fit in what is left, **at its highest possible price**:

**second-brain** · `evals/wiki_vs_search/real_ai.py`

```python
def __init__(self, limit: float, file: Path) -> None:
    self.limit, self.file, self.lock = limit, file, threading.Lock()
    # An earlier run may already have spent something.
    self.spent = float(json.loads(file.read_text())["usd"]) if file.exists() else 0.0

def reserve(self, most: float) -> None:
    if self.spent + most > self.limit:  # checked before the call is sent
        raise LimitReached(f"{self.spent:.2f} of {self.limit:.2f} USD spent")

def charge(self, usd: float) -> None:
    with self.lock:
        self.spent += usd  # the real price, from the token counts in the reply
        self.file.write_text(json.dumps({"usd": self.spent}))
```

The highest price comes from the length of the question plus the largest reply that is allowed. That is another reason to **set a maximum for the output tokens**.

This version suits calls that are sent one after another. With parallel calls, the reserved amount would also have to be counted while a call is still open.

**Checked:** a test sets a limit of 0.001 dollars and confirms that **no request leaves the program**. Another opens the file again, as a restarted run would, and finds the amount already spent.

<h3 id="war-story-21-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">21.6 Takeaway</h3>

**Check the worst case before each paid call, and store the running total where a restart cannot erase it.**

---

<h2 id="war-story-22" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">22. A missing certificate is no reason to stop checking</h2>

**id:** SB-21  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** Fail-Fast Design  
**technologies:** Python, macOS  
**keywords:** TLS, certificate authority, CERTIFICATE_VERIFY_FAILED, python.org installer, OpenSSL, urllib, ssl.SSLContext  
**error_signals:** `[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1000)` · `URLError`  
**difficulty:** 4  
**significance:** 6  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-22-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">22.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When a secure connection fails on one computer only, the list of trusted certificates is often missing. Give the program that list; do not switch the check off.</strong>

<h3 id="war-story-22-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">22.2 The Problem</h3>

The first real request to an AI service failed with **`CERTIFICATE_VERIFY_FAILED`**. The same address worked from other programs on the same Mac, so neither the network nor the service was the problem.

```text
URLError [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1000)
```

<h3 id="war-story-22-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">22.3 Context</h3>

Before sending a secret key, a program checks that the server really is who it claims to be. For that it needs a list of certificate authorities that it trusts.

The tests of the [assistant](#about-project) call the service with `urllib` from Python's standard library, which **depends on the list that the Python installation offers**.

<h3 id="war-story-22-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">22.4 Root Cause</h3>

On a Mac, Python from python.org brings its own OpenSSL and does not use the list of the system by itself. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">The list was empty, so no server at all could be trusted.</strong>

Advice found online often suggests turning verification off. That removes the error, but then **the API key could be sent to anyone who answers**.

<h3 id="war-story-22-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">22.5 Resolution</h3>

The program now looks whether the list is empty, and only then loads the one that macOS already has:

**second-brain** · `evals/wiki_vs_search/real_ai.py`

```python
def certificates() -> ssl.SSLContext:
    context = ssl.create_default_context()  # verification stays on
    if not context.cert_store_stats()["x509_ca"] and Path("/etc/ssl/cert.pem").exists():
        context.load_verify_locations("/etc/ssl/cert.pem")
    return context
```

**Checked:** the real requests went through, and a test makes sure that nobody takes the shortcut later:

**second-brain** · `tests/wiki_vs_search/test_real_ai.py`

```python
def test_certificates_are_found_and_checked() -> None:
    context = certificates()
    assert context.cert_store_stats()["x509_ca"] > 0
    assert context.check_hostname and context.verify_mode.name == "CERT_REQUIRED"
```

<h3 id="war-story-22-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">22.6 Takeaway</h3>

**Repair the trust list, never the check.** Then add a test that fails if verification is ever turned off.

---

<h2 id="war-story-23" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">23. Not every build needs its debugging information</h2>

**id:** SB-22  
**creation:** 270102-013000  
**last_updated:** 270102-013000  
**concepts:** Native Libraries  
**technologies:** Rust, Tauri, Cargo  
**keywords:** Rust, Cargo, debug info, dev profile, disk space, build artifacts, Tauri, .git/info/exclude  
**difficulty:** 3  
**significance:** 5  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-23-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">23.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A debug build can be far larger than the program itself, because it stores information for a debugger. If nobody will use one, leave that information out.</strong>

<h3 id="war-story-23-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">23.2 The Problem</h3>

A desktop app had to be compiled on a laptop with little free space. **The compiled files passed 10 GB before the app was finished**, and the build was stopped to keep the disk from filling up.

<h3 id="war-story-23-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">23.3 Context</h3>

The [assistant](#about-project) gets its wiki from a desktop app written in Rust with Tauri. The app was only needed as it is, to be run and not to be changed or debugged.

Its start script uses a normal development build, and Cargo, the build tool of Rust, keeps **debugging information for the program and for every library it uses**.

<h3 id="war-story-23-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">23.4 Root Cause</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">The space went to a feature that this task did not need.</strong> Debugging information links the compiled code to its source lines, and a Tauri app pulls in hundreds of libraries, each with its own share.

<h3 id="war-story-23-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">23.5 Resolution</h3>

Cargo reads settings from the project folder, so one small file was enough:

**llm-wiki** · `src-tauri/.cargo/config.toml` (local only)

```toml
[profile.dev]
debug = false  # no debugging information; the app behaves the same
```

The file is listed in `.git/info/exclude`, which works like `.gitignore` but stays on one computer. **The project itself is unchanged**, so other developers keep their debugging information.

Changing this setting compiles everything once more, so it is best done before the first build.

**Checked:** the full build finished in about four minutes, the app started, and the folder holds 5.9 GB. Messages about a crash will have less detail, which is the price of this choice.

<h3 id="war-story-23-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">23.6 Takeaway</h3>

**Before a large build on a small disk, ask what the result is for.** A build that is only run does not need what a debugger needs.

---

<h2 id="war-story-24" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">24. A fresh copy shows what the build takes for granted</h2>

**id:** SB-23  
**creation:** 270102-013700  
**last_updated:** 270102-013700  
**concepts:** Native Libraries, Fail-Fast Design  
**technologies:** Rust, Tauri, Cargo, Node.js  
**keywords:** Tauri, build.rs, bundled resources, build order, Git-ignored files, fresh clone, npm script  
**error_signals:** `failed to run custom build command for` · `failed to run tauri build script: resource path <path> doesn't exist` · `exit status: 101`  
**difficulty:** 3  
**significance:** 5  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-24-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">24.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A project can build for months on one computer and fail on the next, because a needed file was made by hand once and never stored in Git.</strong>

<h3 id="war-story-24-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">24.2 The Problem</h3>

A desktop app was compiled for the first time on a new computer. After compiling hundreds of libraries, **the build stopped near its end, because a folder did not exist**:

```text
error: failed to run custom build command for `llm-wiki v0.6.12 (<project>/src-tauri)`

Caused by:
  process didn't exit successfully: `.../build_script_build` (exit status: 101)
  --- stderr
  thread 'main' panicked at build.rs:5:35:
  failed to run tauri build script: resource path `../mcp-server/dist` doesn't exist
```

<h3 id="war-story-24-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">24.3 Context</h3>

The [assistant](#about-project) gets its wiki from an app built with Tauri, which joins a Rust program with a web interface. The app also carries a small helper program written for Node.js, and **Tauri checks at build time that every file it should include is there**.

The first lines of the error speak of a "custom build command", which sounds like a problem with Rust. **The useful line is the last one.**

<h3 id="war-story-24-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">24.4 Root Cause</h3>

The folder `mcp-server/dist` holds the compiled helper. Compiled files do not belong in Git, so the project ignores them:

**llm-wiki** · `.gitignore`

```text
dist/
```

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">The folder therefore exists only on computers where someone has already built the helper.</strong> The start scripts did not build it, and nothing said that it was needed.

<h3 id="war-story-24-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">24.5 Resolution</h3>

The helper has its own build command, which must run once before the app is compiled:

```bash
npm --prefix mcp-server ci   # install what the helper needs
npm run mcp:build            # creates mcp-server/dist
```

**Checked:** after these two commands the folder was there, and the missing resource was no longer reported. The steps are now written down with the other instructions for starting the app.

A lasting fix would let the start script build the helper when the folder is missing.

<h3 id="war-story-24-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">24.6 Takeaway</h3>

**When a build fails only on a new computer, compare what it needs with what Git ignores.** A missing generated file is a likely reason, and a build from a fresh copy finds it early.

---

<h2 id="war-story-25" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">25. Count the work, not the files</h2>

**id:** SB-24  
**creation:** 270102-014500  
**last_updated:** 270102-014500  
**concepts:** LLM Wiki, Observability  
**technologies:** TypeScript, Python  
**keywords:** LLM wiki, ingestion speed, page merge, sequential LLM calls, latency, linear regression, correlation, fan-out  
**difficulty:** 6  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-25-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">25.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When tasks look the same but take very different times, count what each one sets in motion. The size of the input may not be what costs the time.</strong>

<h3 id="war-story-25-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">25.2 The Problem</h3>

A wiki was built from forty short documents, all about 200 words long. Yet **one document took 29 seconds and another 258**. The first explanation, that the app was slowed down because its window was hidden, **failed a simple test: with the window in full view, it was still slow**.

<h3 id="war-story-25-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">25.3 Context</h3>

The [assistant](#about-project) uses an app that reads each document and keeps linked wiki pages up to date. A note about a coffee machine gets one page of its own. A repair report also touches the pages of the fridge model, the supplier, the city and the fault.

It is like filing a letter. The letter takes a second, but updating every list that mentions its sender takes much longer.

<h3 id="war-story-25-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">25.4 Root Cause</h3>

When a page already exists, the app asks an AI to merge the old and the new version, and the AI **writes the whole page again**:

**llm-wiki** · `src/lib/ingest.ts`

```typescript
for (const { path: rawRelativePath, content: rawContent } of blocks) {
  // ... for a page that already exists:
  const merged = await mergePageContent(   // waits here before the next page starts
    // ...
    buildPageMerger(llmConfig),            // one AI call that rewrites this page
```

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">So one short document can start up to ten AI calls, and they run one after another.</strong> The more the wiki knows, the more pages a new document touches.

<h3 id="war-story-25-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">25.5 Resolution</h3>

The app keeps a record of the pages that each document wrote. Comparing it with the finish times settled the question:

```python
pages = [r[1] for r in documents]    # wiki pages that each document wrote
seconds = [r[2] for r in documents]  # time until the next one was finished
statistics.correlation(pages, seconds)        # 0.91
statistics.linear_regression(pages, seconds)  # about 22 s per page, plus 15 s
```

<table>
<thead><tr style="background:#1565c0;color:white"><th style="padding:8px">Wiki pages changed</th><th style="padding:8px">Documents</th><th style="padding:8px">Time per document</th></tr></thead>
<tbody>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>1 to 3</strong></td><td style="background:#e8f5e9;color:#212121;padding:8px">7</td><td style="background:#e8f5e9;color:#212121;padding:8px">29 to 77 seconds</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>7 to 10</strong></td><td style="background:#ffebee;color:#212121;padding:8px">12</td><td style="background:#ffebee;color:#212121;padding:8px">135 to 258 seconds</td></tr>
</tbody>
</table>

**Checked:** the numbers come from 19 documents that were processed in one stretch with the screen on.

This changes what to improve. A faster computer or shorter documents would hardly help. **Merging the pages of one document at the same time** is the promising step, because they are separate files. It also corrects the forecast: the time for a large collection must be estimated from pages, not from documents.

<h3 id="war-story-25-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">25.6 Takeaway</h3>

**Before making something faster, find the number that the time really follows.** A few lines of statistics on existing logs can replace a wrong guess.

---

<h2 id="war-story-26" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">26. A summary can be longer than what it summarizes</h2>

**id:** SB-25  
**creation:** 270102-022000  
**last_updated:** 270102-022000  
**concepts:** LLM Wiki, Prompt Engineering, Context Window  
**technologies:** Python  
**keywords:** design, system design, LLM wiki, context budget, token count, prompt design, length instruction, compression ratio, YAML prompt  
**difficulty:** 6  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-26-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">26.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">Knowledge that an AI has compiled is not automatically compact. Measure its length against the sources, because a page that is too long pushes other pages out.</strong>

<h3 id="war-story-26-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">26.2 The Problem</h3>

A wiki was built so that broad questions could be answered from a few well-prepared pages. In a small trial **it scored 40 out of 100 on such questions, while RAG in the original documents scored 88**, with the same amount of text allowed for both.

<h3 id="war-story-26-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">26.3 Context</h3>

The [assistant](#about-project) may read 8,000 tokens per question. The idea of a compiled wiki is that this space is used better: one page about a supplier should replace many single reports.

It is like packing notes for a trip. Notes help only if they are shorter than the books.

<h3 id="war-story-26-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">26.4 Root Cause</h3>

The originals were short, about 200 words each. The wiki page about one of them had about 920 words. A notice about parking spaces grew from 165 words to 970: each fact was told twice, once in the text and once in a table, followed by a list of everything the notice did *not* say.

The app has a setting for the level of detail. Its instructions to the AI describe the length like this:

**llm-wiki** · `src/lib/ingest-detail-prompts.yaml`

```yaml
medium:
  generation_instructions: |
    Expand the source summary page to roughly three to five times the depth of the default (low) summary.
high:
  generation_instructions: |
    Produce a substantially detailed source summary — significantly longer than medium — while staying structured.
```

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">Each level is defined by being longer than another level. None of them looks at how long the document is.</strong> The levels were made for fridge manuals with many thousands of words, where a longer summary saves facts that would otherwise be lost. For a note of 200 words, **"significantly longer" can only be filled with repetition and guesses about what is missing**.

The pages about suppliers, models and faults grew as well, because every new document adds to them. The whole wiki had about 118,000 tokens, **11 times as many as its sources**. One page, about recurring faults, had 9,288 tokens and did not fit into the limit even on its own.

<h3 id="war-story-26-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">26.5 Resolution</h3>

Counting the tokens on both sides showed the problem at once:

```python
raw = [tokens(p.read_text()) for p in (project / "raw/sources").glob("*.md")]
wiki = [tokens(p.read_text()) for p in (project / "wiki").rglob("*.md")]
sum(wiki) / sum(raw)            # above 1: the "summary" is longer than the sources
8000 // statistics.mean(raw)    # how many documents fit into one answer
```

<table>
<thead><tr style="background:#1565c0;color:white"><th style="padding:8px"></th><th style="padding:8px">Original documents</th><th style="padding:8px">Wiki</th></tr></thead>
<tbody>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>All text</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">10,763 tokens</td><td style="background:#fff3e0;color:#212121;padding:8px">About 118,000 tokens</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Average length</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">269 tokens</td><td style="background:#fff3e0;color:#212121;padding:8px">1,571 for a page about one document</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Fits into 8,000 tokens</strong></td><td style="background:#e8f5e9;color:#212121;padding:8px">About 29 of 40 documents</td><td style="background:#e8f5e9;color:#212121;padding:8px">3 to 5 pages</td></tr>
</tbody>
</table>

**Checked:** the lengths were counted on the finished wiki, and the same search was repeated to see which pages reached the answering model. Four broad questions are too few for a verdict on wikis in general, and with so few documents RAG had an easy task. The lesson about length holds regardless.

A better instruction describes **what to keep, not how much to write**: keep every fact once, and never let the page become longer than the document. The level of detail then decides which facts are worth keeping. The ratio of wiki to sources also belongs in every build report, so that a wiki that grows instead of condensing is noticed at once.

<h3 id="war-story-26-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">26.6 Takeaway</h3>

**Tell an AI what to keep, not how long to write, and tie any length to the source.** Then check the ratio: if it is above 1, the build has added words, and it still has to prove that it added knowledge.

---

<h2 id="war-story-27" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">27. A question about the usual case needs a usual case</h2>

**id:** SB-26  
**creation:** 270102-022000  
**last_updated:** 270102-022000  
**concepts:** Search Evaluation, AI Eval  
**technologies:** Python  
**keywords:** synthetic data, answer key, tie, majority, LLM judge, inter-rater agreement, blind rating  
**difficulty:** 6  
**significance:** 7  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-27-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">27.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">If a test asks for the most common cause, make sure that one cause really is the most common. In a tie, the best answer is marked wrong.</strong>

<h3 id="war-story-27-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">27.2 The Problem</h3>

An AI judge compared answers with a generated answer key. A blind check of 40 answers by a second reader agreed with the judge on **only 86% of the facts, below the 90% that had been required**. Most differences came from one kind of question: what is the *usual* reason for late deliveries?

<h3 id="war-story-27-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">27.3 Context</h3>

The test data for the [assistant](#about-project) comes in two sizes. In the large one, a supplier writes about eight letters, and one reason leads clearly. In the small one, made for a cheap trial, **each supplier writes only two letters, with two different reasons**.

<h3 id="war-story-27-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">27.4 Root Cause</h3>

The generator had marked one of the two as the usual reason, because that is how it builds its data. But a reader sees only the letters. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">An answer such as "the documents do not show one usual reason" was correct, and the judge counted it as a contradiction.</strong>

The data checker tested many things, such as whether half of the documents already give the answer. It did not test for a tie.

<h3 id="war-story-27-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">27.5 Resolution</h3>

The fault was found by rating the answers again **without seeing which system wrote them or what the judge had said**:

```python
agree = sum((fact in mine) == (fact in row["found"]) for fact in facts)
# all questions: 116 of 135 (86%)
# without the questions about the usual reason: 56 of 60 (93%)
```

Splitting the differences by question pointed straight to the cause: **the judge was not the main problem, the questions were**. The same rule already existed in the checker for the main defect, which must be clearly more frequent than the second:

**second-brain** · `evals/wiki_vs_search/check_world.py`

```python
counts = Counter(r.cause.name for r in w.reports).most_common(2)
if counts[0][0] != w.main_cause.name or (len(counts) > 1 and counts[0][1] < 1.25 * counts[1][1]):
    problems.append("the main defect is not clearly the most frequent")
```

The reasons for late deliveries need the same rule.

**Checked:** in five large data sets, the usual reason appears five times and the next one at most three times, so the tie only affects the small size.

<h3 id="war-story-27-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">27.6 Takeaway</h3>

**When a judge and a person disagree, sort the differences by question before blaming the judge.** And check small test sets by the same rules as large ones.

---

<h2 id="war-story-28" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">28. A guard against losing text can also guard the clutter</h2>

**id:** SB-27  
**creation:** 270102-030000  
**last_updated:** 270102-030000  
**concepts:** LLM Wiki, RAG, Data Integrity  
**technologies:** TypeScript  
**keywords:** LLM merge, page length, truncation guard, shrink threshold, prompt constraints, context budget  
**difficulty:** 5  
**significance:** 7  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-28-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">28.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A check that rejects shorter text protects against lost facts, but it can also block every useful summary. Say what must survive, and let the length follow.</strong>

<h3 id="war-story-28-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">28.2 The Problem</h3>

An AI-written wiki had grown to **about eleven times the length of its sources**. Shorter writing instructions would only have helped new pages: **a page that had already grown long was protected by the code that updates it**.

<h3 id="war-story-28-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">28.3 Context</h3>

When a new document mentions something the wiki already covers, the [assistant](#about-project)'s wiki app asks a model to merge the new text into the existing page. Models sometimes answer with a lazy summary, so the app had a sensible guard: **a merged page that is much shorter than the longer input is rejected**.

It is like an editor who returns every manuscript that lost pages, including those where only the repetition was cut.

<h3 id="war-story-28-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">28.4 Root Cause</h3>

Two rules pulled in the same direction. The merge prompt said to preserve every claim ("do not drop content"), and the code enforced the length:

**llm-wiki** · `src/lib/page-merge.ts`, before the change

```typescript
const BODY_SHRINK_THRESHOLD = 0.7

const minThreshold = Math.max(oldBodyLen, newBodyLen) * BODY_SHRINK_THRESHOLD
if (llmBodyLen < minThreshold) {
  // rejected, and the longer text is kept
}
```

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">The guard measured length, but what it was meant to protect was facts.</strong> A page of 3,000 words could not be condensed to 700, however good the shorter version was.

<h3 id="war-story-28-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">28.5 Resolution</h3>

Pages now have a maximum length, and **the guard follows that maximum** instead of the longest input:

**llm-wiki** · `src/lib/page-merge.ts`

```typescript
const minThreshold = Math.min(
  Math.max(oldBodyLen, newBodyLen) * BODY_SHRINK_THRESHOLD,
  // About half of the allowed words, at 5 characters each.
  opts.maxBodyWords ? opts.maxBodyWords * 2.5 : Infinity,
)
```

A nearly empty page is still rejected. But a length check cannot see *which* facts are missing, and the first build showed it. **The pages were short, yet two store names and a city were gone, while routine remarks had stayed.** The prompts then named what must survive: names, places, numbers, causes and outcomes.

<table>
<thead><tr style="background:#1565c0;color:white"><th style="padding:8px">Six repair reports</th><th style="padding:8px">Before</th><th style="padding:8px">Short pages</th><th style="padding:8px">Short pages, with a list of what to keep</th></tr></thead>
<tbody>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Words per page</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">about 1,000</td><td style="background:#fff3e0;color:#212121;padding:8px">about 130</td><td style="background:#fff3e0;color:#212121;padding:8px">about 130</td></tr>
<tr><td style="background:#e3f2fd;color:#212121;padding:8px"><strong>Stores and cities missing</strong></td><td style="background:#fff3e0;color:#212121;padding:8px">0</td><td style="background:#fff3e0;color:#212121;padding:8px">3</td><td style="background:#fff3e0;color:#212121;padding:8px">0</td></tr>
</tbody>
</table>

**Checked:** a test condenses a 3,000-word page to 650 words and expects it to be accepted, and expects "Too short." to be rejected. The facts of the six reports were compared with the data they were generated from.

<h3 id="war-story-28-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">28.6 Takeaway</h3>

**When a guard uses length as a stand-in for content, check what it does to a good summary.** Then test the content itself: look for the names and numbers that must still be there.

---

<h2 id="war-story-29" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">29. A preview should show the content, not the label</h2>

**id:** SB-28  
**creation:** 270102-041500  
**last_updated:** 270102-041500  
**concepts:** RAG, Search Evaluation, LLM Wiki  
**technologies:** Python  
**keywords:** LLM reranking, YAML frontmatter, snippet truncation, context budget, evaluation bias  
**difficulty:** 6  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-29-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">29.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When an AI ranks texts by a short preview, check what the preview contains. If it shows metadata, the ranking is close to a guess.</strong>

<h3 id="war-story-29-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">29.2 The Problem</h3>

In a comparison of two ways to search, **the "strong" wiki search scored lower than the simple one**, although it did everything the simple one did and more.

<h3 id="war-story-29-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">29.3 Context</h3>

The strong search of the [assistant](#about-project) splits a question, searches again for what is missing, and then lets a model put the results in order. To save tokens, **the model sees only the first 300 characters of each text**.

<h3 id="war-story-29-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">29.4 Root Cause</h3>

**second-brain** · `evals/wiki_vs_search/search.py`

```python
listing = "\n".join(f"{i}: {r['text'][:300]}" for i, r in enumerate(pool))
```

Original documents start with their content. Wiki pages start with **YAML frontmatter**: type, tags, dates, related pages. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">The same 300 characters showed the content on one side and the label on the other.</strong> The metadata also used up part of the limited text that the answering model could read.

<h3 id="war-story-29-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">29.5 Resolution</h3>

The header is now removed before a page enters the search, and the app's own lists, `index.md` and `log.md`, are left out:

**second-brain** · `evals/wiki_vs_search/wiki_app.py`

```python
return [Hit(p, _body(self.client.read(p))) for p in paths if Path(p).name not in LISTS]
```

**Checked:** with the same wiki, the same big-picture questions and 1,000 tokens of text, the strong wiki search went **from 39 to 63 points out of 100**. This was a small test with 6 such questions, and with 2,000 tokens the score did not change (53 and 52).

<h3 id="war-story-29-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">29.6 Takeaway</h3>

**When a better method scores worse than a simpler one, suspect the plumbing first.** Print what each step really receives, for each side of a comparison.

---

<h2 id="war-story-30" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">30. What matters across documents is invisible in each one</h2>

**id:** SB-29  
**creation:** 270102-041500  
**last_updated:** 270102-041500  
**concepts:** LLM Wiki, Knowledge Compilation, RAG  
**technologies:** TypeScript  
**keywords:** entity extraction, document frequency, ingest pipeline, cross-document synthesis, queue drain  
**difficulty:** 6  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-30-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">30.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">If documents are processed one at a time, a topic that is small in each of them is never noticed. Count across all of them, and only then decide what deserves a page.</strong>

<h3 id="war-story-30-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">30.2 The Problem</h3>

An AI-written wiki was meant to answer broad questions. **One city appeared in six of eight documents, and the wiki had no page about it.** In an earlier build with 40 documents, another city appeared in 20 and had no page either.

<h3 id="war-story-30-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">30.3 Context</h3>

The wiki app reads each document and asks a model which names are "page-worthy". It is like asking twenty witnesses one by one whether the weather was important: each says no, and nobody notices that all of them mentioned the rain.

<h3 id="war-story-30-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">30.4 Root Cause</h3>

The instructions were reasonable for a single document: do not mark passing mentions as page-worthy. In one repair report, the city *is* a passing mention. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">Every single decision was right, and the result was wrong, because no step looked at all documents together.</strong>

<h3 id="war-story-30-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">30.5 Resolution</h3>

Each document page now lists the names it mentions. When the queue is empty, **code counts the names, and the model writes one page for each name found in at least three documents**:

**llm-wiki** · `src/lib/shared-pages.ts`

```typescript
.map(([key, name]) => ({
  name,
  // listed by the model, or found in the text if the list missed it
  pages: read.filter((r) => r.listed.has(key) || mentions(r.body, name)).map((r) => r.page),
}))
.filter((s) => s.pages.length >= min)
```

A page stores how many documents it was made from, so it is written again only when that number changes.

**Checked:** both cities got a page built from all eight of their documents, with the correct total cost. On questions about a city, the wiki then scored 100 each time. Questions that no single name answers, such as "is one problem hiding behind many complaints?", stayed weak.

<h3 id="war-story-30-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">30.6 Takeaway</h3>

**Let code count and let the model write.** And ask of every step in a pipeline: what can it not see?

---

<h2 id="war-story-31" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">31. A search box should accept the way people write</h2>

**id:** SB-30  
**creation:** 270102-041500  
**last_updated:** 270102-041500  
**concepts:** Full-Text Search, Input Handling  
**technologies:** Python, Tantivy  
**keywords:** Tantivy query parser, query syntax, apostrophe, allowlist, denylist  
**difficulty:** 3  
**significance:** 6  
**project_specific:** false  
**source project:** second-brain  
**error_signals:** `ValueError: Syntax Error: body:(Where do stores' beliefs agree or disagree with the evidence?)`

<h3 id="war-story-31-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">31.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When user text goes into a query language, keep what is allowed instead of removing what is known to be dangerous. The list of dangerous signs is rarely complete.</strong>

<h3 id="war-story-31-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">31.2 The Problem</h3>

The keyword search worked in many tests. Then an AI wrote the search "Where do stores' beliefs agree or disagree with the evidence?", and **the search stopped with a syntax error**. An everyday question such as "the customer's fridge" failed in the same way.

<h3 id="war-story-31-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">31.3 Context</h3>

The [assistant](#about-project) uses **Tantivy** for keyword search. It has its own query language, in which quotes, colons and words such as `AND` are commands.

<h3 id="war-story-31-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">31.4 Root Cause</h3>

The code removed a list of special signs, and <strong style="background:#fff3e0;color:#212121;padding:2px 6px">the single quote was not on the list</strong>:

```python
cleaned = text.replace(":", " ")
for ch in '()+[]{}^~"\\':
    cleaned = cleaned.replace(ch, " ")
```

The same lines existed twice, for tickets and for manuals, so both searches had the fault.

<h3 id="war-story-31-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">31.5 Resolution</h3>

One shared function now keeps words, and drops everything else:

**second-brain** · `scripts/retail/retail_brain/lexical_search/query_text.py`

```python
found = re.findall(r"\w+(?:[-./]\w+)*", text)  # SM-A155 stays one word
return " ".join(w.lower() if w in {"AND", "OR", "NOT", "IN"} else w for w in found)
```

**Checked:** nine new tests cover both searches with apostrophes, command words, questions made only of signs, and part numbers.

<h3 id="war-story-31-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">31.6 Takeaway</h3>

**Test a search with real sentences, including their punctuation.** Keywords alone never show this fault.

---

<h2 id="war-story-32" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">32. An answer you cannot read is not a zero</h2>

**id:** SB-31  
**creation:** 270102-060300  
**last_updated:** 270102-060300  
**concepts:** LLM as Judge, Evaluation, Error Handling  
**technologies:** Python  
**keywords:** LLM judge, structured output, JSON validation, silent failure, retry, answer key  
**difficulty:** 5  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-32-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">32.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When an AI grades answers, check that each reply has the expected shape. A reply that is ignored without an error can look exactly like a bad grade.</strong>

<h3 id="war-story-32-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">32.2 The Problem</h3>

A test gave an AI the question "What did the repairs cost in total?" The answer was "$796 in total", the expected fact was "796 dollars in total", and **the score was zero**. Reading all 96 answers by hand showed **10 correct answers that had been marked wrong**.

<h3 id="war-story-32-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">32.3 Context</h3>

The answers of the [assistant](#about-project) are graded by a second model, the **judge**. It receives the expected facts, each with a name such as `core`, and the numbered statements of the answer. It replies with the names of the facts it found.

The first suspicion was that **the judge was unreliable**. Asking it again about the same ten answers, and printing its raw replies, told another story.

<h3 id="war-story-32-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">32.4 Root Cause</h3>

The judge had understood most of the answers. But in some replies, **it listed the numbers of the statements instead of the names of the facts**:

```text
{"facts_found": [1, 4], "contradicting_findings": []}
```

The program kept only the names it knew:

```python
return Judgement({str(k) for k in out.get("facts_found", [])} & known, len(wrong))
```

`1` and `4` are not names of facts, so nothing was left. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">The judge said "correct", and the program recorded "nothing found".</strong> A test even required that unknown names are ignored, so **the fault was protected by a passing test**.

<h3 id="war-story-32-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">32.5 Resolution</h3>

The judge must now give **every fact a 1 or a 0, by its name**. A reply in any other shape is asked again, and after three attempts it is an error:

**second-brain** · `evals/wiki_vs_search/score.py`

```python
verdicts = out.get("facts")
# every fact needs a verdict, so a reply in another shape cannot pass as "nothing found"
if isinstance(verdicts, dict) and set(verdicts) == set(data["facts"]) and set(verdicts.values()) <= {0, 1}:
    ...
    return Judgement({k for k, v in verdicts.items() if v}, len(wrong))
```

**Checked:** new tests cover the reply above and two other wrong shapes. On the same 96 answers, the judge now agrees with the reading by hand in **93 cases instead of 86**. The other three came from a fact that was worded too strictly.

<h3 id="war-story-32-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">32.6 Takeaway</h3>

**Keep "the grade is zero" and "there is no grade" apart.** And when a grader seems unreliable, print its raw reply before replacing it.

---

<h2 id="war-story-33" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">33. A smaller piece can forget what it belongs to</h2>

**id:** SB-32  
**creation:** 270102-070500  
**last_updated:** 270102-104433  
**concepts:** RAG, Chunking, Retrieval  
**technologies:** Python, OpenAI embeddings  
**keywords:** chunk size, chunk context, contextual chunk header, text-embedding-3-small, context budget  
**difficulty:** 5  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-33-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">33.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">Before you make chunks smaller, check that each one still says what it is about. A precise fact without its subject often cannot be used.</strong>

<h3 id="war-story-33-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">33.2 The Problem</h3>

An AI could read only about 550 tokens per question, which is two short repair reports. To fit facts from more reports, they were split into smaller pieces. **Right answers on broad questions fell from 11 to 6 of 27**, and questions about details got worse too.

<h3 id="war-story-33-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">33.3 Context</h3>

The plan looked sensible. Embeddings would pick the most fitting piece of each report, so the [assistant](#about-project) would see six costs instead of two. Each piece even carried a label: the first sentence of its report.

It is like cutting a pile of receipts into strips to save space. You keep every amount, and no longer know which shop it came from.

<h3 id="war-story-33-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">33.4 Root Cause</h3>

The pieces did contain the costs. But the label was often only a job number, and **the product name stood in another sentence**:

```text
Job 6380 service report, completed on 2 April.: ... The total visit cost was 187 dollars.
Job 6380 service report, completed on 2 April. The appliance was a Tundra Mini purchased from ...
```

The question was which model costs more to repair. The embedding search chose the first piece, because it is about money, and skipped the second. <strong style="background:#fff3e0;color:#212121;padding:2px 6px">The model then answered: "The documents do not identify the appliance models."</strong> The search had found the right fact and lost its meaning.

<h3 id="war-story-33-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">33.5 Resolution</h3>

For these documents the experiment was reversed: **a whole report stays one piece**, because it is short and about one case.

**second-brain** · `evals/wiki_vs_search/search.py`

```python
# a report of about 1,200 characters fits into one chunk of 2,000
for i, piece in enumerate(chunk_text_windows(text))
```

**Checked:** with whole reports, the same questions gave 11 right answers instead of 6, and 18 of 18 on details instead of 15. The test used eight short documents, so it says nothing about long manuals. There, smaller pieces are needed, and each should carry its subject, such as the product and the chapter.

<h3 id="war-story-33-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">33.6 Takeaway</h3>

**The right chunk is the smallest text that still makes sense alone**, not the smallest text that holds the fact. Read a few chunks without their document. If you have to ask "whose?", they are too small.

---

<h2 id="war-story-34" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">34. A search finds the best few, but a total needs them all</h2>

**id:** SB-33  
**creation:** 270102-070500  
**last_updated:** 270102-104433  
**concepts:** RAG, LLM Wiki, Evaluation  
**technologies:** Python, OpenAI models, LLM Wiki  
**keywords:** RAG, top-k retrieval, context budget, aggregation query, entity page, held-out test set, bootstrap confidence interval  
**difficulty:** 6  
**significance:** 10  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-34-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">34.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A search picks the documents that fit best. A question about totals or the usual case often needs every document, so the picking itself can make the answer wrong.</strong>

<h3 id="war-story-34-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">34.2 The Problem</h3>

Asked which store had sold the fridges with the highest repair costs, RAG named the wrong store in every try. It had read two or three repair reports and **compared single visits instead of totals**. Nothing in the answer showed that reports were missing.

<h3 id="war-story-34-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">34.3 Context</h3>

The [assistant](#about-project) can answer in two ways. RAG looks up original documents when the question arrives. An **LLM wiki** is written beforehand: an AI reads all documents and keeps one page per store, model and supplier.

It is like asking which shop you spent the most in. Three receipts from your pocket will not tell you, even if they are the right kind of receipt. A household book will.

<h3 id="war-story-34-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">34.4 Root Cause</h3>

The search worked as designed. All six repair reports fitted the question equally well, and only about two fitted into the 550 tokens that the model could read. **No better ranking can solve this, because no report is less relevant than the others.**

| | Visits it saw | Answer |
|---|---|---|
| RAG | 183 and 212 dollars, one per store | Mill Lane, wrong |
| Wiki page of the store | 177 + 183 + 211 = 571 dollars | Bridge Street, right |

<h3 id="war-story-34-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">34.5 Resolution</h3>

**The adding up moved to the time when documents come in.** Code finds every document that mentions a name, and a model writes one page from all of them. The instruction asks for totals in the first paragraph:

**llm-wiki** · `src/lib/shared-pages.ts`

```typescript
"- First paragraph, at most 80 words: what it is, the main problems with their causes and in how many documents, " +
"how things ended, and all totals with their number of cases. " +
// a search result may be cut off, so the start has to be enough
"Often only this paragraph is read, so it must answer the main questions alone."
```

**Checked with two sets of eight documents that had not been used for tuning**, and with software that was not changed in between:

| Broad questions, average score | RAG | Wiki |
|---|---|---|
| Similar repair reports that must be added up | 35 | **74** |
| Mixed documents, each about its own subject | 63 | 68 |

In the first set the lead was 39 points, with a 95% range of 19 to 59 over ten questions. **In the second set the two were practically equal**, because there the words of a question lead straight to the right two documents. Both answered all questions about a single report.

<h3 id="war-story-34-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">34.6 Takeaway</h3>

**Ask first whether a question needs the best documents or all of them.** For the best ones, search is simple and good. For totals, comparisons and "what usually happens", prepare the answer while the documents come in.

---

<h2 id="war-story-35" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">35. To compare things, you have to see them side by side</h2>

**id:** SB-34  
**creation:** 270102-070500  
**last_updated:** 270102-104433  
**concepts:** LLM Wiki, Context Window, Retrieval  
**technologies:** Python, LLM Wiki  
**keywords:** context budget, context packing, lead paragraph, entity page, progressive disclosure, top-k retrieval  
**difficulty:** 5  
**significance:** 8  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-35-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">35.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When space is short, the beginnings of several pages can be worth more than one complete page. That only works if each page begins with what matters.</strong>

<h3 id="war-story-35-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">35.2 The Problem</h3>

"Could another supplier deliver the same part faster?" An AI-written wiki had a page about each supplier. **Still, the answer was wrong in every try**, because the model never got to read the pages of both suppliers.

<h3 id="war-story-35-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">35.3 Context</h3>

The [assistant](#about-project) gives the model a fixed **context budget**, in this test 550 tokens. Pages were added in the order of the search until the budget was used up. A page about a supplier has up to 700 words, so **one or two pages took everything**.

It is like choosing between two flats when the agent reads you the full contract of the first one and then has to leave.

<h3 id="war-story-35-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">35.4 Root Cause</h3>

The program filled the space page by page. That is right for a question about one thing, and wrong for a comparison:

**second-brain** · `evals/wiki_vs_search/answer.py`

```python
piece = f"[{len(parts) + 1}] {hit.text}\n\n"[:room]  # the whole page, or as much of it as fits
room -= len(piece)
if room <= 0:
    break  # the other supplier is never read
```

Better first paragraphs alone did not help. The average even fell, from 72 to 62, because the complete pages behind them still pushed each other out.

<h3 id="war-story-35-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">35.5 Resolution</h3>

**The space is now filled in two rounds.** Of the first five pages, those that combine several documents show only title and first paragraph. Their details follow if there is room:

```python
if place < pages and hit.documents > 1 and len(blocks) > 2:
    first.append(Hit(hit.key, "\n\n".join(blocks[:2])))  # title and first paragraph
    rest.append(Hit(hit.key, f"{blocks[0]}, details\n\n" + "\n\n".join(blocks[2:])))
```

**Checked** on the same wiki, three tries per question: the question about the suppliers went **from 0 to 100**, and the main fact of broad questions was right in 25 of 30 answers instead of 19.

It also had a price. One question fell from 100 to 28, because its page began with costs and **did not mention the causes**. After the writing rule asked for causes too, it was back at 100. Packing and writing have to be designed together.

<h3 id="war-story-35-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">35.6 Takeaway</h3>

**Decide what must be seen together before you decide what is shown in full.** Then write every page so that its first paragraph can stand alone.

---

<h2 id="war-story-36" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">36. A part that looks complete is easily taken for the whole</h2>

**id:** SB-35  
**creation:** 270102-070500  
**last_updated:** 270102-104433  
**concepts:** LLM Wiki, Retrieval, Reranking  
**technologies:** Python, TypeScript, LLM Wiki  
**keywords:** listwise LLM reranking, candidate preview, corpus overview page, document coverage, aggregation query, context budget  
**difficulty:** 7  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-36-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">36.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When several texts could answer a question, say how much each one covers. Otherwise a good answer about one part can be taken for the answer about everything.</strong>

<h3 id="war-story-36-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">36.2 The Problem</h3>

"How often did a repair fail, so that the customer came back?" Every system answered: **"0 of 5 repairs"**. It sounded exact and even gave its base. But there were six repairs, and the sixth had failed.

<h3 id="war-story-36-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">36.3 Context</h3>

The [assistant](#about-project) searches an AI-written wiki with pages about stores, suppliers and fridge models. An AI orders the search results, and the best ones are read.

Five of the six repairs concerned one model, so its page was full of repairs and looked like the best match. **Everything on that page was true.** It just was not about the whole company. It is like asking how the school did and getting the results of one class.

<h3 id="war-story-36-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">36.4 Root Cause</h3>

There were two causes, one behind the other.

**First, the page about everything was empty.** The wiki app creates an overview page as a template. The prompt tells the AI not to write it, because "the application maintains" it. The application only maintained the index, so nobody wrote it.

**Second, filling it changed nothing.** The new overview said in its first paragraph that one complaint had returned, and the answer was still "0 of 5". The AI that orders the results sees only a short preview of each page, and **nothing in the preview said that this page covers all documents**.

<h3 id="war-story-36-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">36.5 Resolution</h3>

The app now writes the overview from all documents when its queue is empty. And the search **states the coverage** and says when it matters:

**second-brain** · `evals/wiki_vs_search/search.py`

```python
WHOLE = (
    "One text covers all documents. If the question names nothing in particular, it comes first, "
    "because a text about one thing would pass off a part as the whole.\n"
)

def note(key: str) -> str:
    if key not in many:
        return ""
    return f"(covers ALL {many[key]} documents) " if key in whole else f"(combines {many[key]} documents) "
```

**Checked** on the same wiki and questions, three tries each:

| | No overview | Overview | Overview, coverage stated |
|---|---|---|---|
| "How often did a repair fail?" | 0 | 0 | **78** |
| Main fact of ten broad questions, of 30 | 24 | 23 | **29** |

The overview also takes space: three of the other questions lost 6 to 20 points.

<h3 id="war-story-36-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">36.6 Takeaway</h3>

**An exact number can hide a wrong base.** When an answer says "0 of 5", ask: five of how many? And when a program chooses between texts, tell it not only what each text is about, but how much it covers.

---

<h2 id="war-story-37" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">37. A mistake in a summary is copied, not corrected</h2>

**id:** SB-36  
**creation:** 270102-070500  
**last_updated:** 270102-104433  
**concepts:** LLM Wiki, Knowledge Compilation, Data Quality  
**technologies:** TypeScript, LLM Wiki  
**keywords:** pronoun resolution, hallucination, error propagation, derived data, provenance, ingest prompt  
**difficulty:** 7  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-37-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">37.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When one summary is built from another, a wrong guess at the start can look better confirmed with every copy. Check the first summary against the original, not the pages against each other.</strong>

<h3 id="war-story-37-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">37.2 The Problem</h3>

A report said: "He asked for 95 euros. The guests were quite annoyed." The AI-written wiki said: **"The guests paid 95 euros for the repair."** Nobody had written that. It was the plumber who asked, and the report does not name the payer.

<h3 id="war-story-37-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">37.3 Context</h3>

The [assistant](#about-project) has a wiki that an AI writes in layers. Each document gets a page. From these pages it then writes pages about houses, companies and people, and an overview of everything.

It is like a rumour: by the time you have heard it from five people, it sounds certain, although all five heard it from the same one.

<h3 id="war-story-37-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">37.4 Root Cause</h3>

The model had filled a gap with a plausible guess. In a second report, "They charged 180 euros" became "The guests were charged €180".

**Two wrong sentences on two document pages ended up on seven pages**, including the overview. The later steps never see the original, so they could not notice. One result was that the 180 euros no longer counted as a repair of that house, and the question about the most expensive house was answered wrongly every time.

<h3 id="war-story-37-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">37.5 Resolution</h3>

The instruction that every writing step shares now forbids filling such gaps:

**llm-wiki** · `src/lib/page-length.ts`

```typescript
"Report what the source says, and who says it. ... " +
// a missing actor stays missing
"Say who paid, received or did something only as the source says it: " +
"if it names nobody, or a pronoun is unclear, never fill in a person."
```

**Checked** by building the wiki again from the same eight documents: pages that name the guests as payer fell **from seven to one**, and the sentence about the 95 euros was gone.

It was not a complete cure. Several pages still said "refunded €120 of the €180 charge", which mixes up two payments, and the scores did not improve. **An instruction makes such errors rarer. Only a comparison with the original can find the rest.**

So a second step now compares the new pages with their document before anything is built on them. The model may only name a wrong sentence and its correction. The code replaces exactly that sentence, so a doubtful reply cannot damage the rest of the page:

**llm-wiki** · `src/lib/source-check.ts`

```typescript
fixes = readFixes(await ask(PROMPT, `## Original\n\n${source}\n\n${listing}`))
// only sentences that really stand on the page are replaced
const fixed = fixes.reduce((text, { wrong, right }) => text.split(wrong).join(right), body)
```

**Checked** again with the same documents: no page named the guests as payer, and the question about the most expensive house scored 83, where the version with only the instruction had scored 17. The check also found the same kind of mistake in a wiki about quite different documents.

<h3 id="war-story-37-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">37.6 Takeaway</h3>

**Several pages that agree are not several sources.** Ask where each of them got the statement. If they all go back to one summary, it has been confirmed exactly once, or not at all.

---

<h2 id="war-story-38" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">38. Before you call it chance, compare the good run with the bad one</h2>

**id:** SB-37  
**creation:** 270102-104433  
**last_updated:** 270102-104433  
**concepts:** LLM Wiki, Evaluation, Reproducibility  
**technologies:** Python, LLM Wiki  
**keywords:** run-to-run variance, bootstrap confidence interval, non-deterministic LLM output, root cause analysis, repeated builds  
**difficulty:** 6  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-38-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">38.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When an AI system gives different results from run to run, averaging hides the difference. Reading one good run beside one bad run often shows that part of the "chance" is a fault that can be fixed.</strong>

<h3 id="war-story-38-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">38.2 The Problem</h3>

The same AI built a wiki three times from the same eight reports. Asked **"Which tradespeople did we pay the most?"**, the first wiki scored **100**, the second **8** and the third **100**. Nothing had changed between the builds.

<h3 id="war-story-38-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">38.3 Context</h3>

The [assistant](#about-project) answers broad questions from a wiki that an AI writes. Language models do not produce the same text twice, so some variation was expected. Until then every test had used **a single build**, and the confidence range covered only the choice of questions.

It is like judging a recipe by one cake. If the next one fails, the easy answer is "baking is unpredictable". The useful question is what was different in the bowl.

<h3 id="war-story-38-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">38.4 Root Cause</h3>

The reports say that one roofing company charged 220 euros in May and 180 euros in June. The good build added them up to 400. The bad build wrote: **"one €220 Roofline charge, one €180 guest charge"**. The model had guessed who the 180 euros belonged to, the company's total shrank to 220, and **a different company came first**.

Counting the pages with this guess made the pattern visible:

<table><tr><th style="background:#1565c0;color:#ffffff">Build</th><th style="background:#1565c0;color:#ffffff">Pages that say guests paid or were charged</th><th style="background:#1565c0;color:#ffffff">Most expensive house</th><th style="background:#1565c0;color:#ffffff">Best-paid company</th></tr><tr><td style="background:#e3f2fd;color:#212121">1</td><td style="background:#ffebee;color:#212121">8</td><td style="background:#ffebee;color:#212121">0</td><td style="background:#e8f5e9;color:#212121">100</td></tr><tr><td style="background:#e3f2fd;color:#212121">2</td><td style="background:#fff3e0;color:#212121">4</td><td style="background:#ffebee;color:#212121">17</td><td style="background:#ffebee;color:#212121">8</td></tr><tr><td style="background:#e3f2fd;color:#212121">3</td><td style="background:#e8f5e9;color:#212121">0</td><td style="background:#e8f5e9;color:#212121">67</td><td style="background:#e8f5e9;color:#212121">100</td></tr></table>

The first build had the guess too and still got the company right, so the fault did not explain everything. But it explained the wrong answers: **all three gave the company 220 euros** instead of 400.

<h3 id="war-story-38-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">38.5 Resolution</h3>

Two things changed. First, the confidence range now draws **builds as well as questions** at random, so that it contains both kinds of chance:

**second-brain** · test script for repeated builds, shortened

```python
for _ in range(5000):
    builds = [random.choice(all_builds) for _ in all_builds]  # the second kind of chance
    chosen = [random.choice(questions) for _ in questions]
    leads.append(mean(mean(b[q] for b in builds) - rag[q] for q in chosen))
```

Second, the fault itself was treated as a fault: new pages are now compared with their original before they are written (see [story 37](#war-story-37)).

**Checked** with nine builds, three for each of three document sets: the averages moved by only 5 to 9 points, and 3 of 24 questions moved by 50 or more. After the fix, a new wiki from the same reports had no such guess on any page, and the two questions scored 83 and 100.

<h3 id="war-story-38-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">38.6 Takeaway</h3>

**Repeat a run to learn how large the variation is, then read two runs to learn what it is made of.** An average of many runs makes the number steadier. It does not make the system better.

---

<h2 id="war-story-39" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">39. A good answer on page two is worthless if only page one is judged</h2>

**id:** SB-38  
**creation:** 270102-104433  
**last_updated:** 270102-104433  
**concepts:** Retrieval, Reranking, LLM Wiki  
**technologies:** Python, OpenAI API  
**keywords:** listwise reranking, truncated preview, passage retrieval, context budget, recall  
**difficulty:** 5  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-39-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">39.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">When an AI ranks long texts by their opening lines, it cannot see what stands further down. Show it the passage that fits the question, and it can often pick a text that it would otherwise pass over.</strong>

<h3 id="war-story-39-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">39.2 The Problem</h3>

**"What did the generator cost us altogether?"** The right total, 1,800 euros, stood in the AI-written wiki, on the page about the stage that the generator had supplied. The assistant answered **1,540 euros** twice, which left out the fuel, and **1,200 euros** once, which was only the rent. It never read the page with the right total.

<h3 id="war-story-39-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">39.3 Context</h3>

The [assistant](#about-project) searches in two steps. A fast search collects about 20 candidates, and then an AI model puts them in order. Only the first few fit into the **context budget**, the amount of text the answering model may read.

To keep the second step cheap, the model saw only **the first 300 characters** of each candidate. That is like choosing a book by its first paragraph: fine for what the book is about, useless for what stands in chapter seven.

<h3 id="war-story-39-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">39.4 Root Cause</h3>

The opening lines of the page about the stage mention that a generator stopped. **The money comes only after that, just beyond the 300 characters.** Invoices and the page about the generator look like better matches from their first lines, so they were ranked higher, but they lacked the fuel.

So **the ranking step passed over the answer**, because its preview did not contain it. Details suffer most: a life jacket or a hedge is rarely in the opening lines of a page about a house.

<h3 id="war-story-39-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">39.5 Resolution</h3>

The preview now has two parts: the start, which says what the text is about, and the passage further down that shares most words with the question:

**second-brain** · `evals/wiki_vs_search/search.py`

```python
def preview(question: str, text: str) -> str:
    start, rest = text[:PREVIEW], text[PREVIEW:]
    wanted = _words(question) - _words(start)   # what the start does not answer yet
    pieces = [p.strip() for p in re.split(r"(?<=[.!?|])\s+|\n+", rest) if p.strip()]
    windows = [" ".join(pieces[i : i + 2])[:PASSAGE] for i in range(len(pieces))]
    best = max(windows, key=lambda w: len(wanted & _words(w)), default="")
    return f"{start} [...] {best}" if wanted & _words(best) else start
```

No extra AI call is needed, because counting shared words is enough to choose the passage.

**Checked** by asking the same three wikis with both previews:

<table><tr><th style="background:#1565c0;color:#ffffff"></th><th style="background:#1565c0;color:#ffffff">Start only</th><th style="background:#1565c0;color:#ffffff">Start and passage</th></tr><tr><td style="background:#e3f2fd;color:#212121">Cost of the generator</td><td style="background:#ffebee;color:#212121">0</td><td style="background:#e8f5e9;color:#212121">100</td></tr><tr><td style="background:#e3f2fd;color:#212121">Average of 24 broad questions</td><td style="background:#fff3e0;color:#212121">83</td><td style="background:#e8f5e9;color:#212121"><strong>90</strong></td></tr><tr><td style="background:#e3f2fd;color:#212121">Details about the holiday houses, of 12</td><td style="background:#ffebee;color:#212121">6</td><td style="background:#e8f5e9;color:#212121"><strong>10</strong></td></tr></table>

The average alone could still be partly chance, but the generator question failed in all three tries before and succeeded in all three after.

<h3 id="war-story-39-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">39.6 Takeaway</h3>

**When a search misses something you know is there, check every step that shortens the text.** A preview, a summary or a cut-off is a decision about what the next step can never find.

---

<h2 id="war-story-40" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">40. A long summary needs a search of its own</h2>

**id:** SB-39  
**creation:** 270102-132756  
**last_updated:** 270102-132756  
**concepts:** Retrieval, RAG, LLM Wiki  
**technologies:** Python, OpenAI API  
**keywords:** chunking, passage retrieval, context budget, long documents, hybrid search  
**difficulty:** 5  
**significance:** 9  
**project_specific:** false  
**source project:** second-brain

<h3 id="war-story-40-sec-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">40.1 Key Insight</h3>

<strong style="background:#fff3e0;color:#212121;padding:2px 6px">A summary of a long document can itself become too long to read in one go. Then it should be searched in chunks, just like the document it came from, or facts that it holds may never reach the answer.</strong>

<h3 id="war-story-40-sec-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">40.2 The Problem</h3>

The assistant was asked about the manuals of three refrigerators, for example **which one needs the strongest water pressure**. With plain RAG over the manuals, it scored **81**. With the AI-written wiki about the same manuals, it scored **49**, and sometimes said that a value was "not documented".

<h3 id="war-story-40-sec-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">40.3 Context</h3>

On short reports, the wiki had been ahead. So the first suspicion was that **summarizing 20,000 words had thrown the details away**.

But most of the missing values were there. The water pressure of all three refrigerators stood in the wiki, and so did KitchenAid's ten years of warranty on the cooling system, in line 506 of a page. It is like a good book without an index: the answer is inside, and the reader gives up in the second chapter.

<h3 id="war-story-40-sec-4" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">40.4 Root Cause</h3>

The two sides of the [assistant](#about-project) were read differently. The manuals were cut into **chunks of about 2,000 characters**, and only the best ones were used. **The wiki was read as whole pages, from the top, until the context budget was full.**

With reports of one page, that had never mattered. The wiki page about one manual, however, had grown to **4,694 words**, more than the whole budget. **Everything in its lower half was invisible**, however well it fitted the question.

<h3 id="war-story-40-sec-5" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">40.5 Resolution</h3>

The wiki pages now go through the same steps as the documents. Each chunk also starts with the name of its page, because a passage about water pressure often does not say whose it is:

**second-brain** · `evals/wiki_vs_search/search.py`

```python
self.rows = [
    # without the name, a chunk of one manual looks like a chunk of any other
    {"chunk_id": f"{key}#{i}", "text": f"From: {key.replace('-', ' ')}\n\n{piece}" if named else piece}
    for key, text in documents.items()   # manuals or wiki pages, treated alike
    for i, piece in enumerate(chunk_text_windows(text))
]
```

**Checked** with the same wiki, the same ten questions and the same budget, three times each:

<table><tr><th style="background:#1565c0;color:#ffffff"></th><th style="background:#1565c0;color:#ffffff">RAG on the manuals</th><th style="background:#1565c0;color:#ffffff">Wiki, whole pages</th><th style="background:#1565c0;color:#ffffff">Wiki in chunks</th></tr><tr><td style="background:#e3f2fd;color:#212121">Questions across several documents</td><td style="background:#fff3e0;color:#212121">83</td><td style="background:#ffebee;color:#212121">60</td><td style="background:#e8f5e9;color:#212121"><strong>92</strong></td></tr><tr><td style="background:#e3f2fd;color:#212121">Details, right of 12</td><td style="background:#fff3e0;color:#212121">11</td><td style="background:#ffebee;color:#212121">9</td><td style="background:#e8f5e9;color:#212121"><strong>12</strong></td></tr><tr><td style="background:#e3f2fd;color:#212121">Wrong statements</td><td style="background:#fff3e0;color:#212121">0</td><td style="background:#ffebee;color:#212121">12</td><td style="background:#e8f5e9;color:#212121">0</td></tr></table>

Nothing in the wiki was rewritten. Ten questions are too few to call the wiki better than RAG, but enough to show that **the wiki had not been the weak part; the way it was read was**.

<h3 id="war-story-40-sec-6" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">40.6 Takeaway</h3>

**When a knowledge base gives a poor answer, first look whether the fact is in it.** If it is, improving the content will not help: the fault lies between the page and the reader.

---

<h2 id="about-project" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">About the project</h2>

**second-brain** is a system for a fridge retailer's after-sales team, with the goal of a Second Brain and an AI chief of staff for the company. It works with **past repair tickets** and **fridge manuals**, and has two kinds of search:

- **Wiki search:** an AI model reads the documents first and writes a linked wiki. This is meant for big-picture questions.
- **RAG:** the original documents are searched by meaning and by keyword, and the two lists are merged. This is meant for specific questions.

An AI model writes the answer from what was found. In tests, a second AI model, **the judge**, compares it with an answer key.
