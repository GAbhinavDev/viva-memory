import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from backend.api import create_app

async def call(app, path, data):
    messages = []
    sent = False
    async def receive():
        nonlocal sent
        if sent:
            return {"type": "http.disconnect"}
        sent = True
        return {"type": "http.request", "body": json.dumps(data).encode(), "more_body": False}
    async def send(message):
        messages.append(message)
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "POST", "scheme": "http", "path": path, "raw_path": path.encode(), "query_string": b"", "headers": [(b"content-type", b"application/json")], "client": ("test", 1), "server": ("test", 80)}
    await app(scope, receive, send)
    status = next(m["status"] for m in messages if m["type"] == "http.response.start")
    body = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")
    return status, json.loads(body)

class ApiChecks(unittest.IsolatedAsyncioTestCase):
    async def test_approval_isolation_correction_and_delete(self):
        with tempfile.TemporaryDirectory() as d:
            app = create_app(str(Path(d) / "ledger.sqlite"))
            save = {"account": "A", "id": "style", "value": "concise"}
            status, _ = await call(app, "/save", save)
            self.assertEqual(status, 400)
            status, _ = await call(app, "/save", {**save, "approved": "true"})
            self.assertEqual(status, 422)
            status, _ = await call(app, "/save", {**save, "approved": True})
            self.assertEqual(status, 200)
            query = {"account": "A", "question": "When lease expires?", "mode": "memory"}
            status, result = await call(app, "/answer", query)
            self.assertEqual(status, 200)
            self.assertEqual(result["memory"], "style")
            _, other = await call(app, "/answer", {**query, "account": "B"})
            self.assertIsNone(other["memory"])
            _, wrong_delete = await call(app, "/delete", {"account": "B", "id": "style"})
            self.assertFalse(wrong_delete["deleted"])
            _, unanswerable = await call(app, "/answer", {**query, "question": "What is the exam date?"})
            self.assertTrue(unanswerable["abstained"])
            _, plain = await call(app, "/answer", {**query, "mode": "retrieval"})
            self.assertIsNone(plain["memory"])
            _, _ = await call(app, "/save", {**save, "value": "detailed", "approved": True})
            _, corrected = await call(app, "/answer", query)
            self.assertNotEqual(result["excerpt"], corrected["excerpt"])
            _, deleted = await call(app, "/delete", {"account": "A", "id": "style"})
            self.assertTrue(deleted["deleted"])
            _, after = await call(app, "/answer", query)
            self.assertIsNone(after["memory"])
            _, listed = await call(app, "/memories", {"account": "A"})
            self.assertEqual(listed["memories"], [])
            status, _ = await call(app, "/save", {**save, "approved": True})
            self.assertEqual(status, 400)
