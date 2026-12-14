import json
import uuid
from datetime import datetime

from app.database.models import database


class ConversationService:
    def ensure_workspace(self, workspace_id: str) -> None:
        with database.connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO workspaces(id, name) VALUES (?, ?)",
                (workspace_id, "Personal Workspace"),
            )

    def create_conversation(self, workspace_id: str, title: str, mode: str) -> str:
        self.ensure_workspace(workspace_id)
        conversation_id = str(uuid.uuid4())
        with database.connect() as connection:
            connection.execute(
                "INSERT INTO conversations(id, workspace_id, title, mode) VALUES (?, ?, ?, ?)",
                (conversation_id, workspace_id, title[:100], mode),
            )
        return conversation_id

    def get_conversation(self, conversation_id: str) -> dict | None:
        with database.connect() as connection:
            conversation = connection.execute(
                "SELECT * FROM conversations WHERE id = ?", (conversation_id,)
            ).fetchone()
            if not conversation:
                return None
            messages = connection.execute(
                "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at",
                (conversation_id,),
            ).fetchall()
        return {
            **dict(conversation),
            "messages": [
                {
                    "id": row["id"],
                    "role": row["role"],
                    "content": row["content"],
                    "sources": json.loads(row["sources"]) if row["sources"] else [],
                    "created_at": row["created_at"],
                }
                for row in messages
            ],
        }

    def list_conversations(self, workspace_id: str) -> list[dict]:
        with database.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM conversations WHERE workspace_id = ? ORDER BY updated_at DESC",
                (workspace_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        sources: list[dict] | None = None,
        token_estimate: int = 0,
    ) -> None:
        with database.connect() as connection:
            connection.execute(
                "INSERT INTO messages(id, conversation_id, role, content, sources, token_estimate) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    str(uuid.uuid4()),
                    conversation_id,
                    role,
                    content,
                    json.dumps(sources or []),
                    token_estimate,
                ),
            )
            connection.execute(
                "UPDATE conversations SET updated_at = ? WHERE id = ?",
                (datetime.utcnow().isoformat(), conversation_id),
            )

    def recent_messages(self, conversation_id: str, limit: int = 12) -> list[tuple[str, str]]:
        with database.connect() as connection:
            rows = connection.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? "
                "ORDER BY created_at DESC LIMIT ?",
                (conversation_id, limit),
            ).fetchall()
        return [(row["role"], row["content"]) for row in reversed(rows)]

    def summary(self, conversation_id: str) -> str | None:
        with database.connect() as connection:
            row = connection.execute(
                "SELECT summary FROM conversations WHERE id = ?", (conversation_id,)
            ).fetchone()
        return row["summary"] if row else None


conversation_service = ConversationService()
