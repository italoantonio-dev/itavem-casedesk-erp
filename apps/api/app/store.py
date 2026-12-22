"""Persistência SQLite (dev). Produção troca por PostgreSQL atrás desta camada.

Tabelas: cases, messages (message_id único = idempotência), audit_events,
outbox (respostas aprovadas aguardando envio — neste scaffold, envio simulado).
Só texto já mascarado entra aqui.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

OPEN_STATUSES = ("novo", "triado", "aguardando_aprovacao")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._migrate()

    def _migrate(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                channel TEXT NOT NULL DEFAULT 'easychat',
                status TEXT NOT NULL DEFAULT 'triado',
                category TEXT NOT NULL,
                confidence REAL NOT NULL,
                priority TEXT NOT NULL,
                rationale TEXT NOT NULL DEFAULT '',
                needs_more_info INTEGER NOT NULL DEFAULT 0,
                summary TEXT NOT NULL DEFAULT '',
                draft_reply TEXT NOT NULL DEFAULT '',
                missing_question TEXT NOT NULL DEFAULT '',
                hypotheses_json TEXT NOT NULL DEFAULT '[]',
                checklist_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL REFERENCES cases(id),
                message_id TEXT NOT NULL UNIQUE,
                sender_id TEXT NOT NULL DEFAULT '',
                masked_text TEXT NOT NULL,
                mask_counts_json TEXT NOT NULL DEFAULT '{}',
                attachments_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER,
                event TEXT NOT NULL,
                actor TEXT NOT NULL DEFAULT 'system',
                detail_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS outbox (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER NOT NULL REFERENCES cases(id),
                channel TEXT NOT NULL,
                conversation_id TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'queued_simulated',
                created_at TEXT NOT NULL
            );
            """
        )
        self.conn.commit()

    # -- casos ------------------------------------------------------------
    def find_open_case(self, conversation_id: str) -> dict | None:
        placeholders = ",".join("?" * len(OPEN_STATUSES))
        row = self.conn.execute(
            f"SELECT * FROM cases WHERE conversation_id = ? AND status IN ({placeholders}) "
            "ORDER BY id DESC LIMIT 1",
            (conversation_id, *OPEN_STATUSES),
        ).fetchone()
        return self._case_dict(row) if row else None

    def create_case(self, **fields) -> dict:
        now = _now()
        cols = [
            "conversation_id", "channel", "status", "category", "confidence",
            "priority", "rationale", "needs_more_info", "summary", "draft_reply",
            "missing_question", "hypotheses_json", "checklist_json",
        ]
        values = [fields.get(c) for c in cols]
        cur = self.conn.execute(
            f"INSERT INTO cases ({', '.join(cols)}, created_at, updated_at) "
            f"VALUES ({', '.join('?' * len(cols))}, ?, ?)",
            (*values, now, now),
        )
        self.conn.commit()
        return self.get_case(cur.lastrowid)

    def update_case_classification(self, case_id: int, **fields) -> dict:
        allowed = {
            "status", "category", "confidence", "priority", "rationale",
            "needs_more_info", "summary", "draft_reply", "missing_question",
            "hypotheses_json", "checklist_json",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if updates:
            assignments = ", ".join(f"{k} = ?" for k in updates)
            self.conn.execute(
                f"UPDATE cases SET {assignments}, updated_at = ? WHERE id = ?",
                (*updates.values(), _now(), case_id),
            )
            self.conn.commit()
        return self.get_case(case_id)

    def get_case(self, case_id: int) -> dict | None:
        row = self.conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
        return self._case_dict(row, with_messages=True) if row else None

    def list_cases(self, status: str | None = None, category: str | None = None) -> list[dict]:
        sql = "SELECT * FROM cases WHERE 1=1"
        params: list = []
        if status:
            sql += " AND status = ?"
            params.append(status)
        if category:
            sql += " AND category = ?"
            params.append(category)
        sql += " ORDER BY id DESC"
        rows = self.conn.execute(sql, params).fetchall()
        return [self._case_dict(r) for r in rows]

    def _case_dict(self, row: sqlite3.Row, with_messages: bool = False) -> dict:
        case = dict(row)
        case["needs_more_info"] = bool(case["needs_more_info"])
        case["hypotheses"] = json.loads(case.pop("hypotheses_json"))
        case["checklist"] = json.loads(case.pop("checklist_json"))
        if with_messages:
            msgs = self.conn.execute(
                "SELECT message_id, sender_id, masked_text, mask_counts_json, "
                "attachments_json, created_at FROM messages WHERE case_id = ? ORDER BY id",
                (case["id"],),
            ).fetchall()
            case["messages"] = [
                {
                    **dict(m),
                    "mask_counts": json.loads(m["mask_counts_json"]),
                    "attachments": json.loads(m["attachments_json"]),
                }
                for m in msgs
            ]
            for m in case["messages"]:
                m.pop("mask_counts_json", None)
                m.pop("attachments_json", None)
        return case

    # -- mensagens / idempotência -----------------------------------------
    def message_exists(self, message_id: str) -> int | None:
        row = self.conn.execute(
            "SELECT case_id FROM messages WHERE message_id = ?", (message_id,)
        ).fetchone()
        return row["case_id"] if row else None

    def add_message(self, case_id: int, message_id: str, sender_id: str,
                    masked_text: str, mask_counts: dict, attachments: list) -> None:
        self.conn.execute(
            "INSERT INTO messages (case_id, message_id, sender_id, masked_text, "
            "mask_counts_json, attachments_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (case_id, message_id, sender_id, masked_text,
             json.dumps(mask_counts), json.dumps(attachments), _now()),
        )
        self.conn.commit()

    def case_masked_text(self, case_id: int) -> str:
        rows = self.conn.execute(
            "SELECT masked_text FROM messages WHERE case_id = ? ORDER BY id", (case_id,)
        ).fetchall()
        return "\n".join(r["masked_text"] for r in rows)

    # -- auditoria / outbox -------------------------------------------------
    def audit(self, case_id: int | None, event: str, actor: str, detail: dict) -> None:
        self.conn.execute(
            "INSERT INTO audit_events (case_id, event, actor, detail_json, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (case_id, event, actor, json.dumps(detail), _now()),
        )
        self.conn.commit()

    def queue_outbox(self, case_id: int, channel: str, conversation_id: str, body: str) -> dict:
        cur = self.conn.execute(
            "INSERT INTO outbox (case_id, channel, conversation_id, body, status, created_at) "
            "VALUES (?, ?, ?, ?, 'queued_simulated', ?)",
            (case_id, channel, conversation_id, body, _now()),
        )
        self.conn.commit()
        row = self.conn.execute("SELECT * FROM outbox WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)

    def counts(self) -> dict:
        by_status = {
            r["status"]: r["n"]
            for r in self.conn.execute("SELECT status, COUNT(*) n FROM cases GROUP BY status")
        }
        by_category = {
            r["category"]: r["n"]
            for r in self.conn.execute("SELECT category, COUNT(*) n FROM cases GROUP BY category")
        }
        total = self.conn.execute("SELECT COUNT(*) n FROM cases").fetchone()["n"]
        return {"total_cases": total, "by_status": by_status, "by_category": by_category}
