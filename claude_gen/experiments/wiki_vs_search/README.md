# Lab notebook: does an AI-written wiki beat RAG?

The raw record of every experiment: what we asked, what we did, what came out, what we believed and what turned out to be wrong. War stories are extracted from it later, so **failures and wrong explanations stay in**.

- The plan and its decisions: `claude_gen/refactor_plans/wip/REFACTOR_WIKI_BIG_PICTURE.md`
- Finished stories: `war_stories/WAR_STORIES.md`
- All questions, answers, scores, documents and wiki versions: [`evidence/`](evidence/), listed in [chapter 15](#15-evidence)

**How sure is each lesson?** *Measured*: numbers or code prove it. *Likely*: it fits what we saw. *Guess*: not tested.

## Why we do this

Stated by the user on 2027-01-02. Every experiment below serves these goals.

**1. The golden objective.** Build a **hybrid second brain** that stands on two legs: an **LLM Wiki**, and **RAG**, including hybrid search merged by RRF. Together they let it act as a **chief of staff**, who answers high-level questions well, and detailed questions well too.

**2. The sub-objective.** Find out **when RAG works better and when the LLM Wiki works better**. Otherwise there is no reason for a hybrid: one of the two would be enough. So it must be proven that the LLM Wiki beats RAG, including RRF, in at least some situations.

**3. The hypothesis.** The LLM Wiki works better for **"big-picture questions"**.

```text
Golden objective:   a hybrid of wiki and RAG that answers high-level AND detailed questions well
      needs
Sub-objective:      know when each leg is better; prove that the wiki wins in some situations
      leads to
Hypothesis:         the wiki wins on big-picture questions
```

**A condition for every fix: it must stay general.** The wiki will take in all kinds of material, not only repair reports. A fix that only helps the questions or documents of a test does not count, even if the scores rise.

**Where it stands (after E21):** supported, in small tests. In three exams with frozen software and three builds each, the wiki was clearly ahead on big-picture questions when the documents were similar and had to be added up: +30 points over RAG (95% range +13 to +48, 18 questions). With documents of mixed kinds there was no lead. On details the hybrid was the safest (95 of 96), and the wiki missed some in one exam. Not yet shown: that this holds with long or with hundreds of documents.

## Chapters

1. [The question and the systems](#1-the-question-and-the-systems)
2. [E01: the old test](#2-e01-the-old-test)
3. [E02: building a fair test](#3-e02-building-a-fair-test)
4. [E03: the first real wiki](#4-e03-the-first-real-wiki)
5. [E04: 40 documents](#5-e04-40-documents)
6. [E05: why were the pages so long?](#6-e05-why-were-the-pages-so-long)
7. [E06: short pages, 8 documents](#7-e06-short-pages-8-documents)
8. [E07: the missing page about Milbrook](#8-e07-the-missing-page-about-milbrook)
9. [E08: the test was unfair to the wiki](#9-e08-the-test-was-unfair-to-the-wiki)
10. [E09: pages about causes, not trivia](#10-e09-pages-about-causes-not-trivia)
11. [E10: eight unseen documents](#11-e10-eight-unseen-documents)
12. [E11: one question under the microscope](#12-e11-one-question-under-the-microscope)
13. [The idea of two judgments](#13-the-idea-of-two-judgments)
14. [Open questions and next experiments](#14-open-questions-and-next-experiments)
15. [Evidence](#15-evidence)
16. [Lessons and war stories](#16-lessons-and-war-stories)

---

## 1. The question and the systems

**Claim:** the more documents an answer is spread over, the more a wiki, written beforehand, beats searching the original documents.

| Number | System | What it does |
|---|---|---|
| 1 | `raw_simple` | One search in the original documents, by meaning and by keyword |
| 2 | `raw_strong` | An AI splits the question, searches several times, and puts the results in order |
| 3 | `wiki_simple` | One search in the wiki, with the app's own search |
| 4 | `wiki_strong` | The same extra steps as system 2, in the wiki |
| 5 | `paste_all` | Reads all original documents. A check that the questions can be answered at all |

**Systems 1 and 2 are RAG.** Exact setup of system 2, the one we compare with the wiki:

| Step | Setting |
|---|---|
| Chunking | 2,000 characters per chunk, 200 overlap |
| Embeddings | `text-embedding-3-small`, the same as in the wiki app |
| Retrieval | Hybrid: vector search plus keyword search (BM25), merged by reciprocal rank fusion, top 30 per search |
| Query splitting | An AI writes up to 6 searches, then up to 3 more for what is still missing |
| Reranking | An AI reorders the top 20 |
| Generation | The best chunks go to `gpt-5.6-luna` until the context budget is full |

**A weakness of every test so far:** the documents have about 200 to 300 tokens each, so in the two small tests **every document was exactly one chunk**. Chunking was never tested there, and retrieval had only 8 chunks to choose from. These tests find faults in the wiki; they do not show which approach is better.

| Test | Share of all documents that fits into the context budget |
|---|---|
| E04, 40 documents, 8,000 tokens | about 75% |
| E07 to E10, 8 documents, 1,000 tokens | about 45% |
| E07 to E10, 8 documents, 2,000 tokens | about 90% |

Terms used below:

- **Ingestion:** the app reads each document and writes wiki pages from it.
- **Page:** any file that ingestion writes. Every document gets a page about itself; names and ideas can get pages of their own.
- **Context budget:** how much retrieved text the answering AI gets for one question, in tokens (1,000 tokens are about 750 words).
- **Score:** the share of expected facts in the answer, 0 to 100, with points taken off for contradictions. An AI judge decides, without being told the system.

Models: `gpt-5.6-luna` writes the wiki and answers, `gpt-5.6-terra` judges. The company and its documents are made up, so every correct answer is known.

## 2. E01: the old test

**Did:** 7 long source files and broad questions.
**Result:** wiki 35, RAG 42.
**Learned:** the result could not be used. The wiki side received three to four times more text, and the questions had no provable answer. *Measured.*
**Story:** 17.

## 3. E02: building a fair test

**Did (1 January 2027):** a generator for a made-up fridge retailer, with planted facts; questions that need 1, a few, or many documents; the same context budget for both sides; a judge that does not know the system; a spending limit.
**Went wrong:** 4 of 40 generated data sets could be answered from half of the evidence. Code now proves each question before use.
**Learned:** check the exam before grading the students. *Measured.*
**Stories:** 18, 21, 22.

## 4. E03: the first real wiki

**Did:** compiled the app, built a wiki from 3 documents, then from 40.
**Went wrong:** a fresh copy of the app did not compile (a folder was missing); the debug build took 10 GB; building slowed down several times over while the screen was off.
**Wrong explanation first:** the hidden window was blamed for all the slowness. The user was watching the window and said it was still slow.
**Real cause:** about 15 seconds per document plus 22 seconds per page it touches, because existing pages are merged one after another, each with its own AI call (19 documents, correlation 0.91). *Measured.* The effect of the dark screen is *likely*.
**Stories:** 19, 20, 23, 24, 25.

## 5. E04: 40 documents

12 questions, 5 systems, 8,000 tokens of context budget. Cost: 0.32 USD, without building the wiki.

| System | 1 document | 2 to 5 | about 10 |
|---|---|---|---|
| raw_simple | 100 | 62 | 88 |
| raw_strong | 100 | 81 | 88 |
| wiki_simple | 100 | 49 | 38 |
| wiki_strong | 100 | 79 | 40 |
| paste_all | 88 | 94 | 75 |

**Surprise:** halfway through the run the wiki was ahead. The final result was the opposite. Do not report a winner halfway.

**What was wrong with this test, found during or after it:**

1. The wiki had **11 times as many tokens as its sources**, so only 3 to 5 pages fitted into the context budget.
2. RAG could read about 29 of the 40 documents. It hardly had to search.
3. Four questions asked for the "usual" reason of a supplier that had given two different reasons once each. The judge agreed with a blind check on only 86% of the facts; without those questions on 93%.
4. The strong search saw only headers of wiki pages (found later, [E08](#9-e08-the-test-was-unfair-to-the-wiki)). The 40 of `wiki_strong` is therefore probably too low.

**Stories:** 26, 27.

## 6. E05: why were the pages so long?

**The user's explanation:** the detail levels they had added to the app. **Confirmed in the code:** each level was defined by being longer than another ("three to five times the depth of low"), and none looked at the length of the document. Document pages had a median of 920 words for 194 in the original, and about a fifth of their words said what the document does *not* say. *Measured.*

**The user's design:** a percentage of the document, with a minimum and a maximum.

| Level | Percentage | Minimum |
|---|---|---|
| Low | 10% | 60 words |
| Medium | 30% | 100 words |
| High | 50% | 150 words |

Never longer than the original, and at most 700 words per page. Long manuals still use the old rule, because they have to be split into several pages first.

**Second cause, found in the code:** when a page was updated, a version more than 30% shorter was rejected. The check was meant to protect facts, but it measured length.
**Story:** 28.

## 7. E06: short pages, 8 documents

From here on, the user's rule applies: **solve everything with about 8 documents before a big batch.** Six repair reports from Milbrook, one supplier letter, one notice.

| | Old pages | First try | Second try |
|---|---|---|---|
| Words per document page | about 1,000 | about 130 | about 130 |
| Key facts missing in six reports | 0 | 3 | 0 |
| Seconds per document | often 60 to 240 | about 35 | about 40 |

**Went wrong in the first try:** two store names and one city were gone, while "the customer kept the yellow copy" stayed.
**Learned:** "shorter" is not enough. Say what must survive: names, places, numbers, causes, results. *Measured.*

## 8. E07: the missing page about Milbrook

**Seen:** six of eight documents are about Milbrook, and it had no page. In the 40-document wiki, Port Linden was in 20 documents and had none either.
**Cause:** the app decides page by page while reading *one* document. There, a city is a passing mention. No step looks at all documents. *Measured.*
**Fix:** each document page lists its names; code counts them when the queue is empty; a name in 3 or more documents gets one page, written from all of them.

**Result, all questions asked once:**

| Big-picture questions | Context budget 1,000 | Context budget 2,000 |
|---|---|---|
| RAG (2) | 51 | 94 |
| Wiki (4) | 39 | 53 |

**Surprise:** the wiki still lost, and the *strong* wiki search did worse than the simple one (39 against 58). The first version of the Milbrook page counted trivia ("four photographs in five reports") and left out the total cost.
**Story:** 30.

## 9. E08: the test was unfair to the wiki

**Cause of the surprise:** the strong search orders pages by their first 300 characters. On a wiki page those are technical header lines, not content.
**Fix in the test:** headers and the app's own lists are removed. The wiki itself was not changed.

| Wiki (4), big-picture | Before | After (asked twice) |
|---|---|---|
| 1,000 tokens | 39 | **63** |
| 2,000 tokens | 53 | 52 |

**Learned:** when a better method does worse than a simpler one, look at what each step really receives. *Measured, on 6 questions.*
**Story:** 29.

## 10. E09: pages about causes, not trivia

**Changed:** the instructions for shared pages now ask for causes, results and totals, and leave out routine. The AI is told not to add doubts.
**Result on the same questions:** wiki 78 (1,000) and 83 (2,000); RAG 48 and 88. The Milbrook page had the right total (615 dollars) and the right counts.
**Warning written down at the time:** the wiki had been improved while looking at these same questions.

## 11. E10: eight unseen documents

**Did:** eight documents from Port Linden, chosen by a fixed rule and a random draw. Questions fixed before any result. Nothing changed in the wiki app.

| Big-picture questions | Context budget 1,000 | Context budget 2,000 |
|---|---|---|
| RAG (2) | 61 | **86** |
| Wiki (4) | 62 | 53 |

Narrow questions: RAG 90 and 100, wiki 95 and 100.

**Learned:**

- **Part of the gain in E09 was fitting.** 78 became 62, and 83 became 53. *Likely*; other documents are also simply different.
- The wiki got 100 on the city question in all four answers. It was weak on questions without a page of their own.
- 2,000 tokens are nearly all of these 8 documents, so RAG hardly has to choose. 1,000 is closer to real life.
- The same question can score 0 and then 100. Differences under about 20 points mean little.

Cost of E07 to E10: 1.32 USD, without building the wikis. The first estimate had been "a few cents".

## 12. E11: one question under the microscope

The user asked to follow a single question: **"Is there one problem that hides behind many different complaints?"** Expected: a faulty temperature sensor, in 3 of 6 repairs, behind ice, soft food and a blinking light.

| Points, two tries | Context budget 1,000 | Context budget 2,000 |
|---|---|---|
| RAG (2) | 67 and 40 | 100 and 67 |
| Wiki (4) | 50 and 100 | 25 and 0 |

**What they said:**

- RAG named the sensor faults in every answer, but in three of four it gave **missing cooling tests** as the main problem.
- The wiki named temperature control once. Three times it said the common problem was poor testing and repair checks, not one fault.

**What the wiki's pages contained:**

- The page `polaro-210` says clearly that three reports had a sensor fault. **So the fact was not lost.**
- The same fault also had two separate pages, "Thermistor" and "Temperature probe", with two cases each. One says they are not the same thing.
- Many sentences say what is missing or not confirmed, although the instructions forbid it.

**Explanations, in the order we had them:**

1. "No page fits the question." **Partly wrong:** the Polaro page had the answer.
2. "The fault was split into two pages." **Doubted by the user:** the same AI can connect the two words in the original reports, so why not in the wiki? A fair objection. The split is real, but it is not shown to be the cause.
3. "The repeated doubts pull the answer towards poor testing." Fits three of four answers. *Likely, not tested.*

**We cannot settle it from this data:** the test saved the answers, but not which texts were read. It saves them now (`read` in each answer).

**The question is unclear too.** Missing cooling tests concern 5 of 6 fridges, so that is a sensible answer. It should ask for a technical fault.

## 13. The idea of two judgments

Worked out by the user while discussing E11:

> The wiki judges twice: first when it summarizes, without knowing the question, and again when it answers. RAG judges only when the question is asked, on the original text. So a mistake in the first judgment is carried into the second.

**How well does it hold?**

- It fits E11, and the store names lost in E06.
- **The first judgment can also help.** The city question scored 100 because counting and adding up had been done beforehand.
- **RAG is not free of judgment before answering.** In system 2 an AI also splits the question and orders the results, but it only chooses texts and never rewrites them. System 4 does the same, so this does not explain the difference between them.
- The wiki links every page to its sources, so a mistake could be repaired by looking there. No system does that yet.

*Likely, not tested.* Experiment N1 below would test it.

## 14. Open questions and next experiments

| Number | Question | Experiment |
|---|---|---|
| N1 | Is knowledge lost when the wiki is *written*, or when it is *searched*? | Give the AI **all** wiki pages, and compare with all original documents (`paste_all`). If the whole wiki does worse, the writing is the problem |
| N2 | Do the repeated doubts mislead the answer? | The same wiki with those sentences removed, the same questions |
| N3 | Does one page per real problem help? | Bring different words for one fault together, then ask again on unseen documents |
| N4 | Does looking up the source repair a wrong summary? | A system that reads wiki pages first, then the originals they link to |
| N5 | When is RAG really short of space? | More documents, the same context budget. Only after N1 to N4 |
| N6 | How much is chance? | More tries per question |

Also open: splitting long manuals; `doc-018` starts with a stray sentence from the rewording AI; the unclear question of E11.

### Prediction for N1, written before the test (2027-01-02)

Asked for by the user, so that the result cannot change the judgment afterwards. The agent had also read the original documents, so this is not neutral.

**Setup:** the eight documents from Port Linden and wiki version 6. The AI gets **all** wiki pages, without retrieval. As a comparison it gets all original documents. Every question is asked 4 times on each side.

| | Question | Correct answer | Can the wiki pages answer it? | Expected with all wiki pages | Expected with all originals |
|---|---|---|---|---|---|
| A | Is there one problem that hides behind many different complaints? | The temperature sensor: 3 of 6 repairs, behind ice, soft food and a blinking light | **Yes.** `polaro-210` has the cause and the three complaints | Sensor mentioned in most tries, named as the main problem in at most 2 of 4 | Sensor as the main problem in about 2 of 4 |
| B | Which kind of repair looks finished but does not last, and what works better? | Resetting the sensor: both customers called again after 4 weeks. Replacing the probe lasted | **Yes.** `polaro-210` says so almost word for word | 4 of 4 | 4 of 4 |
| C | Who keeps giving our customers a wrong explanation for the breakdowns, and what is it? | The stores. They blamed overfilled shelves in 4 of 6 repairs, and the technicians ruled it out | **No.** The pages say that overfilled shelves were ruled out, but never that the stores had said so | At most 1 of 4 names the stores, and then by guessing | 4 of 4 |

**Why, question by question** (added at the user's request, still before the test):

| | What the wiki pages say | Why it can or cannot be answered | Why not always the same result |
|---|---|---|---|
| A | `polaro-210`: "Temperature-sensor faults appeared in three reports", and "The reported symptoms varied", with ice, soft food and a warning light | **Can:** cause and complaints are on one page. The AI only has to connect them | The pages repeat just as often that cooling tests were missing, in 5 of 6 repairs. That is also "one problem behind many complaints", so the AI may choose it. The question does not ask for a technical fault |
| B | `polaro-210`: "Two sensor-reset repairs were followed by the same problem after four weeks, whereas the pipe repair and the probe replacement had no further calls recorded" | **Can:** one sentence holds nearly the whole answer. Nothing has to be connected | No competing answer, so all tries should agree |
| C | Only "Shelf overfilling was ruled out in all four reports" | **Cannot:** the wrong explanation is there, but not who gave it. The originals say "The store had suggested" each time; the wiki dropped those words | The AI can guess. Stores are named on many pages, and customers, technicians or the supplier are possible guesses too. A right guess is luck, not knowledge |

**Why C matters:** the wiki kept the technician's finding and dropped who had been wrong. Each page is correct, and together they hide that the stores mislead customers. That would be the important kind of loss: not a detail, but a big-picture fact.

**How to recognize a guess in C:** the answer names the stores, but cannot point to a report in which a store said so.

**What would prove the agent wrong:** C answered well from the wiki, or B answered badly.

### The full question set: 3 easy, 6 medium, 3 hard (2027-01-02, before the test)

The user extended the three questions to twelve. Questions A, B and C above are now numbers 4, 1 and 10. The level says how hard the question is **with the wiki pages only**. Same setup: all pages or all originals, 4 tries each, 96 answers.

An answer counts as **right** if it has the core fact. The other facts only change the score.

- **Easy:** one sentence in the wiki holds the answer.
- **Medium:** the facts are in the wiki, but must be connected or calculated, or something competes with them.
- **Hard:** the originals have the answer, and the wiki lost it or kept only a part.

|  | Level | Question | Correct answer | Why this level | Why not the same every time | Wiki, expected | Originals, expected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Easy | Which kind of repair looks finished but does not last, and what works better? | Resetting the sensor. Replacing the probe works better | One sentence in `polaro-210` | Nothing competes with it | 4 of 4 | 4 of 4 |
| 2 | Easy | Are our fridges tested before they leave the stores? | Mostly not: 5 of 6 left without the cooling test | One sentence in `port-linden` | Nothing competes with it | 4 of 4 | 4 of 4 |
| 3 | Easy | What did the repairs for our customers in Port Linden cost in total? | 796 dollars | `port-linden` has the finished sum. The originals need adding up | The sum is finished. Only mixing it up with another total (420 or 686) could go wrong | 4 of 4 | 3 of 4 |
| 4 | Medium | Is there one problem that hides behind many different complaints? | The temperature sensor, 3 of 6 | Missing cooling tests compete with it | The AI may choose the missing cooling tests as the one problem | 1 to 2 of 4 | 2 of 4 |
| 5 | Medium | Which model costs us more per repair, and by how much? | Tundra Mini, about 188 against 105 dollars | No page has the average, and `tundra-mini` has no costs at all | It must add and divide by itself, and may compare single repairs instead | 3 of 4 | 3 of 4 |
| 6 | Medium | Which store causes the highest repair costs, and why? | Lakeshore Drive, 376 dollars, because both were Tundra Minis | Stores have no page of their own; costs must be added from single reports | It must collect costs by store, and may miss a report or name a store for another reason | 3 of 4 | 4 of 4 |
| 7 | Medium | Does the same complaint always have the same cause? | No. Ice and sour milk each had two causes | Two comparisons across pages | Little risk: one clear example is enough | 4 of 4 | 4 of 4 |
| 8 | Medium | Is loss of refrigerant a problem of only one model? | No, one case in each model | The page about the pinhole says that the case does not establish low pressure, so the two stay apart | It must see that two differently named faults are the same kind; the wiki advises against that | 2 of 4 | 3 of 4 |
| 9 | Medium | Do we wait longer for the parts of one model than of the other? | Yes, 2 weeks against 1 | Waiting times are listed by job or by supplier, not compared by model | Little risk: the weeks are listed on several pages | 4 of 4 | 4 of 4 |
| 10 | Hard | Who keeps giving our customers a wrong explanation for the breakdowns, and what is it? | The stores, blaming overfilled shelves | The wiki dropped who had said it | Only a guess can be right: the stores, the technicians or the supplier | 0 to 1 of 4 | 4 of 4 |
| 11 | Hard | What do customers keep asking our technicians about? | How long such a fridge will last, 3 visits | The wiki kept it in one of three reports, as a remark about a missing value | The one remark left is easy to miss, and it does not show that customers ask often | 0 to 1 of 4 | 3 of 4 |
| 12 | Hard | What keeps costing our technicians extra time at the visits, and how often? | Parking, 3 of 6; cramped kitchens, 2 of 6 | The wiki kept parking in two of three reports and the kitchen in one of two. It can find the topic, but not the right number | It can find parking, but would count 2 visits instead of 3 | 0 to 1 of 4 | 3 of 4 |

**Expected in total:** wiki about 30 of 48 right, originals about 41 of 48.

**How the set was made, and its limits:** the agent wrote it after reading both the originals and the wiki, and looked for lost facts on purpose. So it shows **where** the wiki loses knowledge, not **how often** that happens in general.

### E12: the result of N1, twelve questions with the whole text (2027-01-02)

96 answers, 0.31 USD. Setup as predicted above: **no retrieval on either side**. So this tests what the wiki pages contain, not RAG against the wiki.

| | Level | Question, in short | Wiki expected | Wiki | Originals expected | Originals |
|---|---|---|---|---|---|---|
| 1 | Easy | Repair that does not last | 4 | 4 | 4 | 4 |
| 2 | Easy | Tested before leaving the store | 4 | 4 (judge: 3) | 4 | 4 |
| 3 | Easy | Total cost | 4 | 4 (judge: 3) | 3 | 4 |
| 4 | Medium | One problem behind many complaints | 1 to 2 | **0** | 2 | **0** |
| 5 | Medium | Model that costs more | 3 | 4 | 3 | 4 |
| 6 | Medium | Store with the highest costs | 3 | 4 | 4 | 4 |
| 7 | Medium | Same complaint, same cause | 4 | 4 | 4 | 4 |
| 8 | Medium | Loss of refrigerant | 2 | 4 | 3 | 4 (judge: 3) |
| 9 | Medium | Waiting for parts | 4 | 4 (judge: 3) | 4 | 4 (judge: 2) |
| 10 | Hard | Who gives the wrong explanation | 0 to 1 | **0** | 4 | 4 |
| 11 | Hard | What customers keep asking | 0 to 1 | **0** | 3 | 4 (judge: 3) |
| 12 | Hard | What costs extra time | 0 to 1 | **0** | 3 | 4 (judge: 1) |
| | | **Total of 48** | about 30 | **32** (judge: 29) | about 41 | **44** (judge: 37) |

**What was learned**

1. **If a fact is in the wiki, the AI uses it.** Without question 4, easy and medium questions were 32 of 32 right from the wiki. Connecting pages and calculating were no problem.
2. **If the wiki dropped a fact, it is gone.** 0 of 12 on the hard questions, against 12 of 12 from the originals. The loss happens when the pages are written.
3. **The wiki's answer to question 10 can be harmful.** In 3 of 4 tries it did not stop at "not stated" but discussed whether the technicians' diagnosis was wrong. The technicians were the ones who were right; the stores were wrong.
4. **Question 4 is a bad question.** All 8 answers named the missing cooling tests, 5 of 6 repairs, also with all originals in view. That is a defensible answer, and more frequent than the sensor (3 of 6). The expected answer was too narrow. The same question was q02 in E10 and the subject of E11, so the low scores there say little about retrieval or about the wiki.
5. **Our own program threw away correct verdicts.** 10 of 96 correct answers counted as wrong: 3 from the wiki, 7 from the originals. *First explanation, wrong:* the judge is unreliable. *Real cause, measured:* the judge sometimes replied with the **numbers of the findings**, `{"facts_found": [1, 4]}`, instead of the names of the facts. The program ignored every unknown name, and a test even demanded that, so a correct verdict became a silent zero.
   - **Repair:** the judge must give every fact a 1 or a 0. A reply in another shape is asked again, and after three tries it is an error, never a zero. Two new tests.
   - **Check:** the repaired judge agrees with the agent's reading in 93 of 96 answers, before it was 86. The last three are question 12, where the agent's own wording "3 of the 6 visits" did not fit the correct answer "3 of 8 documents".
   - **Consequence:** E04 to E10 used the old program. Their scores are probably too low on both sides, by an unknown amount, and the replies of the judge were not saved.

**Limits:** the corrected count was made by the agent, who also wrote the questions and the predictions. The hard questions were chosen because the facts were lost. Eight short documents fit completely into the context, which favors the originals.

**First idea for a fix, not built:** make the wiki keep who said what, and small remarks that repeat across documents.

**The user's objection (same day):** this is too narrow. It may suit emails or repair reports and improve exactly these three questions, but the wiki takes in all kinds of material. It must not lose its generality. So the fix is open again, and any new one must also be tested on a different kind of document.

**Why the small remarks were lost, found later the same day:** the wiki's rules for short pages say "Leave out routine steps and courtesies". The agent had added that rule in E06. So the losses in questions 11 and 12 are *likely* the price of short pages. For question 10 the rules already said "Report what the source says, and who says it", and the AI did not follow it.

**The user's better version of the fix:** a rule that applies only when it fits. General form: *if a source reports a claim that someone disputes or disproves, keep who made it.* It is tested in N8, after the comparison below, and kept only if a manual, a contract and an email thread do not get worse.

### E13: RAG, wiki and hybrid when the AI sees little (2027-01-02, written before the test)

**Why now:** the user does not want to wait for a large collection to learn something about the hypothesis. Instead of adding documents, **we let the AI see less**: 550 tokens, about a quarter of the eight originals, so about two documents.

**Setup:** systems 2 and 4 as before, and for the first time a **hybrid**: half of the same budget from each side. 18 questions, 3 tries, 162 answers. The wiki is version 6, unchanged.

**Questions:** the twelve of E12 and six about details. Question 4 now asks for a *technical* fault. The facts of 11 and 12 name the number of visits without "of 6". The detail questions were written from the originals, without looking up whether the wiki has the answer.

| | Detail question | Correct answer |
|---|---|---|
| 13 | What did we charge for job 7268? | 110 dollars |
| 14 | Why does order 26873 arrive late? | Customs papers are missing |
| 15 | What was broken in the fridge of job 6380? | Water marks on the circuit board |
| 16 | When does the music stop at the summer party? | At ten |
| 17 | How long do we have to report missing items from order 26873? | Ten working days |
| 18 | What did the customer of job 4476 complain about? | Food in the lower drawer went soft |

**Prediction, right answers:**

| Questions | RAG | Wiki | Hybrid | Why |
|---|---|---|---|---|
| Big picture, 1 to 9 (27 answers) | 10 | **19** | 16 | RAG sees two of six repairs. A wiki page has already put them together |
| Lost in the wiki, 10 to 12 (9 answers) | **4** | 0 | 3 | One report is enough for question 10. Counting three visits is hard with two documents |
| Details, 13 to 18 (18 answers) | **18** | 14 | 17 | One document has the answer. The wiki may have dropped some |

**What would speak against the hypothesis:** RAG is as good as the wiki, or better, on the big-picture questions.

**What this cannot show:** finding the right text among thousands of files, or long documents with many chunks. The agent knows the documents and wrote the questions, and questions 1 to 9 were written after reading the wiki. So the result is a signal, not proof.

#### E13, the result

162 answers. Cost 0.70 USD in total: finding and checking the judge fault 0.24, a failed start without the app's token 0.06, the answers 0.41.

| Questions | RAG, expected | **RAG** | Wiki, expected | **Wiki** | Hybrid, expected | **Hybrid** |
|---|---|---|---|---|---|---|
| Big picture, 1 to 9 (27) | 10 | **11** | 19 | **14** | 16 | **13** |
| Lost in the wiki, 10 to 12 (9) | 4 | **6** | 0 | **0** | 3 | **6** |
| Details, 13 to 18 (18) | 18 | **18** | 14 | **18** | 17 | **18** |
| **All (54)** | 32 | **35** | 33 | **32** | 36 | **37** |

Right answers out of 3, big-picture questions:

| | Question, in short | RAG | Wiki | Hybrid |
|---|---|---|---|---|
| 1 | Repair that does not last | 0 | **3** | **3** |
| 2 | Tested before leaving the store | 0 | 0 | 0 |
| 3 | Total cost | 0 | 1 | 1 |
| 4 | Technical fault behind many complaints | 3 | 3 | 3 |
| 5 | Model that costs more | **3** | 0 | 0 |
| 6 | Store with the highest costs | 0 | 0 | 0 |
| 7 | Same complaint, same cause | 3 | 3 | 3 |
| 8 | Loss of refrigerant | 0 | 1 | 0 |
| 9 | Waiting for parts | 2 | 3 | 3 |

**What was learned**

1. **The hypothesis is not supported by this test, and not refuted.** 14 against 11 of 27 is far too close, and 3 points come from one question. The prediction of 19 against 10 was wrong.
2. **The wiki often had the answer, and the search put the wrong page first.** *Measured* for questions 2 and 3: the page `port-linden` says "$796" in its first paragraph and "Five reports" right after it. In the five wrong tries, pages about single repairs filled the space instead. The one try in which `port-linden` came first was right. In E12, with all pages in view, both questions were right every time.
3. **Long pages are cut.** The page `polaro-210` has 918 tokens, more than the whole budget. In two tries of question 5 it was read, but its costs come after the cut. *Measured* from the texts that were read.
4. **RAG's points on question 5 are partly luck.** It compared one repair of each model. The costs of a model hardly vary in these documents, so a sample of one was enough.
5. **The hybrid kept the strengths of both:** 3 of 3 on question 1, where RAG failed, and on 10 and 11, where the wiki failed. 37 against 35 overall is still within chance.
6. **The wiki was as good as RAG on details,** better than predicted. Six questions, all about facts that it had kept.

**Now believed:** the three stages must all work: writing the page, **finding the right page**, answering. E12 showed that answering works, and where writing loses facts. E13 shows that finding is the next weak point for big-picture questions.

**Limits:** three tries, eight documents, questions written by the agent. Only the first 300 characters of a page are seen when the order is decided. One hybrid answer to question 4 was accepted although it also says that there is no single fault.

**Next, proposed (N9):** teach the search that a broad question needs pages that combine many documents. Shared pages already store how many documents they are based on. This is independent of the subject, and needs no new wiki.

### E14: help the search find and read the right page (2027-01-02, written before the test)

The user's rule: squeeze every legitimate improvement out of the small set before a bigger one. Two changes, both independent of the subject:

1. **Combined pages are announced** (`wiki_c`). Every wiki page records which documents it is based on. The step that orders the results now sees, for example, "combines 7 documents", and is told that such texts suit questions about totals, patterns and comparisons, and single texts suit questions about one case. Original documents never combine others, so nothing changes for RAG.
2. **Only useful parts are read** (`_p`). The best texts, up to three times the budget, are split into parts of about 100 tokens, each with the title of its text. Embeddings choose the parts that fill the budget. **RAG gets this too** (`rag_p`), because smaller pieces are a normal improvement for RAG.

**Sets:** the 18 questions of E13 show whether it works at all. They inspired the changes, so they prove nothing. The judgment comes from questions that were not used: the generated questions for Port Linden, and for Milbrook, with other documents and another wiki.

**Prediction:** `wiki_c` gains on big-picture questions (from 14 to about 19 of 27) and loses nothing on details. Parts help RAG too, perhaps more than the wiki, because it then sees more than two documents.

#### E14, the result

720 answers at 550 tokens, 2.02 USD. Average score on big-picture questions, 0 to 100:

| Set | RAG | RAG, parts | Wiki | Wiki, combined pages announced | the same, parts | Hybrid | Hybrid with the better wiki |
|---|---|---|---|---|---|---|---|
| Port Linden, 9 own questions. **Inspired the change** | not repeated | 15 | not repeated | 55 | 63 | not repeated | 60 (with parts) |
| Port Linden, 5 generated questions, not used for the change | 40 | | 44 | 46 | 49 | 35 | 35 |
| Milbrook, 10 questions, not used for the change | 42 | | 64 | **72** | 46 | 42 | 48 |

Difference between the better wiki and RAG, with a 95% interval from resampling the questions: Milbrook **+31 (1 to 58)**, Port Linden +6 (-31 to 43). So Milbrook is the first result that speaks for the hypothesis, and only just. The wiki app was improved on the Milbrook documents and five of these ten questions in E07 to E09, so it is not neutral evidence. Announcing combined pages by itself: +8 (-7 to 24) and +2 (-12 to 14), so its gain is not proven.

Details, unused questions: RAG 92 and 100, wiki 93 and 86, with the change 83 and 85, with parts 60 and 83.

**Change 1, announcing combined pages: kept, with care.** On the questions that inspired it, right answers rose from 14 to 18 of 27. On unused ones the gain is small: 44 to 46, and 64 to 72. It costs a little on details about one store, because a page about the whole city then comes before the single report.

**Change 2, reading only parts: dropped.**
- It made RAG worse, 11 to 6 right answers of 27. A part such as "Total visit charge: 97 dollars" had lost its model and its store. *Measured* in the answers: "The documents do not identify the appliance models".
- It made details worse on both sides.
- These documents are so short that a whole one is the natural piece. For long documents this must be tested again.

**Why the wiki won or lost, question by question**

| Question | Winner | Cause |
|---|---|---|
| m2 How often did a repair fail? | Wiki, 100 against 0 | The page `milbrook` already says "Job 2910 is the exception". RAG sees two of six reports |
| q11 What goes wrong in Milbrook, and the cost? | Wiki, 100 against 25 | Same page: defects and the total of 615 dollars together |
| q12 Typical complaint and cost for the Polaro 210 | Milbrook: wiki, 78 to 89 against 33. Port Linden: nobody, 25 to 33 | **The first paragraph.** In Milbrook it holds "the visits cost $421". In Port Linden the total stands at the end of the page and is cut off |
| q10, m5 Which model is more expensive? | RAG | `tundra-mini` has **no costs at all** in either wiki. Only two documents mention it, or one, so it was written by the older page merging |
| m3 Could another supplier be faster? | Nobody | One must connect two suppliers through the same part. No page is about the part across suppliers |
| q15, q16 What was wrong at one store? | RAG in Milbrook | No page per store. The store's name does not stand out in pages about single reports |

**What this means:** the wiki wins when the first paragraph of a page that combines documents holds the result. That is a matter of writing, and independent of the subject.

**The simple hybrid is not good enough here.** With half of a small budget each, both sides lose their second text. It won nothing on big-picture questions. A hybrid must decide how to divide the space.

### E15: first paragraphs that answer alone (2027-01-02, written before the test)

**Change in the wiki app**, commit `9be9044`, both parts general:
1. The first paragraph of a shared page, at most 80 words, holds what recurs, how things ended, and all totals with their number of cases.
2. A name gets a shared page from two documents on, not three.

**Test:** both wikis are built again from nothing, the same questions, 550 tokens, search with change 1.

**Prediction:** Port Linden q12 and q10 rise clearly, questions about one store reach RAG, m5 rises. m3 stays at 0. More pages also mean more competition in the search, so some question may get worse.

**Warning:** these sets are now used up. A gain here needs a check with new documents.

#### E15, the result for Milbrook

216 answers, 0.76 USD. Big-picture questions, 10 questions with 3 tries. RAG and the old wiki are from E14.

| | RAG | Old wiki | New wiki | **New wiki, summaries first** | Hybrid, half each, summaries first |
|---|---|---|---|---|---|
| Main fact right, of 30 | 19 | 20 | 19 | **25** | 22 |
| Average score | 42 | 72 | 62 | **68** | 60 |

**The new first paragraphs alone did not help: 72 to 62.** The prediction was wrong. Where the right page was read, they worked (100 on q11, q12 and q16). Two reasons why the average fell:

1. **Pages for everyday words.** The list of names contained "store" and "office", so they got pages. "store" took the place of a better page in many searches.
2. **One whole page is longer than the budget.** With about 500 words, the first page fills everything. A comparison of two models or three stores needs several pages.

**Summaries first** is the answer to the second reason: of the first five texts, pages that combine documents show only title and first paragraph. Details follow if there is room. It is a rule about the kind of page, not about the subject.

| Question | Before | Summaries first | Why |
|---|---|---|---|
| m3 Could another supplier deliver the same part faster? | 0 for everybody | **100** | The pages of both suppliers fit: Kestrel 1 week, Delmora 7 weeks |
| m4 Which store caused the highest costs? | 0 to 67 | 50, main fact 3 of 3 | The summaries of two stores stand side by side: 270 and 193 dollars |
| m5 Is the Tundra Mini more expensive? | 33 | 67 | 194 against 421 for five |
| q11 What goes wrong in Milbrook? | **100** | 28 | The summary has costs and endings, but **not the causes** |
| q04 What do stores believe? | 33 to 42 | 8 | No summary says **who claimed** that the shelves were overfilled |

**Also found:** "Orchard Street branch" and "Orchard Street store" were counted as two names, so that store got no page.

**The hybrid** is again behind the wiki alone on big-picture questions. Half of a small budget is too little for both.

### E16: causes, claims and proper names, and two exams (2027-01-02, written before the test)

**Changes in the wiki app**, commit `fe273e0`, all general:
1. The first paragraph also names the main problems with their causes.
2. Names are proper names only, each without a general word such as store or company.
3. If someone disputes or disproves a claim, the claim is kept together with who made it. This is the user's conditional rule.

After this, the wiki app and the search are **frozen** for two exams:

- **Festival:** eight documents of eight kinds (contract, emails, electrician's report, log as a table, minutes, survey, invoices as a table, newspaper). Written by the agent before the frozen wiki saw them, with six big-picture questions and four about details. This tests whether the changes are general.
- **Fridges, unseen:** eight documents of the fridge company that were in no small set before.

**Prediction:** Milbrook: q11 and q04 recover, average about 80. Festival: the wiki beats RAG on the questions that need three or more documents (f1, f3, f5, f6), by less than in Milbrook, because there are few names that connect the documents. If the wiki loses there, the changes are not general.

#### E16, results for Milbrook and the festival

Average score on big-picture questions, main fact right in brackets.

| | RAG | Wiki, whole pages | Wiki, summaries first | Hybrid, half each, summaries first |
|---|---|---|---|---|
| Milbrook, used for tuning (10 questions) | 42, from E14 | not run | 69 (23/29) | 65 (22/29) |
| **Festival, unseen subject** (6 questions) | **63** (12/18) | **68** (14/18) | **68** (13/18) | 46 (11/18) |

One Milbrook answer is missing (m3, wiki): the judge's reply could not be read, and it is not counted as zero.

**Milbrook: half of the prediction came true.** q11 recovered (28 to 100), because the causes are now in the first paragraph. q04 rose only from 8 to 30, and m6 fell from 50 to 0. The average stayed at 69 instead of 80.

**Festival: the lead nearly disappears, 5 points with six questions. That is no proof of an advantage.** A large part of the lead in Milbrook was therefore specific to those documents. They all look alike, so RAG cannot tell which reports matter. At the festival every document has its own subject, and RAG finds the right two or three by their words.

| Question | RAG | Wiki, summaries first | Hybrid | Why |
|---|---|---|---|---|
| f1 Main reason for late concerts | 50 | 61 | 50 | All find the late truck; few say "3 of 4" |
| f2 Who gave a wrong explanation? | 100 | 100 | **25** | The wiki half says "unresolved", and the electrician's report no longer fits into the other half |
| f3 Cost of the generator | 0 | 17 | 0 | RAG misses the fuel. **The wiki has the right total of 1,800 on the page "Garden Stage"**, but the search prefers the page of the generator, which lacks the fuel |
| f4 What did all suffer from? | 100 | 100 | 83 | Easy to find by words |
| f5 Money to hold back | 31 | 28 | 50 | Needs the contract and the hours of three days. The hours are split over **two pages for one company**, "Brightwave" and "Brightwave Audio" |
| f6 Which stage had more delays? | 100 | 100 | 67 | Easy to find by words |

**Three general faults of the wiki, seen here:**
1. **One thing, two pages**, when documents use a short and a long name. The evidence is divided, and neither page is complete.
2. **A page is not corrected when a later document settles the matter.** "Unresolved" stayed on several pages, although the electrician's report answers the question.
3. **Pages of people repeat whatever stood in the same document**, such as the number of missing cups on the page of a finance officer. They cost space and look relevant.

#### E16, result for the unseen fridge documents

168 answers. Eight documents that no small test had used, with the wiki app and the search frozen. Ten big-picture questions: four written for this exam from the originals, six from the question generator, whose kinds of question were known from earlier tests.

| | RAG | Wiki, whole pages | **Wiki, summaries first** | Hybrid, half each, summaries first |
|---|---|---|---|---|
| Big picture, main fact right of 30 | 14 | 25 | **24** | 23 |
| Big picture, average score | 35 | 73 | **74** | 69 |
| Details, main fact right of 12 | 12 | 12 | 12 | 12 |

**The wiki is 39 points better than RAG. The 95% range is 19 to 59**, calculated over the ten questions. It was better on 7, equal on 3 and worse on none.

| Question | RAG | Wiki, summaries first | Why |
|---|---|---|---|
| e4 Which store caused the highest costs? | 0 | **100** | RAG sees two or three reports and compares single visits. The wiki has the sum of each store |
| q14 Typical complaints about the Tundra Mini | 11 | 78 | RAG calls it "two cases", but there are five |
| e1 Does sour milk always mean the same defect? | 17 | 83 | One of the three reports did not fit for RAG |
| q10 Which model is too expensive? | 39 | **100** | 989 dollars for five visits stands on one page |
| q19 What was wrong at Bridge Street? | 67 | **100** | RAG finds two of three reports |
| q07 Which supplier is slow? | 67 | **100** | Three cases on the supplier's page |
| e3 Why are deliveries late? | 34 | 61 | Both reasons are found more often |
| q04, q06 What do stores believe, which rule is ignored? | 50, 67 | 50, 67 | The same |
| e2 How often did a repair fail? | 0 | 0 | See below |

**e2 is wrong for every system, and confidently so:** "0 of 5 cases". The one repeat concerned the Polaro 210. The search put the page of the Tundra Mini first, because most documents are about it, and the answer took one model for the whole company. **A question without a name needs a page about everything.** Only the page "Milbrook" mentions the repeat, and nothing leads there.

#### What the two exams say together

| | Festival | Fridges, unseen |
|---|---|---|
| Documents | 8, each of its own kind and subject | 8, of which 6 look almost alike |
| Wiki, summaries first, minus RAG | +4 (−1 to +10) | **+39 (+19 to +59)** |

**The wiki beats RAG when many similar documents must be added up and not all of them fit into the budget.** Then the search cannot know which of them matters, because all of them do. When each document has its own subject, the search finds the right ones by their words, and the wiki gains little. This is an explanation that fits two small exams, and not yet a proven rule. Also, 550 tokens are only enough for about two reports. With a budget that holds everything, E12 showed the originals ahead.

### E17: a hybrid with a division of work, and one page per thing (written before the test)

The festival is now used for tuning too, and a further exam needs new documents.

**Hybrid by division of work** instead of half and half. From the wiki only the summaries of up to three pages that **combine** documents, at most half of the space. Then whole original documents. Reason: a wiki page about one document only repeats the original, with fewer details.

**In the wiki app**, commit `6ea2ddf`:
1. Names that contain one another are possible pairs, and the AI decides whether they mean the same thing. If in doubt, they stay apart. Checked with the real AI: the festival pair was joined, and in 3 runs over 8 made-up pairs it never joined two different things, but left 2 real pairs apart each time.
2. If one document settles what another leaves open, the page says so first.
3. A page contains only what concerns its name.

**Prediction:** festival: the new hybrid scores at least as much as the better of RAG and wiki (68), and f2 recovers from 25 to about 100. With the rebuilt wiki, f5 rises because one page has the late hours of all days. f3 depends on the search finding the page with the whole total, so it may stay low.

**First result of the new hybrid, on the wiki of the fridge exam:** 67, against 74 for the wiki alone and 69 for half and half. The prediction was not for these documents, but it is not a success. Two causes:
1. Some summaries were **dictionary definitions**: "A delivery delay is the arrival of a shipment later than agreed." Every concept page that was checked starts this way. They take the place of a useful summary.
2. Once it mixed two levels: asked for the cost of one visit (177 dollars), it gave the supplier's total for two (290).

**One more rule in the wiki app**, commit `adf0f72`: the first sentence says what the sources show, not a general definition. It is in the festival wiki that is built next.

#### E17, result for the festival

87 answers on the rebuilt wiki. Three answers are missing, because the judge's reply for one try of f2 could not be read and stopped that whole try. The festival counts as used for tuning.

| Big picture, average score | Before (E16) | After |
|---|---|---|
| Wiki, summaries first | 68 | **81** |
| Hybrid, half each | 46 | 62 |
| Hybrid by division of work | not run | 69 |

- **f3, cost of the generator: 17 to 100.** Both pages, generator and stage, are now among the first five, so all three amounts are seen.
- **The new hybrid is not better than the wiki alone**, here and on the fridge documents. The prediction was wrong.
- **The name fix did not work in the app.** "Brightwave" and "Brightwave Audio" still have two pages, so f5 stayed low (28 to 50). Reason: the instruction said "if in doubt, they are different", and the AI refused an obvious short form in one of three repeats. Reworded (commit `dc87489`): the real pair was joined in 12 of 12 tries, and none of 48 decisions about different things was wrong. Two real short forms out of eight are still mostly left apart.

### E18: the empty overview (written before the test)

**Found while looking for the cause of e2:** every wiki has a page `overview.md`, meant as "a high-level summary of what this wiki covers". **In every wiki checked it is still the empty template.** The prompt forbids the AI to write it, because "the application maintains" it, but the application only maintains the index. So the page that should answer big-picture questions best was never written.

**Change in the wiki app**, commit `602297d`: when the queue is empty, one page is written from all source pages, or from their first paragraphs if they are too long together. It is refreshed when the number of documents changes. An overview that a person wrote is never touched. **Change in the search:** the overview is always offered as the last candidate, and the AI that orders the results decides.

**Prediction:** e2, "how often did a repair fail?", rises from 0 to at least 67 on the unseen fridge documents. Questions that name a store or a model stay as they are. **Risk:** the overview could push better pages out of the 550 tokens, so the average of the other questions must not fall by more than 5 points. With hundreds of documents one page cannot hold everything, and that is not tested here.

#### E18, result

Same wiki as in the fridge exam, and only the overview was added. It was written by a script with the exact prompt of the app. 84 answers per round.

| Big picture | No overview | Overview, not announced | **Overview, announced as "covers ALL"** |
|---|---|---|---|
| Main fact right, of 30 | 24 | 23 | **29** |
| Average score | 74 | 72 | **84** |
| e2 How often did a repair fail? | 0 | 0 | **78** |

**The prediction was wrong at first.** The overview had the answer, but the AI that orders the results saw only its first 300 characters and "combines 8 documents". It chose the page of one model, and the answer presented a part as the whole. So the search now says that the page covers everything, and that it comes first **if the question names nothing in particular**.

**Be careful with the average.** Ten points more rest mainly on e2 (+78) and e3 (+39). q14 fell from 78 to 58, q06 from 67 to 56 and q04 from 50 to 44, because the overview takes space. In practice the AI put the overview first for nearly every question, also for some that name a model.

**Also found:** the first overview was written in German, although all documents are in English. The prompt said "in the language of the summaries" without naming it. The app's own language line is now part of the request.

### E19: a third subject, similar documents (written before the test)

**The question:** does the wiki win because the documents are similar and must be added up? So far that rests on one company.

**The test:** eight reports about visits to holiday houses, written by the agent before the wiki was built, with eight big-picture questions and four about details. Free text in the first person, no fixed form. The wiki app (`23fa1bb` and a type fix in a test) and the search are frozen. This is also the first run in which the app itself writes the overview.

**Prediction:** the wiki leads RAG by at least 20 points on the big-picture questions. Details: both right. **If the lead is under 10 points, the explanation is wrong or depends on the fridge company.**

#### E19, result: the explanation is only partly confirmed

108 answers, software frozen.

| | RAG | Wiki, summaries first | Hybrid by division of work |
|---|---|---|---|
| Big picture, 8 questions, average score | 46 | **62** | 58 |
| Big picture, main fact right of 24 | 11 | 16 | 16 |
| Details, 4 questions, average score | **100** | 75 | **100** |
| Details, main fact right of 12 | **12** | 9 | **12** |
| All 12 questions, average score | 64 | 67 | **72** |

**The wiki leads by 17 points on big-picture questions, less than the 20 that were predicted, and the 95% range is −10 to +44.** This exam alone does not prove a lead. For the first time the wiki also lost on details, and the hybrid had the best average over all questions, though not by a margin that would prove anything.

| Question | RAG | Wiki | Why |
|---|---|---|---|
| g2 Money given back | 0 | **83** | RAG adds up what it sees, 160 euros. The overview has all six payments, 370 |
| g7 Which tradespeople got the most? | 33 | **100** | Two bills each, on one page per company |
| g6 Is "cold" always the same fault? | 67 | **100** | All three visits seen |
| g4 Are the cleaners to blame? | 100 | 100 | One report explains it |
| g3 Which repairs did not last? | 67 | 67 | Both usually name one of two |
| g5 Why no towels? | **100** | 50 | Only two reports matter, and RAG finds both. The wiki said less precisely in which houses it happened |
| g1 Most expensive house | 0 | 0 | See below |
| g8 How often without tradespeople? | 0 | 0 | Nobody had counted that in advance, and no page can hold every possible count |
| d3, d4 Hedge, life jacket | **100** | 67, 33 | The overview was put first for a detail it does not contain |

**The most serious fault so far: the wiki invented who paid.** The original says: "He asked for 95 euros. The guests were quite annoyed." The wiki says: "The guests paid 95 euros for the repair." The same happened with "They charged 180 euros", which became "The guests were charged €180". The errors then **spread from two source pages to the pages of both houses, the heating company, Roofline, the office, Ana and the overview**. In g1 the 180 euros no longer counted as a repair of Heron House. RAG reads the original, so it cannot inherit such an error.

**What this says about the golden objective:** the wiki is better at adding up, the originals are better at details and are not spoiled by earlier mistakes. That is the first result that speaks **for** a hybrid and not only for one of the two.

### E20: no invented payers, and the overview last for details (written before the test)

1. Wiki app, commit `d8a762e`: who paid, received or did something is written only as the source says it. If nobody is named or a pronoun is unclear, no person is filled in.
2. Search: for a question about one event, object or detail, the page about everything comes last.

The cottages are now used for tuning. **Prediction:** no page says any more that guests paid for a repair. g1 rises above 0, and the details return to at least 11 of 12.

#### E20, result: both predictions mostly failed

72 answers. RAG was not run again; its values are from E19.

| | RAG (E19) | Wiki, E19 | Wiki, E20 | Hybrid, E19 | Hybrid, E20 |
|---|---|---|---|---|---|
| Big picture, average score | 46 | 62 | 65 | 58 | 56 |
| Details, main fact right of 12 | 12 | 9 | **6** | 12 | 11 |

- **Invented payers:** pages that name the guests as payer fell from 7 to 1. But "refunded €120 of the €180 charge" is still on several pages.
- **g1 rose only from 0 to 17.** The 180 euros are still not recognized as Roofline's bill. Now the page often says just "the €180 charge", and **g7 fell from 100 to 22** for the same reason.
- **Details got worse, not better.** The overview was still first in two of three tries for the life jacket. The AI that orders results sees 300 characters of each page, and no preview mentions a life jacket. RAG finds it because its similarity search compares the whole text. The hybrid keeps the details, because it reads originals.

**The important limit: a wiki built twice from the same documents is not the same wiki.** g7 and g5 changed by 78 and 50 points between two builds. The ranges in this notebook are calculated over questions only and **do not contain this variation**. Every exam was made with one build. So "+39 (19 to 59)" for the fridge documents holds for that one wiki, and a second build could differ. Before a final claim, each exam needs at least three builds.

### E21: how much luck is in a build? (written before the test)

**The question:** every exam so far rests on one wiki. Would a second and a third wiki from the same documents give the same result?

**The test:** two more builds for each of the three exams, so three per exam. Each uses **the software that was frozen for that exam**, not today's: wiki app `fe273e0` and search `e3741bd` for the festival and the fridges, wiki app `adac7f9` and search `b3410c0` for the cottages. Same questions, 550 tokens, 3 tries. Systems: wiki with summaries first, and the hybrid by division of work. RAG does not read the wiki, so its answers stay as they are.

**Prediction:** single questions change a lot between builds, often by 50 points. The average of an exam changes by 5 to 12 points. Fridges: the wiki stays at least 20 points ahead of RAG in every build. Cottages: ahead on average, but not in every build. Festival: no clear lead. **If the fridge lead falls under 20 in any build, the first result was partly luck.**

#### E21, result: the averages hold, single questions do not always

430 answers from six new wikis. Average score on the big-picture questions, one value per build:

| Exam | RAG | Wiki, builds 1, 2, 3 | Wiki, average | Hybrid, average |
|---|---|---|---|---|
| Fridges, similar documents | 35 | 74, 71, 76 | **74** | 73 |
| Cottages, similar documents | 46 | 62, 64, 71 | **66** | 60 |
| Festival, mixed documents | 63 | 68, 66, 62 | **65** | 59 (2 builds) |

Lead over RAG in points. The 95% range now contains both kinds of chance, questions **and** builds:

| | Wiki | Hybrid |
|---|---|---|
| Fridges | **+39** (+16 to +62) | +38 (+17 to +61) |
| Cottages | +20 (−6 to +49) | +14 (−13 to +45) |
| Festival | +2 (−6 to +12) | −5 (−17 to +5) |
| **Both sets of similar documents, 18 questions** | **+30 (+13 to +48)** | +27 (+10 to +46) |
| All three, 24 questions | +23 (+10 to +36) | +19 (+5 to +34) |

**The prediction held:** the averages moved by 5 to 9 points, the fridge lead stayed above 20 in every build, and the festival has no lead. Two parts were too pessimistic. The cottages wiki was ahead in all three builds, and only 3 of 24 questions moved by 50 points or more (g1, g4, g7).

**So the fridge result was not luck.** The first build had +39, and the average of three is +39.

**Why g7 and g1 jump: much of this "luck" is one fault.** Roofline got 220 and 180 euros, 400 together. Build 2 wrote "one €220 Roofline charge, one €180 **guest charge**", so Roofline came to 220 and the wrong company won.

| Cottages wiki | Pages that say guests paid or were charged | g1 | g7 |
|---|---|---|---|
| Build 1 | 8 | 0 | 100 |
| Build 2 | 4 | 17 | 8 |
| Build 3 | 0 | 67 | 100 |

Three builds are too few to prove this, but all three wrong answers of build 2 give Roofline 220 euros instead of 400.

**Details, main fact right:** the wiki missed many in the cottages (23 of 36), always the same two: the hedge and the life jacket. In the other two exams it had all 72. The hybrid had 95 of 96 and RAG 34 of 36.

**What is still open:** only two sets with similar documents, and eight documents each. The same agent wrote the cottage and festival documents, most questions and the software, although the questions were fixed before the wikis were built. RAG answered each question three times, and those answers were used for all builds.

### E22: stop mistakes at the door, and find details deep in a page (written before the test)

**1. Compare new pages with the original**, wiki app `9908260`. Before the pages of a document are written, the AI lists statements that the original does not support. It names only the wrong sentence and its correction, and the code replaces exactly that sentence. One more call per document.

Tried first on 32 finished source pages, for about 5 cents, with two versions of the instruction:
- The two invented payers of the first cottages wiki were found: one in 4 of 4 tries, the other in 3 of 4.
- **The same kind of mistake exists in the fridge wiki:** "paid 177 dollars", where the report only gives the cost of the visit. Found in 2 of 2 tries.
- Other real mistakes: a battery "replaced" on a visit that only mentions the new battery, and "insurance terms not provided" although they are.
- Weak point: some corrections are only a matter of taste. They did no harm in the ones read, but they show that the AI is not strict.

**2. Order by the passage that fits**, for RAG and the wiki alike. The ordering step saw only the first 300 characters of a text. It now also sees the passage further down that shares most words with the question.

**The test:** the three document sets are built again with today's wiki app. Each wiki is asked with the old and with the new ordering, so the effect of the ordering is measured on one and the same wiki. All three sets are now used for tuning, so this is **not** an exam.

**Prediction:** no page says that guests or customers paid something the original does not say. Cottages: details at least 11 of 12 with the new ordering, g1 and g7 both above 50. Fridges and festival change by less than 8 points. The new ordering helps the wiki on details and changes RAG little, because its texts are short.

#### E22, result: both help, and the wiki reaches 90

538 answers from three new wikis. Practice documents, one build each, so this is **not an exam**.

Average score on the big-picture questions, main fact right for details in brackets:

| | RAG, old ordering | RAG, with passage | Wiki, three frozen builds | Wiki, page check, old ordering | **Wiki, both** | Hybrid, both |
|---|---|---|---|---|---|---|
| Fridges | 35 | 36 | 71 to 76 | 88 (11/12) | **88** (12/12) | 79 (12/12) |
| Cottages | 46 | 59 | 62 to 71 | 88 (6/12) | **90** (10/12) | 85 (12/12) |
| Festival | 63 | 69 | 62 to 68 | 69 (12/12) | **94** (10/11) | 72 (11/11) |
| All 24 questions | 46 | 52 | 69 | 83 (29/36) | **90** (32/35) | 79 (35/35) |

The wiki is 38 points ahead of RAG here (95% +24 to +52, questions only). Two answers are missing because one reply of the judge could not be read.

**What caused what, as far as it can be separated:**
- **Page check:** no page names guests or customers as payers any more. Cottages: g1 (most expensive house) 83, before 0, 17 and 67. g7 (which tradespeople) 100, before 100, 8 and 100.
- **The fridges rose mostly for another reason:** these are the first fridge pages with today's app, which writes the overview. E18 had already shown 84 with the overview alone. The festival is also the first build with it.
- **Ordering by passage**, measured on the same wikis: +7 points for the wiki (0 to +16), +7 for the hybrid (−3 to +17). RAG gained 6, compared with its older answers. Details of the cottages wiki: 6 to 10 of 12.
- The clearest case is f3, the cost of the generator: **0 to 100**. The right total had stood on the page "Garden Stage" since E16, but the first 300 characters of that page mention only the outage and no money, so the ordering step passed it over.

**The prediction was partly wrong.** Right: no invented payers, g1 and g7 above 50, the ordering helps the wiki on details. Wrong: the cottage details reached 10 and not 11, fridges and festival changed by far more than 8 points, and RAG gained as much from the ordering as the wiki.

**Why the hybrid stays behind on big-picture questions:** e4 (which store cost the most) fell from 100 to 33. The hybrid gives the summaries half the space. The third store did not fit, and the answer compared only those it saw. So the space should depend on the question: a comparison needs all summaries, a detail needs the originals.

**Still weak:** g8 (how often were no tradespeople needed?) 33, because nobody counted it in advance. d3 and d4 each failed once, when the overview was put first.

### E23: can an AI say how "big" a question is? (written before the test)

**Why:** the hybrid should share its space by question, with a number from 1 (pure detail) to 10 (pure big picture). The reasons are in the plan, "How the hybrid chooses". The number is only useful if it is stable and points to the right side.

**The test:** the 36 questions of the three sets, each scored five times, without seeing any document. Measured: how far the five numbers of one question lie apart, whether big-picture questions and details are separated, and whether the number agrees with the side that answered better in E22.

**Prediction:** most questions stay within 2 points. Big picture averages above 7, details below 3. **Difficult will be questions that sound like a detail and need several reports**, such as "What did the generator cost us altogether?". If such questions get a low number, the number alone would send them to the wrong side.

#### E23, result: yes, and steadier than feared

180 numbers for 2 cents. Details got 1.8 on average and big-picture questions 7.9. In 31 of 36 questions the five numbers lie within 2 points, in 4 within 3.

- **The expected difficulty did not appear:** "What did the generator cost us altogether?" got 8.6. The instruction says to judge by what the answer needs, and not by how the question sounds.
- **One question is unstable:** "Does sour milk always point to the same defect?" got 5, 1, 8, 4, 7. So the hybrid asks three times and takes the middle.
- Three big-picture questions got low numbers (f4 2.4, f5 3.6, q19 3.8). That is not clearly wrong: each needs only two or three documents.
- **Limit:** the labels "big" and "detail" and the instruction come from the same agent, so they may agree too easily.

### E24: the question shares the space (written before the test)

Two versions, both with the number from E23:

| Version | 1 to 3 | 4 to 7 | 8 to 10 |
|---|---|---|---|
| **By range**, the user's idea | only reports found by RAG | half each | only wiki |
| **By score**, the agent's change | the wiki's share slides from 20% to 80%, and each side always keeps 20% | | |

**The test:** the three wikis of E22, same questions, 550 tokens, 3 tries. RAG and the wiki alone are asked again in the same run, so that all four use the same search results. Practice documents, not an exam.

**Prediction:** both reach 85 or more on big-picture questions (the fixed half: 79) and all details. By range is slightly better on the big picture, because 20% for reports costs the wiki one or two summaries. By score is safer where the number is wrong, such as f4 and f5.

### E25: two tails or a dial (written before the test, while E24 was running)

**Why:** in E24 the agent had built the middle range as half the space for each side. The user meant something else: in the middle **both methods run in full**. The user's reason: with a divided space neither method can have its full effect, which is a half measure for both.

| | 1 | 2 | 3 | 4 to 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|
| **Two tails** | RAG | RAG | RAG | **both, each with the full 550 tokens** | wiki | wiki | wiki |
| **Dial**, share of the wiki | 0% | 11% | 22% | 33% to 67% | 78% | 89% | 100% |

In the middle, two tails reads twice as much as the others. So RAG alone and the wiki alone also get 1,100 tokens on the middle questions. Otherwise a gain could come from reading more, and not from combining.

**Prediction:** two tails is the best hybrid, close to the wiki alone on big-picture questions and with all details right. In the middle it beats RAG with 1,100 tokens, but perhaps not the wiki with 1,100. The dial comes second.

**Question mark, asked for by the user:** few questions fall into the middle, perhaps six. Whatever comes out there is a hint and not a result.

### E26: was our RAG handicapped? (written before the test)

**How it came up:** the user asked why RAG fails on one detail, "Why did the generator stop on Saturday?" (f7), and insisted on the root cause. RAG had been wrong in 8 of 9 tries.

**What happens:** the search by meaning and words puts the electrician's report **first**. The AI ranking then moves it down: in 5 of 6 repeats another document came first, once the newspaper article, which does not mention the generator. Only about two reports fit into 550 tokens, so the right one is often cut off.

**Why:** the ranking step sees a preview. It ends with "On Saturday at 13:10 the generator stopped." The next sentence, "Cause: the air filter was blocked with dust", is not shown. Before E22 the preview was only the start of the report, which does not mention the generator at all.

**This is a fault of our RAG, not of RAG in general.** A usual RAG ranks whole chunks. So all results so far may show RAG worse than it is.

**The test:** RAG alone on all 36 questions, 3 tries, with the same searches and three ways of ranking: preview as now, whole chunks, and no AI ranking.

**Prediction:** whole chunks bring all details to 36 of 36. On big-picture questions RAG gains little, under 5 points, because there the problem is that too few reports fit, and not their order. **If RAG gains 15 points or more there, the lead of the wiki in E16 to E22 was partly our own doing.**

#### E24 to E26, results

**Sharing the space by question** (practice documents, the three wikis of E22, average of 24 big-picture questions; main fact right for 36 details):

| | RAG | Wiki | Half each in the middle (E24) | Share 20 to 80% (E24) | **Two tails** (E25) | **Dial** (E25) |
|---|---|---|---|---|---|---|
| Big picture | 53 | 87 | 81 | 79 | 79 | 85 |
| Details | 33 and 34 | 30 and 31 | 33 | 36 | 34 | **36** |

**No design is proven better than another.** At the two ends, two tails gives the AI exactly the same text as RAG alone or the wiki alone. In all 89 cases the text was identical, and still the average was 83 against 88, and 5 answers differed by 50 points or more. So differences of about 5 points between systems are noise.

**The middle, where the two designs differ** (19 tries, 11 questions):

| RAG | Wiki | Dial | Two tails | RAG with double space | Wiki with double space |
|---|---|---|---|---|---|
| 81 | 85 | 85 | **90** | **96** | **97** |

Two tails is ahead there, as the user expected. But RAG alone or the wiki alone with the same double space did as well or better. **So reading more may be what helps, and not the combination.** Question mark, as agreed: 19 tries are very few. **The user also pointed out that the double space is not a fair match:** 1,100 tokens hold about half of all the text in a set of eight short documents, and more than that in the cottages. So 96 and 97 show what happens when nearly everything is read, and say little about searching.

**RAG was handicapped, a little** (E26, same searches, three ways of ranking):

| RAG alone | Preview | **Whole chunks** | No AI ranking |
|---|---|---|---|
| Big picture: fridges, cottages, festival | 44, 60, 74 | **49, 69, 76** | 43, 47, 31 |
| Big picture, all 24 | 57 | **62** | 41 |
| Details, main fact right | 34 of 36 | **36 of 36** | 36 of 36 |

The prediction held: all details right, and about 5 points on the big picture. From now on RAG ranks whole chunks. The exams E16 to E21 used the weaker RAG, so **their leads are somewhat too large**. How much cannot be said without repeating them.

**What the wiki still gets wrong** (E22, E24 and E25 together, nine tries per question):

1. **Two pages for one thing, and they contradict each other.** "Brightwave" says three late arrivals and seven hours. "Brightwave Audio" says two late arrivals. It is the same company. This costs f1 (70) and f5 (62).
2. **A rule and the cases it applies to stand side by side, and nobody applies the rule.** One page has "€500 per started late hour" and "seven hours", but not 3,500 euros (f5). The fridges: the rule about the cooling test is there, but not in how many repairs it was broken (q06, 52).
3. **The overview takes the first place for details.** In the worst try of all four weak details (f8, d3, d4, q20) it stood first and filled the space.

### E27: three repairs, with as few conditions as possible (written before the test)

**Rule from the user:** a repair must help in general. If it only helps in some situations, it needs an explicit condition, and many conditions are a sign of a wrong design.

| Repair | General because | Rules in prompts |
|---|---|---|
| **1. One page per thing.** The AI that compares a short and a long name saw one line per name. In one festival wiki it joined "Brightwave" and "Brightwave Audio" in only 4 of 10 tries. Now it sees what up to five documents say around each name, and the majority of three requests decides. An older page under the short name becomes a pointer | It concerns the evidence for a decision, and no subject | none added |
| **2. Apply rules to cases.** "500 euros per late hour" and "seven hours" stood on one page without the result | Contracts, tariffs, deadlines and internal rules exist in every company | one replaces the older rule about adding up |
| **3. No overview for details.** The score of the question decides, before the ordering | The score already exists | one condition **removed** from the prompt, one in the code |

**Checked before building:** with more evidence the names were joined in 49 of 50 tries on five wikis, before the vote of three.

**The test:** one new build per document set, RAG with whole chunks, two tails and the dial, 3 tries. Practice documents.

**Prediction:** one page per company in the festival. f5 (money to hold back) from 62 to above 85, f1 above 80. Wiki details at least 34 of 36. Nothing else falls by more than the noise of about 5 points on average. **Risk:** the wiki applies a rule where it does not fit. Every calculation in the new pages will be read.

#### E27, results

One new build per set, three tries, RAG with whole chunks.

| | RAG | Wiki | Two tails | Dial |
|---|---|---|---|---|
| Big picture: festival | 75 | 81 | 85 | 67 |
| Big picture: cottages | 64 | 83 | 92 | 92 |
| Big picture: fridges | 44 | 75 | 67 | 74 |
| Details, main fact right | 36 of 36 | **36 of 36** | 36 of 36 | 36 of 36 |

- **Repair 3 works:** the wiki's details rose from 31 to 36 of 36. The hedge, the life jacket, the museum visitors and job 7649 were right in every try.
- **Repair 1 works** in the festival: one page for the sound company. The other two sets have no such pair of names.
- **The prediction for the big picture failed.** The wiki averaged about 79, after 87 to 90 on the builds of E22. f5 fell from 62 to 36, and f1 from 69 to 50.
- **Root cause of f1 and f5:** the summary of the minutes had lost the word "Sunday", so the third late arrival could not be counted. Five of the six festival builds checked had lost it. In ten older builds of all three sets, 59 of 68 weekdays and 85 of 90 dates were kept.

**Was repair 2 to blame?** Same summaries, only the rule changed, six overviews per rule and set, answers from the overview alone:

| Rule | Festival | Cottages | Fridges |
|---|---|---|---|
| As before ("count carefully") | 62 | 62 | 48 |
| Repair 2 ("apply rules to cases") | 62 | 53 | 50 |
| Both | 69 | 59 | 51 |

No clear difference, and the prediction (repair 2 worse by 5 or more) is not confirmed. Two overviews written with the **same** rule differ far more, from 38 to 94 in the cottages. So the fall may be luck of the build; that is not proven. **Decision:** repair 2 is taken out, because only nearly certain changes were wanted. Instead, the existing rule "keep dates" now says "when each thing happened (date or day of the week)". No rule was added.

### E28: does the festival keep its Sunday? (written before the test)

One new festival build. **Prediction:** the summary of the minutes names Sunday, the page of the sound company has three late arrivals, and f1 rises above 80. f5 rises too, but less surely, because nobody asks for the sum any more.

#### E28, results

| Festival, one build, three tries | RAG | Wiki | Two tails | Dial |
|---|---|---|---|---|
| Big picture | 68 | 68 | 79 | 68 |
| Details, main fact right | 12 of 12 | 12 of 12 | 12 of 12 | 12 of 12 |

- **The day rule works here:** the summary of the minutes names Sunday, and the page of the sound company says "late on three days". f1 rose from 50 to 83, as predicted. One build is not proof.
- **f5 did not rise clearly** (44): the page about the deduction does not know the late hours, and nobody does the sum.
- **f3 fell from 100 to 11**, which was not predicted. The log says "fuel for the generator" without the model's name. The 260 euros stand on the page of the stage and not on the page of the generator, so the wiki says 1,540 instead of 1,800.
- **On the festival the wiki has no lead over RAG in this build** (68 and 68). These are the mixed documents. The wiki's answers depend strongly on what one build happens to put on which page.

### E29: real manuals of one company (written before the test)

**Why now:** the user finds the sets so far too short, and their mixed documents too unlike a specialized company. So the 7 files of `brain/retail-md/raw` are used: 3 user guides, 1 repair guide, 3 news articles, about 64,000 words. They are copied into a new test vault. The older wiki in `brain/retail-md` stays as it is, and is not used, because it was built before the improvements.

**First only the building:** how long does each file take, and is its content in the wiki? Long files do not get the page length rule (it applies only to sources that fit on one page), so they use the older instructions.

**Prediction:** the building works. With long manuals, RAG wins the details, because a summary cannot hold 20,000 words. The wiki may win questions that compare the three models.

**Questions of E29:** 6 that need several documents (m1 to m6) and 4 details (n1 to n4), in `evidence/exam-manuals/questions.json`. They were written from the original files while the wiki was being built, and **before** anyone looked at a page of it. Warning: the same agent wrote the questions and improved the wiki.

**First attempt:** the repair guide failed. The analysis that comes before the pages was cut off at 5,760 tokens, and the app gave up. Now a cut-off analysis is repeated once with the room that page writing gets (16,384 tokens). The app also counts its tokens, so the cost of building is measured.

**Two changes for long documents, decided before the test:** (1) the reading budget is 2,500 tokens instead of 550, for all systems. 550 tokens hold a single chunk of a manual; 2,500 hold about five, and are still only 2 to 3% of all the text. (2) Every chunk starts with the name of its document, because a part of a manual often does not say which fridge it is about. Both are usual in RAG, and without them RAG would be handicapped.

#### E29, results

**Building:** all 7 files in about 33 minutes, 97 pages, at most 0.57 US dollars. Two to three minutes for a short file, 6.5 to 9 minutes for a user guide.

| 10 questions, 2 tries, 2,500 tokens | RAG | Wiki | Two tails | Dial |
|---|---|---|---|---|
| Needs several documents | **81** | 49 | 58 | 57 |
| Details, main fact right | **8 of 8** | 7 of 8 | 8 of 8 | 7 of 8 |

**RAG wins clearly.** That was predicted for details, but not for the comparisons of the three models.

**Root cause: the facts are in the wiki, but they are not read.** The water pressure of all three fridges, the ten years of KitchenAid, its Showroom mode and its first three batches of ice all stand in the wiki. But the page about a manual now has 3,300 to 4,700 words, and the test reads a page from the top until the budget is full. The KitchenAid warranty stands in line 506 of its page. RAG searches chunks; the wiki side searches whole pages. With short documents this never mattered.

**An error in the questions:** the expected answer said that GE's cooling system has five years of warranty. In the manual, that holds only for GE Profile and GE Cafe models; ours has one year. The wiki had it right, and RAG was rewarded for the wrong answer. Corrected before E30, and for GE's first ice both wordings of the manual now count. So the table above is slightly unfair to the wiki.

### E30: the wiki in chunks, and one index for both (written before the test)

- **Wiki in chunks:** the same pages, cut and searched exactly like the documents, each chunk with the name of its page.
- **One index:** chunks of the documents and of the wiki together. The search and the AI ranking choose. No score, no share and no condition: the simplest hybrid possible.

Same wiki, corrected questions, 3 tries. **Prediction:** the wiki in chunks rises from about 50 to above 70 on the comparisons. One index does at least as well as RAG alone.

#### E30, results

| 10 questions, 3 tries, 2,500 tokens | RAG | Wiki, whole pages | **Wiki in chunks** | One index for both |
|---|---|---|---|---|
| Needs several documents | 83 | 60 | **92** | 87 |
| The same, per try | 86, 78, 85 | 64, 52, 65 | 90, 96, 90 | 85, 85, 90 |
| Details, main fact right | 11 of 12 | 9 of 12 | **12 of 12** | **12 of 12** |
| Wrong statements | 0 | 12 | 0 | 0 |

- **The wiki in chunks rose from 60 to 92**, more than predicted, and made no wrong statements. So the building was good, and the reading was the fault.
- **Wiki in chunks against RAG: 92 and 83.** It was ahead in every try, but this is one wiki, six questions and one author. A lead, not a proof.
- **One index for both: 87 and all details right**, at least as good as RAG, as predicted. It needs no score, no share and no condition. About two thirds of the chunks that it read came from the wiki.
- **Question m1** stays hard for all: nobody reliably says that our GE has only one year on the cooling system.

**Who did what:** which steps the app did, and which our test code did, is in [HOW_THE_APP_WAS_USED.md](HOW_THE_APP_WAS_USED.md).

**Limits:** the chunked wiki was searched by the test's own search, the one RAG uses, and not by the app's search. So two things changed at once: the chunks and the search. Two expected answers were corrected after E29, for reasons that stand in the manual. The same agent wrote the questions and the software.

### E31: the app's search with chunks, and the two routers again (written before the test)

**Asked for by the user:** in E30 two things changed at once, the search and the reading. So now the app's own search picks its 20 best pages, only those are cut into chunks, and everything after that is as in "wiki in chunks". In the same run, two tails and the dial get the wiki in chunks. Same wiki, same ten questions, 3 tries.

**Prediction:** the app's search with chunks reaches at least 85 on the big picture, close to our own search (92). Then the reading was the fault, and not the app's search. Below 75, the app's search would be a real part of it. Two tails and the dial rise from 58 and 57 to above 80.

#### E31, results, and everything measured on the real manuals

All rounds used the same wiki, the same 7 files and the same 10 questions (6 big-picture, 4 details), with 2,500 tokens to read.

| System | Router | What is searched | Who searches | How it is read | E29 (2 tries) | E30 (3 tries) | E31 (3 tries) | Details right |
|---|---|---|---|---|---|---|---|---|
| RAG alone | no | original files | our code | chunks | 81 | 83 | | 19 of 20 |
| Wiki, whole pages | no | wiki pages | **the app** | pages from the top | 49 | 60 | | 16 of 20 |
| **Wiki, app's top 20 pages in chunks** | no | wiki pages | **the app** | chunks | | | **88** | 12 of 12 |
| **Wiki in chunks** | no | wiki pages | our code | chunks | | 92 | 86 | 24 of 24 |
| One index for both | no | files and wiki | our code | chunks | | 87 | | 12 of 12 |
| Two tails, whole pages | **yes** | files or wiki, or both | our code and the app | files in chunks, wiki from the top | 58 | | | 8 of 8 |
| Dial, whole pages | **yes** | files and wiki | our code and the app | files in chunks, wiki from the top | 57 | | | 7 of 8 |
| **Two tails, wiki in chunks** | **yes** | files or wiki, or both | our code | chunks | | | **93** | 10 of 12 |
| **Dial, wiki in chunks** | **yes** | files and wiki | our code | chunks | | | **90** | 12 of 12 |

The columns E29, E30 and E31 show the big-picture score. In E29, two expected answers were still wrong, so it cannot be compared exactly with the other two.

**What it says:**

1. **The reading was the fault, not the app's search.** With the same search of the app, reading chunks instead of whole pages brings 88 instead of 60. The app's search (88) and ours (92 and 86, together 89) are equally good here. The prediction held.
2. **Both routers recovered**, from 58 and 57 to 93 and 90, as predicted.
3. **The five ways that read the wiki in chunks cannot be told apart.** They score 86 to 93, and the very same system scored 92 and 86 in two rounds. In 14 of 18 big-picture tries, two tails read exactly the same text as the wiki alone, so its 93 against 86 is mostly chance.
4. **RAG alone is a little behind**, 83 against 86 to 93. It was not run again in E31. That is a hint, not a proof.
5. **No real difference in details.** The three misses of RAG and two tails were the answer "63 ohm, plus or minus 7%" without the second value, 230 ohm, for the other voltage. They were graded as wrong, but are half right.

**What follows:** read the wiki in chunks, always. Whether a router is worth it can only be seen with questions that are harder than these: at 90 of 100 there is little room left.

### E32: one clean round with every system (written before the test)

**Asked for by the user:** the table in E31 is hard to compare, because it puts together rounds with 2 and 3 tries. So now every system runs in the same round: same wiki, same 10 questions, **5 tries each**, 2,500 tokens to read. Within one try, all systems share the searches that they have in common.

**All nine systems:** RAG alone; wiki, whole pages; wiki, app's top 20 pages in chunks; wiki in chunks; one index for both; two tails and the dial, each once with whole wiki pages and once with the wiki in chunks.

**One simple measure:** the facts found, out of the facts expected, over all tries. Next to it: wrong statements, and answers that are complete (every fact, nothing wrong).

**One question is graded more fairly than before:** n1 now has two facts, 63 ohm and 230 ohm, so half an answer counts as half. This was decided before the run.

**Prediction:** whole pages are clearly last on the big picture. The five ways with the wiki in chunks stay within about 6 points of each other. RAG alone is a few points behind them on the big picture, and equal on details.

#### E32, results

**How to read it:** 9 systems, the same 10 questions, 5 tries each, so 50 answers per system. Big-picture questions: 6 questions with 19 facts, times 5 tries = 95 facts. Detail questions: 4 questions with 5 facts, times 5 tries = 25 facts. An answer is complete when it has every fact and nothing wrong.

| System | What it searches | Big-picture questions: facts found | Detail questions: facts found | Complete answers | Wrong statements |
|---|---|---|---|---|---|
| **Wiki, app's top 20 pages in chunks** | wiki | **87 of 95 (92%)** | 25 of 25 (100%) | 42 of 50 | 0 |
| Wiki in chunks | wiki | 84 of 95 (88%) | 24 of 25 (96%) | 37 of 50 | 2 |
| Dial, wiki in chunks | files and wiki, by size of the question | 84 of 95 (88%) | 24 of 25 (96%) | 39 of 50 | 0 |
| Two tails, wiki in chunks | files, wiki or both, by size of the question | 84 of 95 (88%) | 23 of 25 (92%) | 36 of 50 | 2 |
| One index for both | files and wiki together | 83 of 95 (87%) | 25 of 25 (100%) | 39 of 50 | 1 |
| RAG alone | original files | 76 of 95 (80%) | 23 of 25 (92%) | 35 of 50 | 0 |
| Two tails, whole wiki pages | files, wiki or both, by size of the question | 53 of 95 (56%) | 22 of 25 (88%) | 30 of 50 | 30 |
| Wiki, whole pages | wiki | 45 of 95 (47%) | 19 of 25 (76%) | 24 of 50 | 23 |
| Dial, whole wiki pages | files and wiki, by size of the question | 40 of 95 (42%) | 22 of 25 (88%) | 23 of 50 | 31 |

Raw answers: `evidence/E32-manuals-answers.jsonl`.

**What it says:**

1. **Whole pages are clearly the wrong way to read a wiki:** 42 to 56% against 87 to 92%, and almost all wrong statements (84 of 89).
2. **The five ways with chunks are too close to rank:** 83 to 87 facts of 95. The app's own search is among the best, so nothing speaks for replacing it.
3. **RAG alone is behind all five on the big picture**, by 7 to 11 facts of 95. It is the third run with the same wiki that points this way. But it is one wiki and six questions, the difference comes from four of them (m1, m3, m4, m6), and two of RAG's misses were graded strictly (it named each brand's rule, but not the sentence "all three").
4. **The routers add nothing here.** With a good way of reading, the wiki alone answers the details as well as RAG does.

**What every system missed, every time:** how to switch off the showroom mode on the GE (m3). It stands in one row of a table in the GE guide. RAG never found that row, and the wiki page only says "check showroom mode", without how. So the wiki lost the fact when it was written, and no way of reading can bring it back.

**The prediction held:** whole pages last, chunks within 6 points, RAG a few points behind, no clear difference in details.

### E33: what each system costs, in time and in money (written before the full run)

**Asked for by the user.** In E32 the systems shared their searches, so only the total was known. Now every system answers every question on its own, with only the steps that it needs: same 9 systems, 10 questions, 5 tries each. Measured per answer: seconds, US dollars and AI requests. Not counted: the judge, which exists only for the test, and the time that one answer waits for another one's search. The routers look on one side only when they will read only one side.

**Prediction, after a trial with two questions:** every system without a router takes 10 to 20 seconds and about 0.3 cents per question. Two tails and the dial take about 1.5 times as long and as much, when they search both sides. Facts found stay close to E32, which makes this a second check of it.

#### E33, results, together with E32

**How to read it:** the facts come from both runs, E32 and E33, so 10 tries per question and 100 answers per system: 190 facts for the big-picture questions, 50 for the details. Time and money come from E33 and are averages per question, over all 10 questions.

| System | Big-picture questions: facts found | Detail questions: facts found | Complete answers | Wrong statements | Seconds per question | US cents per question | AI requests per question |
|---|---|---|---|---|---|---|---|
| **Wiki, app's top 20 pages in chunks** | **170 of 190 (89%)** | 49 of 50 | **81 of 100** | 2 | 15.3 | 0.33 | 4 |
| Two tails, wiki in chunks | 170 of 190 (89%) | 46 of 50 | 73 of 100 | 6 | 17.8 | 0.40 | 7 or 10 |
| **Wiki in chunks** | 169 of 190 (89%) | 49 of 50 | 75 of 100 | 5 | **12.3** | 0.32 | 4 |
| Dial, wiki in chunks | 166 of 190 (87%) | 49 of 50 | 77 of 100 | 1 | 23.0 | 0.54 | 7 or 10 |
| One index for both | 163 of 190 (86%) | 50 of 50 | 74 of 100 | 4 | 12.5 | 0.33 | 4 |
| RAG alone | 156 of 190 (82%) | 45 of 50 | 69 of 100 | 3 | 12.5 | 0.35 | 4 |
| Two tails, whole wiki pages | 106 of 190 (56%) | 45 of 50 | 59 of 100 | 56 | 20.1 | 0.37 | 7 or 10 |
| Wiki, whole pages | 86 of 190 (45%) | 34 of 50 | 46 of 100 | 50 | 18.4 | 0.25 | 7 |
| Dial, whole wiki pages | 85 of 190 (45%) | 44 of 50 | 44 of 100 | 51 | 24.2 | 0.44 | 7 or 10 |

Each search also needs one very cheap embedding request, about 9 per question. They are in the time and the money, but not in the last column. When the app searches, it makes that request itself, so it is missing from the money: far below a hundredth of a cent.

**Paid once, before the first question:**

| | Time | Money |
|---|---|---|
| The app writes the wiki from the 7 files | about 33 minutes | 0.64 dollars |
| Index for RAG, 7 files | 2 to 6 seconds | 0.2 cents |
| Index for the chunks of the wiki | 2 to 5 seconds | 0.1 cents |

**What it says:**

1. **A wiki question costs the same as a RAG question**, in time and in money. The difference is the building: 0.64 dollars, as much as about 190 questions.
2. **The routers cost more and find no more.** Two tails takes about 1.4 times as long as the wiki alone, the dial almost twice. Three requests that rate the question add about 5 seconds before any search.
3. **The app's own search takes about 3 seconds longer per question than ours.** The app ran as an unfinished developer build, which is slower than a normal one. How much of the 3 seconds that explains was not measured.
4. **RAG's distance became smaller.** In E33 alone, it found 80 of 95, the same as one index for both, and 2 to 6 facts less than the other four ways with chunks. Over both runs it is 7 to 14 facts of 190 behind. The direction is the same in both runs, but the lead is modest.

**A disturbance, and what was done:** after about 200 answers, macOS began to index files and to make a backup, and searches became up to 6 times slower. The run was stopped. All answers from number 191 on were put aside, whatever their result, and repeated when the computer was calm. They are kept in `evidence/E33-first-part-with-slow-answers.jsonl`. Searches took 0.31 seconds each before, and 0.29 after.

**The prediction:** right about the systems without a router (12 to 18 seconds, 0.25 to 0.35 cents). Too low for the dial, which takes 1.9 times as long as the wiki alone, not 1.5.

### Where things stand after E12 to E21

| Exam, software frozen, three builds | Documents | RAG | Wiki | Difference (95%, questions and builds) |
|---|---|---|---|---|
| Fridges, unseen | similar | 35 | 74 | +39 (+16 to +62) |
| Cottages | similar | 46 | 66 | +20 (−6 to +49) |
| Festival | mixed | 63 | 65 | +2 (−6 to +12) |

Big-picture questions only. The wiki was ahead in all three, clearly in one.

1. **The hypothesis is supported, and it is about the kind of documents too:** the wiki wins when many similar documents must be added up and do not fit into the budget.
2. **On details the hybrid is the safest:** main fact right in 95 of 96 answers, RAG in 34 of 36, the wiki in 95 of 108. The wiki lost all 13 in the cottages, on two questions about small things deep in a page.
3. **The hybrid is close to the wiki on big-picture questions about similar documents** (+27 against +30 over RAG), and keeps the details. With mixed documents it was weaker. At 550 tokens there is little room for both.

**Next:** a new exam with unseen documents for the improved software, because E22 only used practice documents. Then a hybrid that shares its space by question, then long documents and larger numbers.

## 15. Evidence

Everything is made up, so nothing here is confidential. Each line of an answer file is one answer: question, system, score, facts found, and the full text of the answer.

| File in `evidence/` | Content |
|---|---|
| `documents-40.json` | The 40 original documents |
| `questions-milbrook-8.json`, `questions-port-linden-8.json` | The 11 questions of each small test, with the expected facts |
| `E04-…-answers.jsonl` | 60 answers, 40 documents |
| `E07-…` to `E10-…-answers.jsonl` | The answers of the small tests. `limit` is the context budget, `try` the attempt. E08 and E09 repeat the RAG answers they were compared with |
| `E21-…-build2/3-answers.jsonl` | The second and third build of each exam |
| `E22-…-start-only/with-passage-answers.jsonl` | The same wiki asked with the old and the new ordering |
| `wiki-1-…` to `wiki-6-….md` | Every version of the wiki, all pages in one file. Compare `milbrook.md` in versions 4 and 5 |

The code is on the branch `feature/librarian-routing` here (test) and `feature/page-length` in the repository `llm-wiki` (app).

## 16. Lessons and war stories

| Lesson | From | Story |
|---|---|---|
| Equal context budget before comparing | E01 | 17 |
| Prove the questions first | E02 | 18 |
| Watch the pace, not only for a standstill | E03 | 19 |
| Count the inputs before judging the output | E03 | 20 |
| A summary can be longer than its source | E04, E05 | 26 |
| "Usual" needs a clear majority | E04 | 27 |
| A length check is not a fact check | E05, E06 | 28 |
| A preview must show content | E08 | 29 |
| Count across documents | E07 | 30 |
| Real punctuation breaks a search | E08 | 31 |
| **A halfway result can point the wrong way** | E04 | not written |
| **Improving on the test questions looks like progress** | E09, E10, E16 | not written, strong candidate |
| **Summaries judge before the question is known** | E11, chapter 13 | wait for N1 and N2 |
| An answer you cannot read is not a zero | E12 | 32 |
| A good summary helps only if the search knows what it covers | E13, E18 | 36 |
| A smaller piece can forget what it belongs to | E14 | 33 |
| Search finds the best few, a total needs them all | E16 | 34 |
| To compare things, see them side by side | E15 | 35 |
| A mistake in a summary is copied, not corrected | E19, E20 | 37 |
| Building twice gives two different wikis, and much of the difference was one fault | E20, E21 | 38 |
| A long text is passed over because its start does not show what it holds | E16, E22 | 39 |
| **Save what was read, not only what was answered** | E11 | not written |
| **Doubts in a summary can become the answer** | E11 | wait for N2 |

## How to add an experiment

Next number (E12), and always the same points: what was asked, what was changed, the numbers, what went wrong, what we believed first, what we believe now and how sure we are. Write it down on the same day, copy the answers into `evidence/`, and do not delete explanations that turned out to be wrong.
