"""Findigo single-user local web app. Run one worker per Chroma directory."""
import json
from datetime import date
from pathlib import Path
from threading import RLock
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from dataset import COLORS, DATA, LOCATIONS, TODAY, TYPES, record
from index import Index
from retrieval import Search

app = FastAPI(title="Findigo")
engine = Search(Index())
lock = RLock()


class Form(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class Request(Form):
    query: str = Field("", max_length=300)
    mode: Literal["keyword", "vector", "hybrid", "hybrid_reranked"] = "hybrid_reranked"
    kind: str = ""
    location: str = ""
    day: str = ""


class Report(Form):
    kind: str
    color: str
    location: str
    day: date
    brand: str = Field("Unbranded", max_length=40)
    detail: str = Field(min_length=3, max_length=160)


class Question(Form):
    question: str = Field(min_length=2, max_length=200)


@app.get("/api/info")
def info():
    file = DATA / "benchmark.json"
    return dict(kinds=list(TYPES), colors=list(COLORS), places=list(LOCATIONS),
                count=len(engine.rows), today=TODAY, benchmark=json.loads(file.read_text()) if file.exists() else None)


@app.post("/api/search")
def search(req: Request):
    filters = {k: v for k, v in req.model_dump(include={"kind", "location", "day"}).items() if v}
    with lock:
        if not req.query:
            rows = [engine.rows[key] for key in engine.eligible(filters)]
            rows.sort(key=lambda r: (r["day"], r["id"].startswith("USR-")), reverse=True)
            return dict(hits=rows[:48], total=len(rows))
        if req.query.upper() in engine.rows:
            row = engine.rows[req.query.upper()]
            return dict(hits=[row] if all(row[k] == v for k,v in filters.items()) else [])
        return engine.search(req.query, req.mode, filters)


@app.post("/api/reports", status_code=201)
def submit(req: Report):
    if req.kind not in TYPES or req.color not in COLORS or req.location not in LOCATIONS:
        raise HTTPException(422, "Select a listed category, color and location.")
    if req.day > TODAY:
        raise HTTPException(422, "Date must be on or before the demo date.")
    uid = "USR-" + uuid4().hex[:10].upper()
    row = record(uid, req.kind, req.color, req.brand or "Unbranded", req.location, req.day, req.detail, "on site")
    with lock:
        engine.index.upsert(engine.index.local, [row])
        engine.add(row)
    return row


@app.get("/api/reports/{uid}")
def get_report(uid: str):
    if uid not in engine.rows:
        raise HTTPException(404, "Report unavailable.")
    return engine.rows[uid]


@app.post("/api/reports/{uid}/ask")
def answer(uid: str, req: Question):
    with lock:
        return engine.answer(get_report(uid)["id"], req.question)


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))
