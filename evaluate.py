"""Paired retrieval runs and citation checks. Only the seeded reports enter this run."""
import json
from math import ceil
from statistics import mean
from time import perf_counter

from dataset import DATA, document
from index import Index
from retrieval import Search

MODES = ("keyword", "vector", "hybrid", "hybrid_reranked")
TARGETS = {"support": .95, "recall5": .90, "p95_ms": 2500}


def read(name):
    return json.loads((DATA / f"{name}.json").read_text())


def p95(values):
    return sorted(values)[ceil(.95 * len(values)) - 1]


def score(rank):
    return int(0 < rank <= 5), 1/rank if 0 < rank <= 10 else 0


def rank_case(engine, query, expected):
    case = dict(query=query, expected=expected, ranks={}, ms={}, first={})
    for mode in MODES:
        response = engine.search(query, mode, limit=10)
        ids = [r["id"] for r in response["hits"]]
        case["ranks"][mode] = ids.index(expected) + 1 if expected in ids else 0
        case["first"][mode] = ids[0] if ids else None
        case["ms"][mode] = response["ms"]
    return case


def summarize(cases):
    metrics = {}
    for mode in MODES:
        values = [score(case["ranks"][mode]) for case in cases]
        times = [case["ms"][mode] for case in cases]
        hits = sum(hit for hit, _ in values)
        metrics[mode] = dict(hits=hits, recall5=round(hits / len(values), 4),
                             mrr10=round(mean(rr for _, rr in values), 4),
                             ms=round(mean(times), 2), p95_ms=p95(times))
    return metrics


def grade(row, result, expected):
    cited = result["citation"] == row["id"] and result["source"] == document(row)
    answered = result["status"] in ("quoted", "field")
    supported = answered and cited and bool(result["answer"]) and result["answer"] in document(row)
    passed = (supported and expected.casefold() in result["answer"].casefold()
              if expected is not None else result["status"] == "declined")
    return dict(cited=cited, answered=answered, supported=supported, passed=passed)


def check_answers(engine, questions):
    cases = []
    engine.answer(questions[0][0], "What was found?")  # exclude cold start
    for uid, question, expected in questions:
        row = engine.rows[uid]
        # The user has already selected a report. Measure search + opening that report
        # + answering, and record the actual rank separately from response quality.
        query = f"{row['color']} {row['brand']} {row['kind']} {row['detail']} at {row['location']}"
        start = perf_counter()
        found = engine.search(query, limit=10)
        result = engine.answer(uid, question)
        elapsed = round(1000 * (perf_counter() - start), 2)
        ids = [r["id"] for r in found["hits"]]
        cases.append(dict(uid=uid, question=question, expected=expected, query=query,
                          rank=ids.index(uid)+1 if uid in ids else 0, ms=elapsed,
                          **result, **grade(row, result, expected)))
    positive = [c for c in cases if c["expected"] is not None]
    negative = [c for c in cases if c["expected"] is None]
    answered = sum(c["answered"] for c in cases)
    supported = sum(c["supported"] for c in cases)
    return dict(questions=len(cases), answered=answered, supported=supported,
                support=round(supported/answered, 4) if answered else None,
                correct=sum(c["passed"] for c in positive), positive=len(positive),
                refused=sum(c["passed"] for c in negative), negative=len(negative),
                extracts=sum(c["status"] == "extract" for c in cases),
                cited=sum(c["cited"] for c in cases), p95_ms=p95([c["ms"] for c in cases]),
                cases=cases)


def benchmark():
    engine = Search(Index(demo_only=True))
    for mode in MODES:
        engine.search("warmup backpack", mode)
    generated = [rank_case(engine, **p) for p in read("queries")]
    challenge = [rank_case(engine, *p) for p in read("challenge")]
    qa = check_answers(engine, read("questions"))
    report = dict(queries=len(generated), records=len(engine.rows), targets=TARGETS,
                  metrics=summarize(generated), cases=generated,
                  challenge=dict(metrics=summarize(challenge), cases=challenge), qa=qa)
    print(json.dumps([report["metrics"], report["challenge"]["metrics"],
                      {k: v for k, v in qa.items() if k != "cases"}], indent=2))
    (DATA / "benchmark.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    benchmark()
