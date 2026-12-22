<h1 id="a1p3-title" style="color:#0d47a1;font-size:1.5em;font-weight:700;border-bottom:2px solid #90caf9;padding-bottom:0.25em;margin-top:0">Refactor plan — A1 LLM Wiki through HG-P3 (one-shot qimpltdd)</h1>

**Plan role:** **minor** (child).  
**Parent (only):** [`REFACTOR_PLAN_MAIN_1_FURTHER_ENHANCEMENT_GPT.md`](./REFACTOR_PLAN_MAIN_1_FURTHER_ENHANCEMENT_GPT.md) — Phase **3** (§12), exit **HG-P3**.  
**Execute:** **`qimpltdd docs_manual_gen/ref_plan/new/REFACTOR_A1_WIKI_HG_P3.md`** → **`aciubtdd`** same path until every checkbox **`[X]`** and **HG-P3** exit recorded. **Do not** stop for grill unless a true external blocker (missing API keys for optional operator benchmark — record skip in analysis doc and still close code phases).  
**Status:** **ready** — P3.1 done; P3.2–P3.6 + analysis are this plan’s scope.  
**last_aligned:** 2026-11-11 — adopted manual-grounded TYPE_C_C20 gold; A3 arm is manual hybrid RAG.

**D6 suites (this plan):** `TYPE_C_C20` (**C20-insight-orientation**) primary · `TYPE_A_M90` smoke only · A3 arm = **`MANUAL_B_RAW_PG_HYBRID`** (manual chunk RAG, not TYPE_B_B20 ticket rows).

<h2 id="a1p3-outline" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">Document outline</h2>

