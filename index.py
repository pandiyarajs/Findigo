"""Local BGE embeddings, persisted in Chroma. The model is cached after first use."""
import hashlib
import json
import os
from dataset import DATA, document

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import chromadb
import torch
from huggingface_hub import try_to_load_from_cache
from sentence_transformers import SentenceTransformer

MODEL = "BAAI/bge-small-en-v1.5"
REV = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
PREFIX = "Represent this sentence for searching relevant passages: "


class Index:
    def __init__(self, demo_only=False):
        torch.set_num_threads(4)
        self.rows = json.loads((DATA / 'reports.json').read_text())
        digest = hashlib.sha256((REV + json.dumps(self.rows)).encode()).hexdigest()[:12]
        self.client = chromadb.PersistentClient(path=str(DATA / "chroma"))
        self.base = self.collection("reports_" + digest)
        cached = try_to_load_from_cache(MODEL, "model.safetensors", revision=REV)
        self.model = SentenceTransformer(MODEL, revision=REV, device="cpu",
                                         local_files_only=isinstance(cached, str))
        self.model.max_seq_length = 96
        if self.base.count() != len(self.rows):
            if torch.backends.mps.is_available():
                self.model.to("mps")
            for offset in range(0, len(self.rows), 500):
                self.upsert(self.base, self.rows[offset:offset+500])
                print("ChromaDB", self.base.count(), "reports indexed", flush=True)
            self.model.to("cpu")
        self.collections = [self.base]
        if not demo_only:
            self.local = self.collection("local_reports_v2")
            self.collections.append(self.local)
            self.rows.extend(self.local.get(include=["metadatas"])["metadatas"])

    def collection(self, name):
        return self.client.get_or_create_collection(
            name, embedding_function=None, configuration={"hnsw": {"space": "cosine"}})

    def upsert(self, collection, rows):
        texts = [document(r) for r in rows]
        vectors = self.model.encode(texts, batch_size=64, normalize_embeddings=True,
                                    show_progress_bar=False)
        collection.upsert(ids=[r["id"] for r in rows], documents=texts,
                          embeddings=vectors, metadatas=rows)

    def nearest(self, query, filters):
        vector = self.model.encode(PREFIX + query, normalize_embeddings=True,
                                   show_progress_bar=False)
        clauses = [{key: val} for key, val in filters.items()]
        where = ({"$and": clauses} if len(clauses) > 1 else clauses[0] if clauses else None)
        scores = {}
        for collection in self.collections:
            size = collection.count()
            if not size:
                continue
            result = collection.query(query_embeddings=[vector.tolist()], where=where,
                                      n_results=min(100, size), include=["distances"])
            scores.update(zip(result["ids"][0], [1 - d for d in result["distances"][0]]))
        return dict(sorted(scores.items(), key=lambda p: -p[1])[:100])


if __name__ == "__main__":
    print("Indexed", len(Index().rows), "reports")
