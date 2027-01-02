# How the LLM Wiki app was used in the test of the real manuals (E29 to E31)

Asked for by the user on 2 January 2027. Everything here was read from the code, not from memory.

## The short answer

**The app wrote the wiki in every test. Its search was used for only one of the four results in round 2, and for one more in round 3 (E31). Its chat box was never used.** All ranking, reading and answering was done by our own test code, outside the app.

| Step | RAG alone | Wiki, whole pages | Wiki in chunks | One index for both |
|---|---|---|---|---|
| 1. What is searched | the 7 original files | the wiki pages | the wiki pages | original files and wiki pages |
| 2. Who wrote the wiki | not needed | **the app** | **the app** | **the app** |
| 3. Who searches | our code | **the app** | our code | our code |
| 4. What a search returns | chunks of 2,000 characters | **whole pages** | chunks of 2,000 characters | chunks of 2,000 characters |
| 5. Who puts the results in order | our code and an AI | our code and an AI | our code and an AI | our code and an AI |
| 6. What that AI sees of each result | the whole chunk | the start of the page and one fitting passage, 600 characters | the whole chunk | the whole chunk |
| 7. What the answering AI reads | the best chunks, 10,000 characters | the best pages **from the top**, 10,000 characters | the best chunks, 10,000 characters | the best chunks, 10,000 characters |
| 8. Who answers | our code and an AI | our code and an AI | our code and an AI | our code and an AI |
| **Big picture (6 questions)** | 83 | 60 | **92** | 87 |
| **Details right (4 questions, 3 tries)** | 11 of 12 | 9 of 12 | **12 of 12** | **12 of 12** |

Two tails and the dial ran only in round 1 (E29). Their wiki part was "whole pages", so they used the app's search for it, and our search for the documents. In E31 they ran again with the wiki in chunks, and with our search for both. The full table of all rounds is in the [notebook](README.md), chapter E31.

## The AI calls for one question

Each line is a separate request. Ranking and answering are **not** one request.

1. **How big is the question?** Three requests give it a score from 1 to 10; the middle one counts. The score is used for "whole pages" (details do not get the overview page) and for the two routers.
2. **Split the question** into at most 6 short searches.
3. **What is still missing?** At most 3 further searches, after a look at the first results.
4. The results of all searches are merged with RRF (our code, no AI).
5. **Put the best 20 in order** (one request).
6. Our code fills the reading budget of 2,500 tokens with the best ones.
7. **Write the answer** (one request). It sees only that text.
8. **Grade the answer** (one request, a stronger model). Only for the test.

## How our code talks to the app

The app has an interface for other programs on the same computer. We used two calls, for the vault that was open in the app:

| Call | What we send | What we get |
|---|---|---|
| `POST /api/v1/projects/<vault>/search` | the search text, and that we want 30 results | a ranked list of pages with title, score and a short excerpt |
| `GET /api/v1/projects/<vault>/files/content` | the path of a page | the full text of the page |

We used the app's **order** as the input for our merging, and not its scores or excerpts. We never told the app how to search.

For "wiki in chunks" and "one index for both", our code read the wiki's Markdown files straight from the folder. The app did not take part.

## How the app's own search works

1. **By meaning:** it compares the question with chunks of the wiki pages (about 1,000 characters each).
2. **By words:** it counts which words of the question stand in a page, with extra points for the title and for the exact phrase. This is simpler than BM25: a rare word counts no more than a common one.
3. It merges both with RRF.
4. 15 to 30% of the places go to pages that are linked to the hits.

**So the app does search in chunks by meaning, but it returns pages.** The place where the hit was is lost, except for an excerpt of about 160 characters, which our code did not use.

## Why "whole pages" did badly

**Our reading is the most visible fault, not the app's search.** For KitchenAid's warranty, the fact stood in line 506 of a page with 4,694 words. Our code read pages from the top until the budget was full.

**Now proven for these questions (E31, asked for by the user):** the app's search picked its 20 best pages, and only those were read in chunks. The big-picture score rose from 60 to 88, as good as with our own search (92 and 86). So the app's search finds the right pages. The reading was the fault.

## Where the two searches come from

- **The app's search** with RRF was written by the original author of LLM Wiki, and added on 25 April 2026 (commit `3948169`). No commit in the fork's history shows a change to that file by us.
- **Our search** (RRF, BM25 with Tantivy, ranking by an AI) was built in Second Brain in October 2026 for the repair tickets and the manuals. The test code uses those parts again.

## What was not tested

- **The app's own chat box.** It has its own prompts and its own way of choosing pages. We do not know how it would do on these ten questions.

## Where it is in the code

| Part | File |
|---|---|
| The steps of a search, the merging, the order | `evals/wiki_vs_search/search.py` (`strong_search`, `RawSearch`) |
| Calls to the app | `evals/wiki_vs_search/wiki_app.py`, `scripts/retail/retail_brain/answer_manuals.py` |
| Filling the budget, answering | `evals/wiki_vs_search/answer.py` |
| The test itself | `evidence/E30-test-script.py` |
| The app's search | `src-tauri/src/commands/search.rs` in the fork of LLM Wiki |