1. [Prerequisites](#a1p3-pre) — gates and what is already shipped.
2. [Pre-answered grill (G1–G4)](#a1p3-grill) — no user ping unless blocker.
3. [Decisions](#a1p3-decisions) — locked for this run.
4. [North-star exit](#a1p3-exit) — HG-P3 numeric bars.
5. [P3.2 — Audit metrics + doc](#a1p3-p32) — registry summaries.
6. [P3.3 — Wiki evidence modes](#a1p3-p33) — harness YAML + helper.
7. [P3.4 — TYPE_C_C20 suite + dual runners](#a1p3-p34) — fixture, CLI, judged arms.
8. [P3.5 — Uncertainty labels](#a1p3-p35) — audit → answer prompt.
9. [P3.6 — Analysis + operator benchmark](#a1p3-p36) — artifact + optional live run.
10. [TDD bar](#a1p3-tdd) — strict-TDD / smoke-after-delete per phase.
11. [Operator runbook](#a1p3-operator) — commands, env, paths.
12. [Execution checklist](#a1p3-checklist) — tick after each exit.
13. [Appendix — adopted TYPE_C_C20 questions](#a1p3-c20-stems) — suite JSON is the question and gold source.
14. [Related](#a1p3-related).

---

<h2 id="a1p3-pre" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Prerequisites</h2>

| Gate | State |
|------|--------|
| **HG-P1** | Closed — verifier + run profiles |
| **HG-P2** | Closed — **`b20-evo18-d7-v3-20261028`** (**R30**) |
| **P3.1** | **Done** — `wiki_audit.py`, `test_wiki_audit.py`, `claims.jsonl` |
| **Wiki corpus** | Lane **B** `brain/retail-md` (**R10**) |
| **R6** | No `nu_llm_wiki` ranking / compile edits in this plan |

**Out of scope (do not implement here):** Phase **4** COS, Lane **D** wiki promotion, ticket→wiki KCS, live LLM claim extractor batch (stub stays default in CI).

---

<h2 id="a1p3-grill" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Pre-answered grill (G1–G4)</h2>

| ID | Choice | Rationale |
|----|--------|-----------|
| **G1** | **Primary benchmark** = wiki vs **bundled M4** on **`TYPE_C_C20`** (same 20 prompts) | **R31** — prove A1 home for insight, not TYPE_A_M90 lift |
| **G2** | **TYPE_A_M90** wiki = **regression smoke only** (Lane B, `full` wiki mode) | Historical wiki weak on single-fact; no HG-P3 promotion on M90 |
| **G3** | **Superseded 2026-11-11:** gold is the adopted suite JSON (manual-cited answers). CI loads that file. No stub gold and no `GOLD_MARK` auto-pass. | Operator supplied `TYPE_C_C20-insight-orientation.json`; `human_verified` stays false until a person signs the rows |
| **G4** | **Wiki wins HG-P3** when **judge pass rate wiki > bundled** on TYPE_C_C20 full run (same judge model); tie → wiki must **not** lose by more than 0 on hard tier | Primary product narrative |

---

<h2 id="a1p3-decisions" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Decisions</h2>

| ID | Decision |
|----|----------|
| **A1-D1** | Fixture path **`tests/retail_multi_profiles/data/retail-cos-insight-test-suite.json`**, schema **`cos_insight_qa.v1`**, `eval_suite_id` **`TYPE_C_C20`**, `eval_suite_long_name` **`C20-insight-orientation`**. |
| **A1-D2** | Loader **`load_cos_insight_suite.py`** mirrors bundled suite validation pattern. |
| **A1-D3** | Runner CLI **`run_cos_insight_qa.py`** (module `tests/retail_multi_profiles/run_cos_insight_qa.py`); ops dir **`ops/runs/retail-cos-insight/<run_id>/`**. |
| **A1-D4** | Wiki arm: `--retrieval-mode llm_wiki --lanes B` + answer prompt prefix **`[provisional insight]`** when `provisional_label: true` in run-config. |
| **A1-D5** | **A3 bundled arm** = manual hybrid RAG on Lane B via **`retrieve_bundled_manual`**, profile **`cos_insight_bundled_profile_id`** default **`MANUAL_B_RAW_PG_HYBRID`**. Same insight answer prompt and same judge as A1. Ticket-mode **`bundled_runner`** stays on TYPE_B_B20 only. |
| **A1-D6** | Judge: **`score_insight_judged`** (gold + rubric, Gemini from run-config). Pytest injects `llm_generate`. The `GOLD_MARK` short-circuit is removed. |
| **A1-D7** | **`wiki_evidence.py`**: `filter_wiki_hits(mode)` with `full` \| `sources_only` \| `sources_rerank`; fold logic from **`sources_only_replay.source_only_hits`**. |
| **A1-D8** | Audit summary CLI subcommand or flag on **`wiki_audit.py --summarize`** → stdout JSON + optional write **`summary.json`** beside registry. |
| **A1-D9** | TYPE_A_M90 smoke: **`--smoke`** on existing harness **`llm_wiki`**, Lane B, record answerable/60; bar **≥ 7/60** (no catastrophic vs **9/60** historical). |
| **A1-D10** | Negative check TYPE_B_B20 on wiki: **optional** analysis subsection only — not a gate. |

---

<h2 id="a1p3-exit" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. North-star exit (HG-P3)</h2>

**Code + CI (required before `[X]` on P3.6):**

1. `./scripts/verify.sh` green.
2. All rows in [§10 TDD](#a1p3-tdd) green gates pass.
3. `pytest tests/retail_multi_profiles/test_wiki_audit.py tests/retail_multi_profiles/test_wiki_evidence.py tests/retail_multi_profiles/test_cos_insight_suite.py -q` green.

**Product exit (record in `TEST_ANALYSIS_A1_LLM_WIKI.md`; operator run when `OPENAI_API_KEY` + `GEMINI_API_KEY` + `LLM_WIKI_*` present):**

| Metric | Bar |
|--------|-----|
| **TYPE_C_C20** judge pass **wiki** vs **bundled** | Wiki **strictly greater** pass count on full 20 (same run day) |
| **TYPE_A_M90** wiki smoke answerable | **≥ 7/60** on Lane B `full` |
| **Audit sample** | On **HG-WIKI-AUDIT** sample (≥10 pages): **contradicted+unsupported** claim rate **≤** pre-audit baseline doc in analysis |
| **Lane D** | Not evaluated |

If **API keys** missing: analysis doc states **CI-only exit**; HG-P3 **code** still closes; **product** row marked **pending operator**.  
If keys present but **LLM Wiki HTTP** unreachable (`127.0.0.1:19828` default): same **pending operator** for wiki arm / TYPE_C_C20 live run; bundled arm may still run when Postgres is up.

---

<h2 id="a1p3-p32" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. P3.2 — Audit metrics + doc</h2>

- [ ] **`wiki_audit.py`**: add **`--summarize`** — counts by `status`, by SKU, by path prefix (`wiki/sources/` vs other).
- [ ] Unit test: fixture registry → expected summary JSON shape.
- [ ] **`tests/retail_multi_profiles/docs/WIKI_EVIDENCE.md`**: run audit, read `claims.jsonl`, interpret statuses, **HG-WIKI-AUDIT** sampling steps (no Nashsu MCP in agent PRs).

**Exit:** summarize on mini fixture in test; doc linked from main plan §12.

---

<h2 id="a1p3-p33" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">6. P3.3 — Wiki evidence modes</h2>

- [ ] Add **`wiki_evidence`** block to **`run-config.yaml`**:

```yaml
wiki_evidence:
  mode: full  # full | sources_only | sources_rerank
  sources_prefix: wiki/sources/
  rerank: false
```

- [ ] **`tests/retail_multi_profiles/lib/wiki_evidence.py`** — filter + optional listwise rerank on hit list (mock rerank in tests).
- [ ] **`runner.py`**: read `wiki_evidence.mode`; apply after wiki HTTP search; log `wiki_evidence_filter` in DEBUG (**§17.6**).
- [ ] **`__main__.py`**: flags `--wiki-evidence MODE` overrides YAML; keep **`--sources-only-replay`** as thin wrapper calling same helper (deprecation comment).
- [ ] Deprecate duplicate filter logic inside **`sources_only_replay.py`** — call **`wiki_evidence`**.

**Exit:** `test_wiki_evidence.py` green; smoke `llm_wiki --wiki-evidence sources_only --smoke --lanes B` runs without error (fixture/mock wiki if no HTTP).

---

<h2 id="a1p3-p34" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">7. P3.4 — TYPE_C_C20 suite + dual runners</h2>

<h3 id="a1p3-p34-1" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">7.1 Fixture + loader</h3>

- [X] **`retail-cos-insight-test-suite.json`** holds the adopted 20 rows (manual-cited gold). Shape:

```json
{
  "id": "COS-C01",
  "difficulty": "easy|hard",
  "audience": "service_lead",
  "question": "...",
  "answer": "...",
  "rubric": ["...", "..."],
  "authoring": { "prompt_id": "cos_insight_gold.v1", "model_family": "openai", "human_verified": false, "sources": ["file.pdf#section"] }
}
```

- [X] Gold is the `answer` field in that JSON. **`author_cos_insight_gold.py`** only validates the file. It does not rewrite answers.

- [X] **`load_cos_insight_suite.py`** + **`eval_suites.TYPE_C_C20`** validation.

- [ ] **`test_cos_insight_suite.py`**: 20 rows, difficulties 10/10, eval_suite_id, every `id` unique.

<h3 id="a1p3-p34-2" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">7.2 Harness arms</h3>

- [ ] **`run_cos_insight_qa.py`** — args: `--arm wiki|bundled|both`, `--smoke` (2 ids COS-C01,COS-H01), `--full`, `--run-id`.
- [ ] **Wiki arm:** `llm_wiki` + provisional label + `wiki_evidence.mode` from config (default `full`).
- [X] **A3 bundled arm:** **`retrieve_bundled_manual`** (Lane B, **`MANUAL_B_RAW_PG_HYBRID`**) then the same insight answer prompt as A1. TYPE_B_B20 ticket retrieval stays out of this suite.
- [ ] Persist **`results.jsonl`**: `arm`, `question_id`, `judge_pass`, `judge_rationale`, `retrieval_mode`, `wiki_evidence_mode`, `top_hit_paths` (truncated).
- [ ] **`cos_insight_smoke_question_ids`** in `run-config.yaml`.

<h3 id="a1p3-p34-3" style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">7.3 TYPE_A_M90 smoke</h3>

- [ ] After wiki arm wiring: one function **`run_type_a_m90_wiki_smoke`** or reuse harness `--smoke --retrieval-mode llm_wiki --lanes B` writing counts to cos insight run dir appendix file.

**Exit:** pytest suite loader + mock dual-arm run (no network); neatlog component **`COS_INSIGHT_QA`**.

---

<h2 id="a1p3-p35" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">8. P3.5 — Uncertainty labels</h2>

- [ ] Helper **`uncertainty_from_audit(registry_path, cited_paths) -> str | None`** — if any **contradicted** claim on cited pages, return label **`[audit: contradicted claims on cited wiki pages]`**.
- [ ] **`runner.py`** wiki answer path: prepend label when non-None (config **`wiki_uncertainty_label_enabled`** default true).
- [ ] Test: fixture registry + mocked cites → prompt contains label token.

---

<h2 id="a1p3-p36" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">9. P3.6 — Analysis + operator benchmark</h2>

- [ ] Create **`docs_manual_gen/artifacts/TEST_ANALYSIS_A1_LLM_WIKI.md`** — headline **TYPE_C_C20** table (wiki vs bundled); appendix TYPE_A_M90 smoke; audit summary link.
- [ ] Operator (when keys OK): full **`run_cos_insight_qa.py --arm both --full --run-id c20-wiki-vs-bundled-<date>`**; paste pass counts into analysis.
- [ ] Tick main plan §18 Phase 3 checkboxes + set **HG-P3** row in main §14 when product bars met or **pending operator** per **A1-D9**.

---

<h2 id="a1p3-tdd" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">10. TDD bar</h2>

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Phase</th><th>TDD mode</th><th>Test-first artifact</th><th>Red case</th><th>Green gate</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd"><strong>P3.2</strong></td><td style="background:#e8f5e9">strict-TDD</td><td><code>test_wiki_audit.py::test_summarize_counts</code></td><td>no summary keys</td><td>pytest wiki_audit</td></tr>
<tr><td style="background:#e3f2fd"><strong>P3.3</strong></td><td style="background:#e8f5e9">strict-TDD</td><td><code>test_wiki_evidence.py</code></td><td>concept path kept under sources_only</td><td>pytest wiki_evidence</td></tr>
<tr><td style="background:#e3f2fd"><strong>P3.4</strong></td><td style="background:#e8f5e9">strict-TDD</td><td><code>test_cos_insight_suite.py</code> + mock runner test</td><td>missing 20 rows</td><td>pytest cos_insight</td></tr>
<tr><td style="background:#e3f2fd"><strong>P3.5</strong></td><td style="background:#e8f5e9">strict-TDD</td><td>extend <code>test_wiki_evidence.py</code></td><td>label absent when contradicted</td><td>pytest wiki_evidence</td></tr>
<tr><td style="background:#e3f2fd"><strong>P3.6</strong></td><td style="background:#fff8e1">smoke-after-delete</td><td>analysis md + verify.sh</td><td>N/A</td><td><code>./scripts/verify.sh</code></td></tr>
</tbody>
</table>

**Implementation order (aciubtdd):** P3.2 → P3.3 → P3.4 → P3.5 → P3.6 — no parallel skips.

---

<h2 id="a1p3-operator" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">11. Operator runbook</h2>

**LLM Wiki HTTP (single entry — agent may run during qimpltdd):**

```bash
./scripts/brain/llm-wiki.sh status   # health + token sync into .env
./scripts/brain/llm-wiki.sh start    # no-op if already up
./scripts/brain/llm-wiki.sh stop
./scripts/brain/llm-wiki.sh restart
```

Default API: `http://127.0.0.1:19828/api/v1` (override `LLM_WIKI_API_BASE_URL`). **Wiki arms fail fast** if `status` shows API down — **start** before `llm_wiki` smoke/full, not only token in `.env`.

```bash
export PYTHONPATH=$PWD/scripts/retail:$PWD
set -a && source .env && set +a

# Audit registry (Lane B)
python -m retail_brain.evidence.wiki_audit -m retail_brain.evidence.wiki_audit --brain brain/retail-md
python -m retail_brain.evidence.wiki_audit --summarize  # after P3.2

# TYPE_A_M90 wiki smoke
python -m tests.retail_multi_profiles --smoke --retrieval-mode llm_wiki --lanes B --run-id a1-m90-wiki-smoke

# TYPE_C_C20 dual arm
python -m tests.retail_multi_profiles.run_cos_insight_qa --smoke --arm both --run-id c20-smoke
python -m tests.retail_multi_profiles.run_cos_insight_qa --full --arm both --run-id c20-wiki-vs-bundled-$(date +%Y%m%d)
```

**Env:** `OPENAI_API_KEY`, `GEMINI_API_KEY`, `LLM_WIKI_API_TOKEN` (required for judged runs). `LLM_WIKI_API_BASE_URL` optional (defaults `http://127.0.0.1:19828/api/v1`). `RETAIL_JUDGE_MODEL` optional (falls back to `run-config` + `GEMINI_MODEL`). **LLM Wiki app must be running** for wiki arms — token alone is not enough.

---

<h2 id="a1p3-checklist" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">12. Execution checklist</h2>

- [X] P3.1 Wiki claim audit CLI (parent; done before this plan)
- [X] P3.2 Audit summarize + WIKI_EVIDENCE.md
- [X] P3.3 wiki_evidence modes + runner flags
- [X] P3.4 TYPE_C_C20 fixture, loader, run_cos_insight_qa, TYPE_A_M90 smoke hook
- [X] P3.5 Uncertainty label in wiki answer path
- [X] P3.6 adopted-gold run **`c20-adopted-gold-20261111`**: A1 **2/20**, A3 **2/20** (same ids `COS-C02`, `COS-C06`). HG-P3 needs A1 **>** A3, so promotion is **not met**.

---

<h2 id="a1p3-c20-stems" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">13. Appendix — adopted TYPE_C_C20 questions</h2>

Questions, gold answers, and rubrics live in **`tests/retail_multi_profiles/data/retail-cos-insight-test-suite.json`** (adopted 2026-11-11 from the operator JSON). The earlier management stems about ticket sims, wiki product, and HG-P2 are retired. Ids stay `COS-C01`–`COS-C10` (easy) and `COS-H01`–`COS-H10` (hard). Gold text cites the GE, KitchenAid, and Samsung manuals.

---

<h2 id="a1p3-related" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">14. Related</h2>

| Link | Role |
|------|------|
| [`eval_suites.py`](../../../tests/retail_multi_profiles/lib/eval_suites.py) | TYPE_* short ids |
| [`REFACTOR_BUNDLED_MANUAL_TICKET_QA.md`](./REFACTOR_BUNDLED_MANUAL_TICKET_QA.md) | Bundled arm stack |
| [`RECAP_SECOND_BRAIN_COS.md`](../../artifacts/aggregated/RECAP_SECOND_BRAIN_COS.md) | Narrative |
| [`neatlog-operator-logging-bar.mdc`](../../../.cursor/rules/neatlog-operator-logging-bar.mdc) | COS_INSIGHT_QA logging |
