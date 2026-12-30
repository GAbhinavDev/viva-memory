import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from backend.adapter import AdapterError, Fixture, LocalModel

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_POST(self):
        length = int(self.headers["Content-Length"])
        self.server.records.append((self.path, json.loads(self.rfile.read(length))))
        self.send_response(self.server.status)
        self.send_header("Content-Length", str(len(self.server.payload)))
        self.end_headers()
        self.wfile.write(self.server.payload)

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.server.records = []
        self.server.status = 200
        self.server.payload = b'{"response":"synthetic reply"}'
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval":0.01})
        self.thread.start()
        self.model = LocalModel(self.server.server_port, "fixture-model", timeout=2)

    def tearDown(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()

    def test_explicit_opt_in_and_protocol(self):
        with self.assertRaises(ValueError):
            self.model.generate("synthetic question")
        self.assertEqual(self.server.records, [])
        output = self.model.generate("synthetic question", opt_in=True)
        self.assertEqual(output, {"mode":"local-model", "model":"fixture-model", "text":"synthetic reply"})
        self.assertEqual(self.server.records, [("/api/generate", {"model":"fixture-model", "prompt":"synthetic question", "stream":False, "options":{"temperature":0, "seed":7}})])

    def test_failures_are_not_fixture_answers(self):
        for status, payload in [(503,b"error"), (302,b"redirect"), (200,b"not json"), (200,b'{"response":12}'), (200,b"x"*1048577)]:
            self.server.status, self.server.payload = status, payload
            with self.assertRaises(AdapterError):
                self.model.generate("synthetic question", opt_in=True)
        self.assertEqual(len(self.server.records), 5)

    def test_fixture_is_labeled_and_unknown_fails(self):
        fixture = Fixture({"synthetic question":"canned"})
        self.assertEqual(fixture.generate("synthetic question"), {"mode":"fixture", "text":"canned"})
        with self.assertRaises(AdapterError):
            fixture.generate("unknown")
        self.assertEqual(self.server.records, [])

if __name__ == "__main__":
    unittest.main()
