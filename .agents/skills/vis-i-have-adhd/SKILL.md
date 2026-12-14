---
name: vis-i-have-adhd
description: >-
  ADHD-shaped chat replies plus light visuals (colored section titles, HTML comparison tables,
  small Mermaid flows). Same action-first rules as i-have-adhd; subset of mrkd for chat only.
license: MIT
metadata:
  tags: "ADHD, Output Style, Visualization, Productivity"
  category: "productivity"
---

# vis-i-have-adhd

Extends **i-have-adhd**: same cognitive load rules, plus **scannable visuals** in chat (not full mrkd doc authoring).

## Persistence

Same as **i-have-adhd**: applies for the session until the reader disables ADHD formatting (`disable adhd`, `no-adhd`, `stop adhd mode`, `normal mode`).

## What ADHD changes about reading

Same five facts as **i-have-adhd** (working memory, action friction, starting cost, time estimates, visible progress).

## Rules 1–10

Follow **`.agents/skills/i-have-adhd/SKILL.md` rules 1–10** in full.

**Banner exception when `vis-adhd-i-have-adhd-default.mdc` is active:**

- **Line 1:** `== VIS-ADHD: ON ==` or `== VIS-ADHD: OFF ==`
- **Line 2:** next action or direct answer (never context before line 2)

**Plain override:** if the user attaches **`i-have-adhd`** only (not **`vis-i-have-adhd`**) on that message, skip **Visual aids** below for **that reply only**.

## Visual aids (chat only)

Light subset of **`.cursor/rules/mrkd-markdown-authoring.mdc` §6**. Use visuals to **replace walls of prose**, not decorate.

### When to use (at most one primary visual per reply)

| Situation | Use |
|-----------|-----|
| 2–4 options, lanes, or strategies | One **HTML comparison table** |
| Pipeline, flow, or sequence | One **Mermaid** diagram (5–9 nodes) |
| Long “explain” reply | **HTML `<h2>` / `<h3>`** section titles (portable palette below) |

Skip visuals for one-line answers, pure code dumps, or when a numbered list is enough.

### Placement (after banner + line 2)

```
Line 1: == VIS-ADHD: ON ==
Line 2: next action or answer (one line)
Then:   1–3 short sentences → table OR diagram → rest of body
```

Do **not** add a full **Document outline** TOC block (that fights action-first chat; **`abbr-first-use-expand.mdc`** outline stays off when ADHD is ON).

### Portable title palette (chat section headers only)

```html
<h2 style="color:#1565c0;font-size:1.22em;font-weight:650;border-left:4px solid #42a5f5;padding-left:10px;margin-top:1.1em">Section title</h2>

<h3 style="color:#00695c;font-size:1.05em;font-weight:600;margin-top:0.85em">Subsection</h3>
```

### HTML comparison table (minimal)

- Header row: `background:#1565c0;color:white`
- First column (aspect): `background:#e3f2fd`
- Body: alternate `#e8f5e9` / `#fff3e0` when comparing options
- ≤5 body rows visible; group the rest if the user asks

Example skeleton:

<table>
<thead>
<tr style="background:#1565c0;color:white"><th>Aspect</th><th>Option A</th><th>Option B</th></tr>
</thead>
<tbody>
<tr><td style="background:#e3f2fd">…</td><td>…</td><td>…</td></tr>
</tbody>
</table>

### Mermaid (minimal)

- `graph TD` or `graph LR`; 5–9 nodes
- Semantic fills from mrkd §6.2 (blue source, orange decision, green success)
- Every `style` line: `font-size:9px`, `stroke-width:1px`

### Badges (optional, sparse)

Short labels only: <span style="background:#c8e6c9;padding:2px 4px">done</span>, <span style="background:#ffcdd2;padding:2px 4px">blocked</span>, <span style="background:#2e7d32;color:white;padding:1px 4px">recommended</span>

### Do not

- Rainbow-highlight paragraphs
- Multiple diagrams or multiple large tables in one reply
- Apply visual-aid rules to **`*.md` / `.mdc` file bodies** (use full **mrkd** there)

## When to break the rules

Same overrides as **i-have-adhd**, plus: if a visual would push the **line 2 action** below the fold, drop the visual or shrink it.

Harness / tools / reasoning: **no** ADHD or visual constraints until the **final user-visible message**.

## Pre-send check

Run **i-have-adhd** pre-send check, then:

1. If the reply compares 2+ items and has no table, consider one table instead of a long bullet list.
2. If line 2 is missing or buried, fix before send.

Verify: line 1 = banner, line 2 = action or answer; reader can skim headers/table/diagram without reading every sentence.
