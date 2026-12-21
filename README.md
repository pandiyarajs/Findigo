# Findigo

**Lost somewhere. Found smarter.**

Findigo helps travelers find and verify lost items in a web app using 5,000 simulated found-item reports. The targets are 95% source support, 90% Recall@5 and a warm p95 of at most 2.5 seconds for search plus report Q&A.

## Week 2 submission

**Custom use case · Track 2 · Python, LangChain Core and LangGraph**

[Read the 4:43 walkthrough](demo/week2/Findigo-walkthrough.md) · [Chapter player](demo/week2/index.html) · [English captions](demo/week2/Findigo.srt)

[Read the project and evaluation report](docs/Findigo-Week-2.pdf) · [Editable document for Google Docs](docs/Findigo-Week-2.docx) · [Full recorded measurements](data/benchmark.json)

The repository includes the transcript and captions. To enable video playback, place the separately distributed `Findigo-Week2-Demo.mp4` in `demo/week2/` and open the player locally. The recording uses the seeded reports, with no local additions. It opens with the presenter’s recording and continues with locally generated narration based on the cleaned voice sample.

| Time | What to watch |
|---|---|
| 00:06 | Introduce Findigo and how Codex helped build it |
| 00:21 | Index one report in SQLite and ChromaDB |
| 00:35 | Follow the parallel LangGraph branches and optional reranking |
| 01:01 | Check how the app verifies a response against the source |
| 01:15 | Compare the traveler’s description with the finder’s report |
| 01:24 | Enter the search in Findigo |
| 01:33 | Compare Keyword Search, Semantic Search, Hybrid Search and Hybrid Search + Reranking |
| 01:49 | Score the top five across 100 generated queries |
| 02:10 | Calculate reciprocal rank for the backpack |
| 02:30 | Isolate the effect of reranking |
| 02:46 | Inspect a missed wallet and retry with new clues |
| 03:08 | Check a citation against the original report |
| 03:22 | Test a question the report cannot answer |
| 03:43 | Compare source support, answer success and correct refusals |
| 04:05 | Check the warm p95 latency budget |
| 04:20 | Identify limits of the generated data |
| 04:29 | Closing thought |

## Run on the prepared Mac

