"""Explicit loopback-only Ollama protocol adapter and an offline test fixture."""
import http.client
import json
import math

class AdapterError(Exception):
    pass

class LocalModel:
    def __init__(self, port, model, timeout=10):
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("invalid port")
        if not isinstance(model, str) or not model.strip() or len(model) > 128:
            raise ValueError("invalid model")
        if not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or not 0 < timeout <= 30:
            raise ValueError("invalid timeout")
        self.port, self.model, self.timeout = port, model, timeout

    def generate(self, prompt, *, opt_in=False):
        if opt_in is not True:
            raise ValueError("explicit local-model opt-in required")
        if not isinstance(prompt, str) or not prompt or len(prompt) > 50000:
            raise ValueError("invalid prompt")
        body = json.dumps({"model":self.model, "prompt":prompt, "stream":False, "options":{"temperature":0, "seed":7}}, ensure_ascii=False).encode("utf-8")
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        try:
            connection.request("POST", "/api/generate", body, {"Content-Type":"application/json"})
            response = connection.getresponse()
            data = response.read(1048577)
            if response.status != 200 or len(data) > 1048576:
                raise AdapterError("local model service error or oversized response")
            parsed = json.loads(data)
            if not isinstance(parsed, dict) or not isinstance(parsed.get("response"), str):
                raise AdapterError("invalid local model response")
            return {"mode":"local-model", "model":self.model, "text":parsed["response"]}
        except (OSError, http.client.HTTPException, ValueError, UnicodeDecodeError) as exc:
            raise AdapterError("local model unavailable or invalid response") from exc
        finally:
            connection.close()

class Fixture:
    def __init__(self, responses):
        self.responses = dict(responses)
    def generate(self, prompt):
        if prompt not in self.responses:
            raise AdapterError("fixture has no response")
        return {"mode":"fixture", "text":self.responses[prompt]}
