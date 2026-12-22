# Sources-only replay report — abcd-sources-only-topk10

**Kind:** investigative rerun · **Source JSON:** `results.json` · **Tickets:** 38 mixed-outcome rows × lanes B and D (76 eval rows)

## Document outline

1. [Question this run answers](#q) — what we tested.
2. [Headline numbers](#headline) — pass rate and source usage.
3. [Lane B: how many source files?](#lane-b-sources) — top-10 mix vs pages actually read.
4. [Method](#method) — search, filter, answer, judge.
5. [Comparison to full overnight run](#compare-full) — same tickets, normal top-5 retrieval.
6. [Per-ticket results](#tickets) — all 76 rows.

---

<h2 id="q" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">1. Question this run answers</h2>

If we **only** feed text from **`wiki/sources/`** pages that already appear in the **top 10** hybrid search hits (and ignore entity/concept cards), do **Lane B** (`brain/retail-md`) and **Lane D** (`brain/retail-md-learned`) still differ on the **38** tickets where they disagreed in `abcd-full-openai-v2`?

---

<h2 id="headline" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">2. Headline numbers</h2>

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Metric</th><th>Lane B (retail-md)</th><th>Lane D (retail-md-learned)</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd">Pass (sources-only)</td><td style="background:#fff3e0"><strong>3 / 38</strong> (7.9%)</td><td style="background:#e8f5e9"><strong>24 / 38</strong> (63.2%)</td></tr>
<tr><td style="background:#e3f2fd">Rows with ≥1 source in top 10</td><td style="background:#e8f5e9">38 / 38</td><td style="background:#e8f5e9">38 / 38</td></tr>
<tr><td style="background:#e3f2fd">Avg <code>wiki/sources/</code> in top 10</td><td style="background:#fff3e0"><strong>2.89</strong> of 10</td><td style="background:#e8f5e9"><strong>4.13</strong> of 10</td></tr>
<tr><td style="background:#e3f2fd">Source pages read per question (avg)</td><td style="background:#fff3e0">2.89</td><td style="background:#e8f5e9">4.13</td></tr>
<tr><td style="background:#e3f2fd">Distinct <code>wiki/sources/</code> paths used (all 38 Qs)</td><td style="background:#fff3e0"><strong>43</strong></td><td style="background:#e8f5e9"><strong>26</strong></td></tr>
<tr><td style="background:#e3f2fd">Total source page reads (38 × concat)</td><td style="background:#fff3e0">110</td><td style="background:#e8f5e9">157</td></tr>
</tbody>
</table>

**Lane B passes (3):** `ge_GNE27JYMFS-E05`, `ge_GNE27JYMFS-H04`, `samsung_RF28K9070SG-E08`.

---

<h2 id="lane-b-sources" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">3. Lane B: how many source files?</h2>

- **In each question’s top 10 search results**, Lane B averaged **2.89** hits under `wiki/sources/` (range **1–6** per question).
- **After filtering**, the answer step used **the same count** every time (every source hit in top 10, in rank order): average **2.89** pages × **8 000** character prefix each.
- **Across all 38 questions**, Lane B touched **43** distinct source files (**110** total page reads counting repeats across questions).

Distribution of **`wiki/sources/` count inside top 10** (Lane B, 38 questions):

| # source pages in top 10 | # questions |
|--------------------------|-------------|
| 1 | 6 |
| 2 | 9 |
| 3 | 10 |
| 4 | 10 |
| 5 | 2 |
| 6 | 1 |

Lane D averaged **4.13** source hits in top 10 (**26** unique paths, **157** reads).

**Interpretation:** Lane B is **not** missing source pages in the top-10 window (0/38 empty). It is **under-represented** vs D in the ranking mix (~**29%** of top-10 slots vs ~**41%** for D), and the **content** of those B source pages (often per-page PDF markdown with facts in captions or late in the 8k window) underperforms D’s split-less topic shards for the same judge.

---

<h2 id="method" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">4. Method</h2>

1. Ticket list: `abcd-full-openai-v2/b-vs-d-mixed-outcomes.json` (38 question ids).
2. Query: model id + question text (same as full benchmark).
3. Search: LLM Wiki **POST /search**, **topK = 10**, hybrid mode (keyword + vector + graph).
4. Keep only paths starting with **`wiki/sources/`** from those 10 hits.
5. Concatenate first **8 000** characters per kept page (same as production evidence default).
6. Answer: OpenAI **`gpt-4o-mini`**, closed-world prompt from harness.
7. Judge: Gemini **`gemini-3.1-flash-lite`**, same rubric as `abcd-full-openai-v2`.

Artifacts: `results.json`, `results.jsonl` in this directory.

---

<h2 id="compare-full" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">5. Comparison to full overnight run</h2>

| Setting | Full run (`abcd-full-openai-v2`) | This replay |
|---------|----------------------------------|-------------|
| top_k | 5 | 10 |
| Context pages | All hit types (entity, concept, source, …) | **`wiki/sources/` only** |
| Mixed 38 tickets | B often INSUF; D often PASS | B **3/38**; D **24/38** |

So much of the B vs D gap **remains** even when both lanes are restricted to source pages—D’s source corpus is more answer-ready for this suite.

---

<h2 id="tickets" style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">6. Per-ticket results</h2>

| Lane | Question | Diff | # sources in top 10 | # sources read | Pass | Top source file (basename) |
|------|----------|------|---------------------|----------------|------|----------------------------|
| B | `ge_GNE27JYMFS-E02` | easy | 2 | 2 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page034--1q8ry0y.md` |
| B | `ge_GNE27JYMFS-E03` | easy | 4 | 4 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page049--mkh61m.md` |
| B | `ge_GNE27JYMFS-E05` | easy | 4 | 4 | ✓ | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page041--pbfx1e.md` |
| B | `ge_GNE27JYMFS-E09` | easy | 2 | 2 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page009--rdvs5y.md` |
| B | `ge_GNE27JYMFS-H02` | hard | 4 | 4 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page049--mkh61m.md` |
| B | `ge_GNE27JYMFS-H04` | hard | 5 | 5 | ✓ | `13-fridge-docsmd--12-gegne27jymfs--10-user-guide--1xp31fe.md` |
| B | `ge_GNE27JYMFS-H05` | hard | 2 | 2 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page009--rdvs5y.md` |
| B | `ge_GNE27JYMFS-H07` | hard | 4 | 4 | · | `13-fridge-docsmd--12-gegne27jymfs--10-user-guide--1xp31fe.md` |
| B | `ge_GNE27JYMFS-H09` | hard | 5 | 5 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page049--mkh61m.md` |
| B | `ge_GNE27JYMFS-H10` | hard | 3 | 3 | · | `13-fridge-docsmd--12-gegne27jymfs--6-assets--10-user-guide--7-page021--1pcyxnw.md` |
| B | `kitchenaid_KRFF507HPS-E01` | easy | 3 | 3 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--6-assets--10-user-guide--7-page005--17dkz5k.md` |
| B | `kitchenaid_KRFF507HPS-E02` | easy | 2 | 2 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-E03` | easy | 2 | 2 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--6-assets--10-user-guide--7-page013--8ix2gr.md` |
| B | `kitchenaid_KRFF507HPS-E04` | easy | 3 | 3 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-E05` | easy | 3 | 3 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-E09` | easy | 1 | 1 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-E10` | easy | 1 | 1 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--6-assets--10-user-guide--7-page017--1b62ko7.md` |
| B | `kitchenaid_KRFF507HPS-H01` | hard | 4 | 4 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-H02` | hard | 3 | 3 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-H03` | hard | 3 | 3 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-H04` | hard | 4 | 4 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--10-user-guide--1bdnof4.md` |
| B | `kitchenaid_KRFF507HPS-H07` | hard | 4 | 4 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--6-assets--10-user-guide--7-page016--1d57q8k.md` |
| B | `kitchenaid_KRFF507HPS-H09` | hard | 1 | 1 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--6-assets--10-user-guide--7-page017--1b62ko7.md` |
| B | `kitchenaid_KRFF507HPS-H10` | hard | 3 | 3 | · | `13-fridge-docsmd--20-kitchenaidkrff507hps--6-assets--10-user-guide--7-page021--1hz5a92.md` |
| B | `samsung_RF28K9070SG-E01` | easy | 2 | 2 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--10-user-guide--1a8ymzx.md` |
| B | `samsung_RF28K9070SG-E03` | easy | 3 | 3 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-E05` | easy | 2 | 2 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-E07` | easy | 1 | 1 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--6-assets--10-user-guide--7-page060--1339rom.md` |
| B | `samsung_RF28K9070SG-E08` | easy | 1 | 1 | ✓ | `13-fridge-docsmd--18-samsungrf28k9070sg--10-user-guide--1a8ymzx.md` |
| B | `samsung_RF28K9070SG-E10` | easy | 3 | 3 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H01` | hard | 4 | 4 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H02` | hard | 2 | 2 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H04` | hard | 1 | 1 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H05` | hard | 2 | 2 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H06` | hard | 3 | 3 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H08` | hard | 4 | 4 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H09` | hard | 6 | 6 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| B | `samsung_RF28K9070SG-H10` | hard | 4 | 4 | · | `13-fridge-docsmd--18-samsungrf28k9070sg--12-repair-guide--xkh07f.md` |
| D | `ge_GNE27JYMFS-E02` | easy | 2 | 2 | · | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--41-user-guide-part-06-troubleshooting-other--u3xq2c.md` |
| D | `ge_GNE27JYMFS-E03` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--36-user-guide-part-04-water-ice-filter--1td0v6v.md` |
| D | `ge_GNE27JYMFS-E05` | easy | 3 | 3 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--32-user-guide-part-02-installation--xofqwp.md` |
| D | `ge_GNE27JYMFS-E09` | easy | 2 | 2 | ✓ | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--41-user-guide-part-06-troubleshooting-other--u3xq2c.md` |
| D | `ge_GNE27JYMFS-H02` | hard | 5 | 5 | ✓ | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--41-user-guide-part-06-troubleshooting-other--u3xq2c.md` |
| D | `ge_GNE27JYMFS-H04` | hard | 5 | 5 | · | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--36-user-guide-part-04-water-ice-filter--612x3m.md` |
| D | `ge_GNE27JYMFS-H05` | hard | 2 | 2 | ✓ | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--41-user-guide-part-06-troubleshooting-other--u3xq2c.md` |
| D | `ge_GNE27JYMFS-H07` | hard | 5 | 5 | · | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--36-user-guide-part-04-water-ice-filter--1td0v6v.md` |
| D | `ge_GNE27JYMFS-H09` | hard | 4 | 4 | ✓ | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--36-user-guide-part-07-warranty-support--107uu9u.md` |
| D | `ge_GNE27JYMFS-H10` | hard | 3 | 3 | · | `22-fridge-docs-split-less--12-gegne27jymfs--10-user-guide--38-user-guide-part-03-controls-operation--unr63u.md` |
| D | `kitchenaid_KRFF507HPS-E01` | easy | 5 | 5 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--26-user-guide-part-01-safety--ks4f6.md` |
| D | `kitchenaid_KRFF507HPS-E02` | easy | 5 | 5 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--32-user-guide-part-02-installation--xofqwp.md` |
| D | `kitchenaid_KRFF507HPS-E03` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--32-user-guide-part-02-installation--xofqwp.md` |
| D | `kitchenaid_KRFF507HPS-E04` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-E05` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-E09` | easy | 3 | 3 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--40-user-guide-part-05-troubleshooting-core--bf8bd6.md` |
| D | `kitchenaid_KRFF507HPS-E10` | easy | 4 | 4 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-H01` | hard | 6 | 6 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--32-user-guide-part-02-installation--xofqwp.md` |
| D | `kitchenaid_KRFF507HPS-H02` | hard | 4 | 4 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-H03` | hard | 5 | 5 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-H04` | hard | 4 | 4 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-H07` | hard | 5 | 5 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--32-user-guide-part-02-installation--xofqwp.md` |
| D | `kitchenaid_KRFF507HPS-H09` | hard | 5 | 5 | · | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--36-user-guide-part-04-water-ice-filter--1gfp1gh.md` |
| D | `kitchenaid_KRFF507HPS-H10` | hard | 4 | 4 | ✓ | `22-fridge-docs-split-less--20-kitchenaidkrff507hps--10-user-guide--40-user-guide-part-05-troubleshooting-core--bf8bd6.md` |
| D | `samsung_RF28K9070SG-E01` | easy | 5 | 5 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--32-user-guide-part-02-installation--jcvco2.md` |
| D | `samsung_RF28K9070SG-E03` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--41-user-guide-part-03-controls-connectivity--kv4x03.md` |
| D | `samsung_RF28K9070SG-E05` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--39-user-guide-part-07-warranty-regulatory--10fd82a.md` |
| D | `samsung_RF28K9070SG-E07` | easy | 4 | 4 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--36-user-guide-part-04-water-ice-filter--612x3m.md` |
| D | `samsung_RF28K9070SG-E08` | easy | 4 | 4 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--36-user-guide-part-04-water-ice-filter--612x3m.md` |
| D | `samsung_RF28K9070SG-E10` | easy | 3 | 3 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--12-repair-guide--33-repair-guide-part-02-diagnostics--1d667m8.md` |
| D | `samsung_RF28K9070SG-H01` | hard | 6 | 6 | · | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--36-user-guide-part-04-water-ice-filter--612x3m.md` |
| D | `samsung_RF28K9070SG-H02` | hard | 5 | 5 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--36-user-guide-part-04-water-ice-filter--612x3m.md` |
| D | `samsung_RF28K9070SG-H04` | hard | 6 | 6 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--41-user-guide-part-03-controls-connectivity--kv4x03.md` |
| D | `samsung_RF28K9070SG-H05` | hard | 5 | 5 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--32-user-guide-part-02-installation--jcvco2.md` |
| D | `samsung_RF28K9070SG-H06` | hard | 5 | 5 | · | `22-fridge-docs-split-less--18-samsungrf28k9070sg--10-user-guide--32-user-guide-part-02-installation--jcvco2.md` |
| D | `samsung_RF28K9070SG-H08` | hard | 5 | 5 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--12-repair-guide--33-repair-guide-part-02-diagnostics--1d667m8.md` |
| D | `samsung_RF28K9070SG-H09` | hard | 5 | 5 | ✓ | `22-fridge-docs-split-less--18-samsungrf28k9070sg--12-repair-guide--28-repair-guide-part-01-safety--1rb7f19.md` |
| D | `samsung_RF28K9070SG-H10` | hard | 5 | 5 | · | `22-fridge-docs-split-less--18-samsungrf28k9070sg--12-repair-guide--28-repair-guide-part-01-safety--1rb7f19.md` |
