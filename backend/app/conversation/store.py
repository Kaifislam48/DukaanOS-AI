from dataclasses import dataclass, field
from threading import Lock
from time import monotonic
from uuid import UUID

from app.conversation.schemas import PendingTransaction


SESSION_TTL = 600
MAX_SESSIONS = 1000


@dataclass
class SessionState:
    pending: PendingTransaction | None = None
    updated_at: float = field(default_factory=monotonic)


class ConversationStore:

    def __init__(self):
        self._sessions: dict[UUID, SessionState] = {}
        self._lock = Lock()

    def get(self, session_id: UUID):
        with self._lock:
            state = self._sessions.get(session_id)

            if state is None:
                return None

            if monotonic() - state.updated_at > SESSION_TTL:
                self._sessions.pop(session_id, None)
                return None

            return state.pending

    def set(self, session_id: UUID, pending: PendingTransaction):
        with self._lock:
            now = monotonic()

            expired = [
                key
                for key, state in self._sessions.items()
                if now - state.updated_at > SESSION_TTL
            ]

            for key in expired:
                self._sessions.pop(key, None)

            if (
                session_id not in self._sessions
                and len(self._sessions) >= MAX_SESSIONS
            ):
                raise RuntimeError("Conversation capacity reached")

            self._sessions[session_id] = SessionState(
                pending=pending
            )

    def clear(self, session_id: UUID):
        with self._lock:
            self._sessions.pop(session_id, None)


conversation_store = ConversationStore()
