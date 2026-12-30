import json
import tempfile
import threading
import unittest
from pathlib import Path
from backend.store import Store

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.temp.name) / "memory.sqlite")
        self.s = Store(self.path)

    def tearDown(self):
        self.s.close()
        self.temp.cleanup()

    def test_approval_correction_deletion_and_reopen(self):
        with self.assertRaises(ValueError):
            self.s.save("A", "style", "style", "concise")
        self.assertEqual(self.s.records("A"), [])
        self.s.save("A", "style", "style", "concise", approved=True)
        self.s.save("B", "style", "style", "detailed", approved=True)
        old = json.loads(self.s.export("A"))
        session = self.s.session("A")
        self.assertIn("concise", session.summary())
        self.s.save("A", "style", "style", "short", approved=True)
        self.s.restore("A", old, approved=True)
        self.assertEqual(session.memories()[0]["value"], "short")
        backup = json.loads(session.export())
        self.assertTrue(self.s.delete("A", "style"))
        self.assertFalse(self.s.delete("A", "style"))
        self.assertEqual(session.memories(), [])
        self.assertEqual(session.summary(), "")
        self.assertEqual(json.loads(session.export()), [])
        self.assertEqual(self.s.session("A").memories(), [])
        self.assertEqual(self.s.records("B")[0]["value"], "detailed")
        self.assertEqual(backup[0]["value"], "short")
        self.s.restore("A", backup, approved=True)
        self.assertEqual(self.s.records("A"), [])
        with self.assertRaises(ValueError):
            self.s.save("A", "style", "style", "again", approved=True)
        self.s.close()
        self.s = Store(self.path)
        self.s.restore("A", backup, approved=True)
        self.assertEqual(self.s.session("A").memories(), [])
        self.assertEqual(self.s.records("B")[0]["value"], "detailed")

    def test_invalid_backup_is_atomic_and_account_scoped(self):
        self.s.save("B", "b", "style", "other", approved=True)
        valid = {"account":"A", "id":"one", "kind":"style", "value":"local"}
        with self.assertRaises(ValueError):
            self.s.restore("A", [valid])
        self.assertEqual(self.s.records("A"), [])
        with self.assertRaises(ValueError):
            self.s.restore("A", [valid, self.s.records("B")[0]], approved=True)
        self.assertEqual(self.s.records("A"), [])
        with self.assertRaises(ValueError):
            self.s.restore("A", [dict(valid, value="")], approved=True)
        self.assertEqual(self.s.records("A"), [])
        self.s.restore("A", [valid], approved=True)
        self.assertEqual(self.s.records("A")[0]["value"], "local")

    def test_concurrent_save_and_delete_never_resurrects(self):
        for i in range(20):
            key = str(i)
            self.s.save("A", key, "style", "old", approved=True)
            barrier = threading.Barrier(2)
            errors = []
            def worker(action):
                store = None
                try:
                    store = Store(self.path)
                    barrier.wait(timeout=3)
                    if action == "delete":
                        if not store.delete("A", key):
                            errors.append("missing seeded record")
                    else:
                        try:
                            store.save("A", key, "style", "new", approved=True)
                        except ValueError as exc:
                            if str(exc) != "deleted ID cannot be reused":
                                errors.append(str(exc))
                except Exception as exc:
                    errors.append(repr(exc))
                finally:
                    if store:
                        store.close()
            threads = [threading.Thread(target=worker, args=(a,)) for a in ("save","delete")]
            for thread in threads: thread.start()
            for thread in threads: thread.join(timeout=8)
            self.assertFalse(any(t.is_alive() for t in threads))
            self.assertEqual(errors, [])
            self.assertFalse(any(r["id"] == key for r in self.s.records("A")))
            with self.assertRaises(ValueError):
                self.s.save("A", key, "style", "late", approved=True)

if __name__ == "__main__":
    unittest.main()
