import json
import tempfile
import unittest
from threading import Barrier
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from dataset import DATA, TODAY, generate
from retrieval import interpret


class DatasetTests(unittest.TestCase):
    def test_seed_and_targets(self):
        rows, queries = generate()
        self.assertEqual(rows, json.loads((DATA / "reports.json").read_text()))
        self.assertEqual(queries, json.loads((DATA / "queries.json").read_text()))
        ids = {r["id"] for r in rows}
        self.assertEqual(len(ids), 5000)
        self.assertEqual(len(queries), 100)
        self.assertEqual(len({q['expected'] for q in queries}), 100)
        for q in queries:
            self.assertIn(q["expected"], ids)
            self.assertNotIn(q["expected"], q["query"])

    def test_aliases(self):
        clues = interpret("navy Nike school bag yesterday at airport with a damaged zip")
        self.assertEqual(clues, dict(color="Blue", kind="Backpack", brand="Nike",
                         day=(TODAY-timedelta(days=1)).isoformat(),
                         location="Airport Terminal 3", detail="Broken zipper"))

    def test_fuzzy(self):
        self.assertEqual(interpret("backpak")["kind"], "Backpack")

    def test_different_airport_sites(self):
        self.assertEqual(interpret("Airport Mall")["location"], "Airport Mall")


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fastapi.testclient import TestClient
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        directory = Path(cls.tmp.name)
        (directory / "reports.json").write_text(json.dumps(generate()[0][:150]))
        p = patch("index.DATA", directory)
        p.start()
        cls.addClassCleanup(p.stop)
        import app
        cls.app = app
        cls.client = TestClient(app.app)

    def test_home(self):
        home = self.client.get("/").text
        self.assertIn("Findigo · Lost somewhere. Found smarter.", home)
        self.assertEqual(self.app.app.title, "Findigo")
        self.assertEqual(self.client.get('/api/info').json()['count'], 150)

    def test_four_paths(self):
        for mode in ["keyword", "vector", "hybrid", "hybrid_reranked"]:
            r = self.client.post("/api/search", json={"mode": mode, "query": "Blue Nike backpack at Airport Terminal 3 broken zipper"})
            self.assertEqual(r.json()["hits"][0]["id"], "FND-0001")
            first = r.json()['hits'][0]
            self.assertEqual(first["vector_rank"] is None, mode == "keyword")
            self.assertEqual(first["keyword_rank"] is None, mode == "vector")

    def test_clarification(self):
        data = self.client.post("/api/search", json={"query": "school bag"}).json()
        self.assertEqual(data['clarification']['field'], 'color')
        self.assertGreater(len(data['clarification']['options']), 1)

    def test_irrelevant_query(self):
        data = self.client.post("/api/search", json={"query":"I lost a bicycle"}).json()
        self.assertFalse(data["hits"])
        self.assertTrue(data["notice"])

    def test_structured_filters(self):
        for mode in ["keyword", "vector", "hybrid", "hybrid_reranked"]:
            data = self.client.post("/api/search", json=dict(mode=mode, kind="Backpack",
                    query="blue Nike", location="Airport Terminal 3", day=TODAY.isoformat())).json()
            self.assertEqual([r["id"] for r in data['hits']], ["FND-0001"])

    def test_invalid_report_and_missing_id(self):
        self.assertEqual(self.client.post("/api/reports", json={}).status_code, 422)
        self.assertEqual(self.client.get("/api/reports/FND-9999").status_code, 404)

    def test_report_and_reload(self):
        from index import Index
        item = dict(kind="Wallet", color="Blue", brand="Bellroy", location="Airport Mall",
                    day=TODAY.isoformat(), detail="Distinctive jellyfish embroidery")
        response = self.client.post("/api/reports", json=item)
        self.assertEqual(response.status_code, 201)
        uid = response.json()["id"]
        self.assertTrue(uid.startswith("USR-"))
        self.assertEqual(self.client.get("/api/reports/"+uid).json()["detail"], item["detail"])
        hits = self.client.post("/api/search",json={"query":"jellyfish embroidery blue wallet"}).json()["hits"]
        self.assertEqual(hits[0]["id"],uid)
        self.assertIn(uid, {r["id"] for r in Index().rows})
        self.assertEqual(self.app.engine.index.base.count(), 150)
        self.assertEqual(self.app.engine.index.local.count(), 1)

    def test_qa_fallback(self):
        with patch("assistant.load", side_effect=OSError("offline")):
            qa = self.client.post('/api/reports/FND-0001/ask', json={"question":"Where was it found?"}).json()
        self.assertIn("Airport Terminal 3", qa["answer"])
        self.assertIsNone(qa["model"])
        self.assertEqual(qa["workflow"], ["fetch_report", "answer_report"])

    def test_graph_routes_by_mode(self):
        for mode, expected in [("keyword", "bm25"), ("vector", "chroma")]:
            steps = self.client.post("/api/search", json={"query":"backpack", "mode":mode}).json()["workflow"]
            self.assertEqual(steps, ["interpret", expected, "rank", "review"])

    def test_hybrid_api_modes(self):
        request = {"query": "navy school bag"}
        for mode, rerank in [(None, True), ("hybrid", False), ("hybrid_reranked", True)]:
            payload = dict(request, mode=mode) if mode else request
            result = self.client.post("/api/search", json=payload).json()
            self.assertEqual(result["workflow"].count("rerank"), int(rerank))
            self.assertEqual(result["workflow"].count("rank"), 1)

    def test_ablation_keeps_both_branches(self):
        engine = self.app.engine
        trial = engine.search("navy school bag", "hybrid")
        self.assertNotIn("rerank", trial["workflow"])
        self.assertEqual(set(trial["workflow"][1:3]), {"bm25", "chroma"})
        self.assertEqual(trial["clues"], engine.search("navy school bag")["clues"])
        self.assertTrue(all(h["kind"]=="Backpack" for h in trial["hits"]))

    def test_parallel_retrievers_join_once(self):
        # Neither branch can pass the barrier until both are running.
        engine = self.app.engine
        barrier = Barrier(2, timeout=5)
        def dense(query, filters):
            barrier.wait()
            return {"FND-0001": .83}
        def sparse(query, allowed):
            barrier.wait()
            return ["FND-0002"]
        with patch.object(engine.index, "nearest", dense), patch.object(engine, "lexical", sparse):
            result = engine.search("blue")
        self.assertEqual({r["id"] for r in result["hits"]}, {"FND-0001", "FND-0002"})
        steps = result["workflow"]
        self.assertEqual(set(steps[1:3]), {"bm25", "chroma"})
        self.assertEqual(steps[3:], ["rank", "rerank", "review", "clarify"])

    def test_graph_no_match_and_single_match(self):
        engine = self.app.engine
        none = engine.search("blue", filters={"kind":"Absent"})
        self.assertEqual(none["workflow"][-1], "no_match")
        self.assertIsNone(none["clarification"])
        single = engine.search("blue", filters={"day":TODAY.isoformat(),"kind":"Backpack"})
        self.assertEqual(single["workflow"][-1], "review")
        self.assertEqual(len(single["hits"]), 1)
        self.assertIsNone(single["clarification"])
