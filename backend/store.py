"""Local SQLite memory ledger. Account IDs are namespaces, not authentication."""
import json
import sqlite3

def _field(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("invalid field")
    return value

class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS memories (account TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY(account,id))")
            self.db.execute("CREATE TABLE IF NOT EXISTS tombstones (account TEXT NOT NULL, id TEXT NOT NULL, PRIMARY KEY(account,id))")

    def close(self):
        self.db.close()

    def save(self, account, id, kind, value, *, approved=False):
        account, id = _field(account, 128), _field(id, 128)
        kind, value = _field(kind, 128), _field(value, 4000)
        if approved is not True:
            raise ValueError("explicit approval required")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT 1 FROM tombstones WHERE account=? AND id=?", (account,id)).fetchone():
                raise ValueError("deleted ID cannot be reused")
            self.db.execute("INSERT INTO memories VALUES (?,?,?,?) ON CONFLICT(account,id) DO UPDATE SET kind=excluded.kind,value=excluded.value", (account,id,kind,value))

    def records(self, account):
        account = _field(account, 128)
        return [dict(row) for row in self.db.execute("SELECT account,id,kind,value FROM memories WHERE account=? ORDER BY id", (account,))]

    def summary(self, account):
        return "; ".join(f'{r["id"]}: {r["value"]}' for r in self.records(account))

    def export(self, account):
        return json.dumps(self.records(account), ensure_ascii=False)

    def delete(self, account, id):
        account, id = _field(account, 128), _field(id, 128)
        with self.db:
            result = self.db.execute("DELETE FROM memories WHERE account=? AND id=?", (account,id))
            if result.rowcount:
                self.db.execute("INSERT OR IGNORE INTO tombstones VALUES (?,?)", (account,id))
            return bool(result.rowcount)

    def restore(self, account, records, *, approved=False):
        """Merge a logical backup with the current ledger; never overwrite current values."""
        account = _field(account, 128)
        if approved is not True:
            raise ValueError("explicit approval required")
        if not isinstance(records, list):
            raise ValueError("expected list")
        validated = []
        for r in records:
            if not isinstance(r, dict) or set(r) != {"account","id","kind","value"} or r["account"] != account:
                raise ValueError("invalid backup record")
            validated.append((account, _field(r["id"],128), _field(r["kind"],128), _field(r["value"],4000)))
        with self.db:
            for record in validated:
                self.db.execute("INSERT OR IGNORE INTO memories SELECT ?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM tombstones WHERE account=? AND id=?)", (*record,record[0],record[1]))

    def session(self, account):
        return Session(self, _field(account,128))

class Session:
    """No materialized memory cache: each read consults the ledger."""
    def __init__(self, store, account):
        self.store, self.account = store, account
    def memories(self):
        return self.store.records(self.account)
    def summary(self):
        return self.store.summary(self.account)
    def export(self):
        return self.store.export(self.account)
