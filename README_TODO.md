# To do

Known problems and open work in this repository. Newest first.

## 2. LLM Wiki takes too long to process a short document

**Status: PENDING** · Kind: bug (speed) · Found: 2 January 2027 · Needs investigation, then possibly an improvement in the app

LLM Wiki took **more than 5 minutes for a text of about 200 words**, several times. Some extra time is expected: the app reads each document, writes pages and connects them, so that later searches cover more ground. But not this much.

### What was measured

Building a wiki from short Markdown documents (median 194 words, longest 213) in the night of 1 to 2 January 2027, with `gpt-5.6-luna` and detail level "high", one document at a time:

| Situation | Documents | Time per document |
|---|---|---|
| Fast periods, such as 00:57 to 01:01 | 7 | 29 to 58 seconds |
| Screen on, another app in front | 11 | 100 to 287 seconds |
| Screen off, laptop still awake | 7 | 193 to 661 seconds |

The laptop also slept for part of the night. Those times are left out.

**So there are two questions:** why does the same work sometimes take five to ten times longer, and is even the fast case, up to a minute for 200 words, necessary?

### Likely cause of the slow periods, not proven

The processing runs inside the app's window. macOS slows down windows that nobody can see, and log messages came in steps of about one minute while it was slow.

### To investigate

- [ ] **Prove or rule out the hidden window.** Process the same document with the window visible, covered, and with the screen off.
- [ ] **Measure each step of one document:** every AI call, embeddings, saving pages, and waiting. `src/lib/ingest.ts` in the app has several AI calls.
- [ ] **Count the AI calls and tokens** per document, and check whether the "high" detail level or the model's thinking time adds most.
- [ ] **Check whether unchanged pages are embedded again** after each document.

### Possible improvements, to choose after measuring

- [ ] Move the processing out of the window, into the app's Rust part, or stop macOS from slowing the window down.
- [ ] Run steps that do not depend on each other at the same time. Several documents at once is harder, because they may change the same page.
- [ ] Warn when the pace drops far below normal.

Until then: keep the app's window visible and the laptop awake while it works.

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