From the Findigo directory, run `./run.sh` and open [Findigo](http://127.0.0.1:8527). If the server is already running, just open the link. The supplied setup uses a project-specific Python environment. Stop a foreground server with Ctrl+C. Run one process per Chroma directory.

## Fresh installation

Use Python 3.12 on macOS or Linux. A network connection is needed for dependencies and uncached models. No API key is needed.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python assistant.py
sh run.sh
```

The optional assistant.py step downloads Qwen2.5-0.5B-Instruct for item Q&A (about 1 GB). Without this model, Q&A displays an identified extract from the report. The first launch downloads BGE-small-en-v1.5 if needed and creates the Chroma collections in data/chroma. The submission omits caches, model weights, the virtual environment and the generated index. The included data files are sufficient to rebuild the index.

## Reproduce the demonstration

1. In **Find items**, choose **Blue backpack**. Open **Retrieval lab** and locate the blue Nike backpack, FND-0001, in the last two columns. The live columns include locally added reports.
2. Click **View evaluation**. Compare the 100 generated cases with **Challenge · 15**. The first challenge case gives the target 0.50 reciprocal rank in second place and 1.00 in first.
3. Inspect challenge case 6 and click **Try in live search**. Retry with “Brown Fossil wallet at the library, leather bifold”. Find FND-0003. The saved score stays unchanged.
4. Under **Answers · 20**, open case 1, click **Ask this live**, and expand **Check source** to verify “beside a bench”. Compare case 18 (correct refusal) with case 2 (unnecessary refusal).
5. To check freshness, submit a fictional report and search for its distinctive detail. User records persist locally and are excluded from the evaluation.

![Findigo challenge dashboard](docs/evaluation.png)

[Home](docs/home.png) · [Lab screenshot](docs/lab.png) · [Mobile screenshot](docs/mobile.png) · [API explorer](http://127.0.0.1:8527/docs)

## How LangGraph runs a search

Findigo compiles the [LangGraph workflow](workflow.py) once and starts each request with fresh state. To see exactly which steps ran, expand **LangGraph** after a search or look below the comparison columns in **Retrieval lab**. The interface uses the node names emitted by the running graph.

```text
Hybrid Search               BM25 + ChromaDB → Combine ranks → Review
Hybrid Search + Reranking   BM25 + ChromaDB → Combine ranks → Rerank → Review
Report question             Fetch selected report → Answer with Qwen or show an extract
```

The search API accepts `keyword`, `vector`, `hybrid` and `hybrid_reranked`. Use `hybrid_reranked` or omit the mode for the original default behavior. Both hybrid modes run the two retrievers in parallel. Multiple matches in the reranked mode trigger a check for a useful follow-up question. Clicking a clue starts a new search. The routing decisions use explicit rules. The local language model generates answers to questions about individual reports. Browsing recent items and looking up a report by ID use direct lookups.

## What happens during retrieval

- Each short report is its own retrieval unit. BGE encodes the description into a normalized 384-dimensional vector. Persistent Chroma collections hold the vectors, text and metadata. SQLite FTS5 builds a BM25 index in memory at startup.
- The category, location and found-date dropdowns apply hard constraints to both search paths. A direct report ID resolves a record. Dates in text are ranking hints based on a simulated clock fixed at 21 December 2026. Use ISO dates, “today” or “yesterday”.
- Semantic Search uses cosine distance on the original description. Keyword Search uses BM25 on its non-stopword tokens. Hybrid Search recognizes aliases and common spelling mistakes, then expands the lexical query. It merges up to 100 candidates from each path using scaled reciprocal rank fusion, adding 61 / (60 + rank) for each list where the report occurs.
- A rule-based reranker rewards agreement on item type, color, brand, location, date and distinctive marks. A recognized type restricts hybrid matches. The relevance check and partial-match notices are heuristics. Cosine similarity is not a probability of ownership.
- A rule selects a missing attribute that varies among the results. Choosing a suggested response appends it to the query and retrieves again. The web interface uses FastAPI and local HTML, CSS, JavaScript and original SVG illustrations.
- For in-scope questions a LangChain prompt sends one selected report and question to local Qwen. A verified quote expands to its evidence sentence. The app can fall back to a color or brand field, or quote the stored location sentence when the model names the correct site in a location answer. Other unsupported requests get a referral to the desk. Every response includes the source ID and text. Each question is independent. Search ranking and clarifying questions are deterministic rules around learned embeddings.

## Evaluation

The saved run evaluates one target per query. Recall@5 counts targets at ranks 1–5. MRR@10 averages reciprocal rank with zero beyond ten. The two hybrid variants have identical expansion, candidate limits and filters. The final one adds attribute bonuses.

| Method | Generated hits | MRR@10 | Challenge hits | MRR@10 |
|---|---:|---:|---:|---:|
| Keyword Search | 72/100 | 0.495 | 7/15 | 0.431 |
| Semantic Search | 90/100 | 0.697 | 11/15 | 0.552 |
| Hybrid Search | 100/100 | 0.901 | 11/15 | 0.621 |
| Hybrid Search + Reranking | 100/100 | 0.943 | 11/15 | 0.687 |

**The challenge set missed the 90% goal.** Four descriptions lacked enough distinctive clues. The dataset generator and interpreter share vocabulary. Challenge descriptions were authored separately for this project, cover ten featured items and include a familiar demo example. Real-user performance remains unmeasured.

On 20 selected-report questions, 10/10 factual answers had exact evidence, 10/12 answerable questions got the expected fact, and all 8 out-of-scope requests were declined. Seven answers used model-selected quotes and three used report fields. Source support is a literal check that can accept an irrelevant quotation. Refusals and offline extracts receive no answer credit. The refusal cases exercise known rules, including a cross-report request the app cannot answer.

The warm p95 of search and answering was 284.73 ms across 20 timed cases including eight early refusals. This excludes browser, human and cold-start time. Every timed search used explicit clues and the answer test used the known ID. See the [case-by-case search results](docs/search-cases.csv) and [answer checks](docs/answer-cases.csv). These files and the report are snapshots of the recorded run. Re-running the benchmark replaces data/benchmark.json, which drives the dashboard after reload. Prepare Qwen first for comparable results. Timings and approximate retrieval can vary by machine and index.

Stop the app before regenerating or benchmarking the data. Tests use an isolated temporary Chroma directory.

```sh
.venv/bin/python dataset.py
.venv/bin/python evaluate.py
.venv/bin/python -m unittest discover -s tests -v
```

## Project map

| Path | Purpose |
|---|---|
| dataset.py | Seeded generation of reports and labeled queries |
| index.py | BGE encoding and Chroma persistence |
| workflow.py | LangGraph routing, parallel retrieval, ranking, clarification, Q&A and execution trace |
| retrieval.py | Filters, BM25, rank fusion, reranking and clarification |
| assistant.py | Local Qwen inference and report fallback |
| app.py, web/ | API and responsive UI |
| evaluate.py, data/benchmark.json | Benchmark runner and saved measurements |
| data/queries.json, data/challenge.json, data/questions.json | Generated queries, separately written descriptions and labeled answer checks |
| tests/ | Dataset, graph routing, parallel retrieval, API, persistence and offline fallback tests |

## Scope

The demo supports ten item categories and twelve locations. Reports and illustrations are simulated. A match is a lead only. There is no identity verification, contact exchange or real lost-property handover. Keep the app local and avoid entering personal data. Local submissions persist in a separate Chroma collection. Saved bookmarks stay in browser storage. The lab's live comparisons include local additions, while the saved benchmark evaluates only the original generated reports.
