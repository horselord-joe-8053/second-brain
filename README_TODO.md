# To do

Known problems and open work in this repository. Newest first.

## 4. A simulated corporate world

**Status: IDEA** · Kind: new project · Noted: 2 January 2027 · Distant future

A "Second Life" for companies, where people create, build, sell and sometimes ruin simulated companies. The fridge retailer is the first one. Details: [claude_gen/todos/SIMULATED_CORPORATE_WORLD.md](claude_gen/todos/SIMULATED_CORPORATE_WORLD.md)

## 3. Build our own LLM Wiki

**Status: IDEA** · Kind: new project · Noted: 2 January 2027 · Distant future

The user expects that sooner or later we will need our own LLM Wiki, instead of a changed copy of someone else's app.

### What counts: the answers

**It is judged by its answers, not by how the wiki looks.** Nobody has to see the pages or a picture of their connections. Those are means to an end.

| When the user asks | The answer must be |
|---|---|
| **A specific question** ("Which part failed in this repair?") | **Accurate and complete** |
| **A general question** ("Why are our repairs late?") | **Insightful:** it sums up the situation at the right level, instead of listing single cases |
| **Either kind** | **Traceable:** with links to the original files when needed |

**What follows from this:** no graph view and no page browser are planned. The pages stay ordinary text files, so the admin can still open one to find out why an answer is wrong. And if another way of storing knowledge gives better answers than linked pages, it may replace them.

### What it should be

**The heart is the processing in the background, not the app around it.** In this order:

1. **Fast.** The most important point. Adding a short document should take seconds, not minutes.
2. **Reads documents** and turns them into wiki pages.
3. **Connects them:** pages are linked nodes, as in a graph, and the links can be followed and searched.
4. **Searchable**, by people and by other programs such as an AI assistant.

### The simplest design

```mermaid
graph LR
  A["Admin: puts files<br/>into the vault folder"] --> V["Vault:<br/>just a folder"]
  C["One settings file"] --> B
  V --> B["Second Brain service:<br/>reads, connects, searches"]
  B --> W["Linked wiki pages"]
  W --> B
  U["User: asks a question"] <--> F["Any front end"]
  F <-->|"question, answer"| B
```

| Part | What it does |
|---|---|
| **One settings file** | Holds everything there is to set: the vault folder, the AI models, the limits |
| **The vault** | Only a folder. Whatever is put there gets processed |
| **The service** | Runs in the background, without a window. It processes new files, takes questions and gives back answers |
| **The admin** | Feeds the vault, by copying files or with a command |
| **The user** | Sees one place to ask questions, and never has to think about what is being processed |
| **The front end** | Separate, and built however we like: a web page, a chat channel or another program |

The user is willing to give up the screen for speed. A simple status page or command (what is waiting, what failed, what it cost) is still worth having, because a service without a window can fail without anyone noticing.

**Is the screen what makes the current app slow?** Mostly not. With the screen on, the time followed the number of pages that were merged one after another, see number 2. But because the work runs *inside* the window, it probably also suffers when the screen is off. So leaving out the window solves the smaller problem; **merging pages at the same time solves the bigger one**.

**To decide later:** how a deleted or changed file updates the pages made from it, and who may ask about what, once there is more than one user.

### What we have learned from the current app

An own version should do better here:

- **Speed:** merge pages at the same time, see number 2.
- **No window needed:** today the processing runs inside a desktop window. An own version could run as a background service.
- **Patterns across many documents:** the app writes pages for one document at a time. No step describes what many documents have in common.
- **A complete table of contents:** the app keeps only the latest 200 lines.

**Decide after the test of wiki against direct search.** If the wiki does not answer big-picture questions better, there is no reason to build one. If it does, the test also shows which parts matter.

## 2. LLM Wiki takes too long to process a short document

**Status: PENDING** · Kind: bug (speed) · Found: 2 January 2027 · Needs investigation, then possibly an improvement in the app

LLM Wiki took **more than 5 minutes for a text of about 200 words**, several times. Some extra time is expected: the app reads each document, writes pages and connects them, so that later searches cover more ground. But not this much.

### What was measured

A wiki was built from short Markdown documents (median 194 words, longest 213) in the night of 1 to 2 January 2027, with `gpt-5.6-luna` and detail level "high", one document at a time.

