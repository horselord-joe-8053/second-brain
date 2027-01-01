# To do

Known problems and open work in this repository. Newest first.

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
