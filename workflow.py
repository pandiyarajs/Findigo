"""Typed, per-request LangGraph workflow for Findigo search and report Q&A."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from assistant import ask


class State(TypedDict, total=False):
    query: str
    mode: str
    filters: dict[str, str]
    limit: int
    clues: dict[str, str]
    expanded: str
    vectors: dict[str, float]
    lexical: list[str]
    scores: dict[str, float]
    candidates: list[str]
    hits: list[dict]
    notice: str | None
    clarification: dict | None
    uid: str
    report: dict
    answer: dict


def _entry(state: State):
    return "fetch_report" if "uid" in state else "interpret"


def _branches(state: State):
    if state["mode"] in ("hybrid", "hybrid_reranked"):
        return ["bm25", "chroma"]
    return "bm25" if state["mode"] == "keyword" else "chroma"


def _next(state: State):
    if not state["hits"]:
        return "no_match"
    if state["mode"] == "hybrid_reranked" and len(state["hits"]) > 1:
        return "clarify"
    return END


def build(engine, interpret, clarify):
    """Compile once. Only parallel nodes writing different state fields run together."""
    graph = StateGraph(State)

    def understand(state):
        query = state["query"]
        clues = interpret(query) if state["mode"] in ("hybrid", "hybrid_reranked") else {}
        return {"clues": clues, "expanded": " ".join([query, *clues.values()])}

    def keyword(state):
        allowed = set(engine.eligible(state["filters"])) if state["filters"] else None
        return {"lexical": engine.lexical(state["expanded"], allowed)}

    def vector(state):
        return {"vectors": engine.index.nearest(state["query"], state["filters"])}

    def rank(state):
        return {"scores": engine.fuse(state.get("vectors", {}), state.get("lexical", []))}

    def refine(state):
        return {"candidates": engine.rerank(state["scores"], state["clues"])}

    def inspect(state):
        return engine.review(state)

    def followup(state):
        return {"clarification": clarify(state["hits"], state["clues"] | state["filters"])}

    def no_match(state):
        return {"notice": "No supported match. Check the item categories or broaden your filters."}

    def fetch(state):
        return {"report": engine.rows[state["uid"]]}

    def generate(state):
        return {"answer": ask(state["report"], state["query"])}

    graph.add_node("interpret", understand)
    graph.add_node("bm25", keyword)
    graph.add_node("chroma", vector)
    graph.add_node("rank", rank)
    graph.add_node("rerank", refine)
    graph.add_node("review", inspect)
    graph.add_node("clarify", followup)
    graph.add_node("no_match", no_match)
    graph.add_node("fetch_report", fetch)
    graph.add_node("answer_report", generate)
    graph.add_conditional_edges(START, _entry, ["interpret", "fetch_report"])
    graph.add_conditional_edges("interpret", _branches, ["bm25", "chroma"])
    # LangGraph merges the updates from this superstep before scheduling rank.
    graph.add_edge("bm25", "rank")
    graph.add_edge("chroma", "rank")
    graph.add_conditional_edges("rank", lambda s: "rerank" if s["mode"] == "hybrid_reranked" else "review",
                                ["rerank", "review"])
    graph.add_edge("rerank", "review")
    graph.add_conditional_edges("review", _next, ["clarify", "no_match", END])
    graph.add_edge("clarify", END)
    graph.add_edge("no_match", END)
    graph.add_edge("fetch_report", "answer_report")
    graph.add_edge("answer_report", END)
    return graph.compile()


def run(graph, inputs: State):
    """Expose only node names as execution evidence. Don't return internal candidates."""
    executed = []
    result = {}
    for updates in graph.stream(inputs, stream_mode="updates"):
        for name, fields in updates.items():
            executed.append(name)
            result.update(fields)
    return result, executed