| Situation | Wiki pages written per document | Time per document |
|---|---|---|
| Laptop awake, screen on | 1 to 3 | 29 to 77 seconds |
| Laptop awake, screen on | 7 to 10 | 135 to 258 seconds |
| Screen off, laptop awake (documents 4 to 10) | 1 to 3 | 294 to 726 seconds |

### Two causes

**1. Every existing page is merged by its own AI call, one after another.** With the screen on, the time was about **15 seconds plus 22 seconds per page** (19 documents, correlation 0.91). One repair report changes the pages of its fridge model, supplier, city, fault and more. `buildPageMerger` in the app's `src/lib/ingest.ts` rewrites each of them completely. Then each changed page is embedded again, also one after another.

This is likely to get worse as a wiki grows, because more pages already exist and they get longer. At the pace of these 19 documents (140 seconds on average), **360 documents would take about 14 hours**.

**2. With the screen off, the same work took several times longer.** The processing runs inside the app's window, and macOS slows down windows that nobody can see. This fits the times, but is not proven.

### To investigate

- [x] Find out why it is also slow with the window visible. It is the merging, see above.
- [ ] **Measure each step of one document:** the AI calls for reading, writing and merging, the embeddings, and waiting.
- [ ] **Check how much the merges add to the cost**, not only to the time.
- [ ] **Prove or rule out the hidden window:** the same document with the window visible, covered, and with the screen off.

### Possible improvements, to choose after measuring

- [ ] **Merge the pages of one document at the same time.** They are different files, so they should not disturb each other. This looks like the biggest gain for the least change.
- [ ] **Collect changes and merge a page once for several documents**, instead of once per document.
- [ ] Add small facts, such as one more case in a list, by code instead of by an AI that rewrites the whole page.
- [ ] Embed the changed pages together.
- [ ] Move the processing out of the window, into the app's Rust part.

Until then: keep the laptop awake with the screen on while it works.

## 1. OpenAI models that shut down on 14 January 2027

**Status: PENDING** · Kind: bug · Found: 1 January 2027 · **Fix before 14 January 2027**

OpenAI switches off `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` on that day ([official list](https://developers.openai.com/api/docs/deprecations)). After that, calls that name them fail.

### Where they are used

| Place | Model | What stops working |
|---|---|---|
| `.env.example:27` | `gpt-4o-mini` | New installations start with a dead model. Check your own `.env` too |
| `scripts/retail/retail_brain/rerank_registry.py:73` | `gpt-4o-mini` | Reordering search results with an AI, unless another model is set |
| `tests/retail_multi_profiles/data/run-config.yaml:19` | `gpt-4o-mini` | The answering AI of the wiki and search tests |
| `tests/retail_multi_profiles/lib/run_config.py:42`, `lib/eval_models.py:42` | `gpt-4o-mini` | Same, as the fallback |
| `utils/pglpl_cert/word_loop/core.py:477` and `:488`, `door_c.py:41` | `gpt-4.1` | The second judge of the word check |
| `bootstrap_webapp/utils/pglpl_cert/word_loop/`, same files and lines | `gpt-4.1` | A copy of the above; change both |

Some tests also contain `gpt-4o-mini` as example text. They make no real call and only need to follow if a default changes. Saved results in `ops/runs/` stay as they are: they record which model was used.

### Changing the name is not enough

- [ ] **Temperature.** Our calls always send `temperature: 0`. OpenAI's GPT-5 and newer models can reject that. Leave it out for them, in `tests/retail_multi_profiles/lib/llm_openai.py` and `door_c.py` (`_exchange_openai`).
- [ ] **Thinking counts as output.** `door_c.py` allows 8,192 output tokens. Newer models also use this for thinking, so an answer can be cut off. Set a low reasoning effort or raise the limit.
- [ ] **The address can stay.** `/v1/chat/completions` and `/v1/responses` both still work.
- [ ] **Choose the new model.** `gpt-5.6-luna` is the candidate. OpenAI itself suggests `gpt-6-luna`.
- [ ] **Keep one place for the default**, instead of four.
- [ ] **Try one real call per place.** This costs a little, so ask first.
- [ ] **Measure the tests again before comparing.** Old scores came from `gpt-4o-mini`; a new model changes them.
