"""BM25 and Chroma candidate retrieval, reciprocal rank fusion and attribute reranking."""
import re
import sqlite3
import workflow
from collections import Counter
from datetime import timedelta
from time import perf_counter
from rapidfuzz import process, fuzz
from dataset import COLORS, LOCATIONS, TODAY, TYPES, document

STOP = set("am any and around a at by does find for found from has have i it its in is left lost last me missing my near of on or please search see seen someone the to was with anyone can you".split())


def words(text):
    return re.findall("[a-z0-9]+", text.lower())


def mentions(query, choices):
    # Prefer the longest explicit phrase (e.g. Airport Mall over Airport).
    text = " " + " ".join(words(query)) + " "
    hits = []
    for key, names in choices.items():
        for name in [key] + names.split("|"):
            phrase = " " + " ".join(words(name)) + " "
            if phrase in text:
                hits.append((len(phrase), text.rfind(phrase), key))
    return max(hits)[2] if hits else None


def interpret(query):
    tokens = words(query)
    clues = {}
    for key, choices in [
        ("location", LOCATIONS), ("color", COLORS),
        ("kind", {k: v[0] for k, v in TYPES.items()}),
        ("brand", {b: "" for v in TYPES.values() for b in v[1].split()}),
    ]:
        found = mentions(query, choices)
        if not found and key in ("brand", "kind"):
            for token in tokens:
                if len(token) >= 5:
                    close = process.extractOne(token, list(choices), processor=str.lower,
                                               scorer=fuzz.ratio, score_cutoff=82)
                    if close:
                        found = close[0]
                        break
        if found:
            clues[key] = found
    day = re.search(r"\b\d{4}-\d{2}-\d{2}\b", query)
    if day:
        clues["day"] = day[0]
    elif "yesterday" in tokens or "today" in tokens:
        clues["day"] = (TODAY - timedelta(days=int("yesterday" in tokens))).isoformat()
    for kind, (_, _, features) in TYPES.items():
        if clues.get("kind", kind) != kind:
            continue
        for pair in features.split("|"):
            label, alt = pair.split("/")
            if mentions(query, {label: alt}):
                clues["detail"] = label
                return clues
    return clues


class Search:
    def __init__(self, index):
        self.index = index
        self.rows = {}
        self.fts = sqlite3.connect(":memory:", check_same_thread=False)
        self.fts.execute("CREATE VIRTUAL TABLE items USING fts5(uid UNINDEXED, body)")
        for row in index.rows:
            self.add(row)
        self.graph = workflow.build(self, interpret, clarify)

    def add(self, row):
        self.fts.execute("INSERT INTO items VALUES (?,?)", (row["id"], document(row)))
        self.rows[row["id"]] = row

    def eligible(self, filters):
        return [uid for uid, row in self.rows.items()
                if all(row[k] == v for k, v in filters.items())]

    def lexical(self, query, allowed):
        terms = sorted(set(words(query)) - STOP)
        if not terms:
            return []
        statement = "SELECT uid FROM items WHERE items MATCH ? ORDER BY rank"
        cursor = self.fts.execute(statement, (" OR ".join(f'"{w}"' for w in terms),))
        hits = []
        for (uid,) in cursor:
            if allowed is None or uid in allowed:
                hits.append(uid)
                if len(hits) == 100:
                    break
        return hits

    @staticmethod
    def fuse(vectors, lexical):
        # In single-source modes this preserves the original ordering.
        scores = {}
        for ranking in (vectors, lexical):
            for rank, uid in enumerate(ranking, 1):
                scores[uid] = scores.get(uid, 0) + 61 / (60 + rank)
        return scores

    def rerank(self, scores, clues):
        weights = {"kind": 4, "color": 2, "brand": 3, "location": 3, "day": 3, "detail": 3}
        def score(uid):
            bonus = sum(weights[k] for k, v in clues.items() if self.rows[uid][k] == v)
            return scores[uid] + bonus
        return sorted(scores, key=score, reverse=True)

    def review(self, state):
        mode, limit, clues = state["mode"], state["limit"], state["clues"]
        vectors, lexical = state.get("vectors", {}), state.get("lexical", [])
        vr = {uid: i for i, uid in enumerate(vectors, 1)}
        kr = {uid: i for i, uid in enumerate(lexical, 1)}
        candidates = state.get("candidates", list(state["scores"]))
        if mode == "hybrid":
            # Evaluation ablation. Hold query expansion and review constant.
            candidates = sorted(state["scores"], key=state["scores"].get, reverse=True)
        if mode in ("hybrid", "hybrid_reranked"):
            if "kind" in clues:
                candidates = [uid for uid in candidates if self.rows[uid]["kind"] == clues["kind"]]
            # Nearest does not imply relevant. Require lexical or structured evidence
            # before returning low-similarity suggestions outside known categories.
            if not clues and not lexical and max(vectors.values(), default=0) < .70:
                candidates = []
        notice = None
        if mode in ("hybrid", "hybrid_reranked") and candidates:
            if not (clues.get("kind") or state["filters"].get("kind")):
                notice = "Item type unclear. These are possible leads. Select a category to narrow them down."
            elif not any(all(self.rows[uid][k] == v for k, v in clues.items()) for uid in candidates[:limit]):
                notice = "No report here matches every detected detail. Showing partial matches."
        hits = []
        for uid in candidates[:limit]:
            row = self.rows[uid]
            hits.append(dict(**row, vector_rank=vr.get(uid), keyword_rank=kr.get(uid),
                             cosine=round(vectors[uid], 4) if uid in vr else None,
                             matches=[k for k, v in clues.items() if row[k] == v]))
        return {"hits": hits, "notice": notice}

    def search(self, query, mode="hybrid_reranked", filters=None, limit=24):
        start = perf_counter()
        state, steps = workflow.run(self.graph, dict(
            query=query, mode=mode, filters=filters or {}, limit=limit))
        return dict(hits=state["hits"], clues=state["clues"], notice=state["notice"],
                    clarification=state.get("clarification"), workflow=steps,
                    ms=round((perf_counter() - start) * 1000, 2))

    def answer(self, uid, question):
        state, steps = workflow.run(self.graph, dict(uid=uid, query=question))
        return dict(**state["answer"], workflow=steps)


def clarify(hits, known):
    """Choose a question that separates plausible reports; never use target labels."""
    if len(hits) < 2:
        return
    for field, prompt in [("kind", "What type of item was it?"), ("color", "What color was it?"),
                          ("location", "Where did you last see it?"), ("brand", "Do you remember the brand?"),
                          ("detail", "Do any of these details sound familiar?")]:
        if field not in known:
            options = Counter(row[field] for row in hits)
            if len(options) > 1:
                return dict(question=prompt, field=field,
                            options=list(dict.fromkeys([hits[0][field], *[v for v, _ in options.most_common(5)]]))[:5])
