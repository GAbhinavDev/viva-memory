"""Local integration boundary. Do not expose this unauthenticated app to a network."""
from typing import Literal
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictBool, Field
from backend.store import Store
from backend.retrieval import answer

class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_max_length=4000)

class Query(Input):
    account: str = Field(min_length=1, max_length=128)
    question: str = Field(min_length=1, max_length=1000)
    mode: Literal["retrieval", "memory"] = "retrieval"

class Account(Input):
    account: str = Field(min_length=1, max_length=128)

class Memory(Account):
    id: str = Field(min_length=1, max_length=128)
    value: Literal["concise", "detailed"]
    approved: StrictBool = False

class Key(Account):
    id: str = Field(min_length=1, max_length=128)

def create_app(path):
    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

    @app.exception_handler(ValueError)
    async def invalid(request: Request, exc: ValueError):
        return JSONResponse(status_code=400, content={"error": str(exc)})

    @app.post("/answer")
    def ask(data: Query):
        store = Store(path)
        try:
            return answer(data.question, store, data.account, data.mode)
        finally:
            store.close()

    @app.post("/memories")
    def list_memories(data: Account):
        store = Store(path)
        try:
            return {"memories": store.records(data.account)}
        finally:
            store.close()

    @app.post("/save")
    def save(data: Memory):
        store = Store(path)
        try:
            store.save(data.account, data.id, "style", data.value, approved=data.approved)
            return {"saved": data.id}
        finally:
            store.close()

    @app.post("/delete")
    def delete(data: Key):
        store = Store(path)
        try:
            return {"deleted": store.delete(data.account, data.id)}
        finally:
            store.close()

    return app
