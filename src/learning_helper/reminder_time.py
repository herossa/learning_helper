"""Mede o tempo em que cada janela de lembrete fica na tela."""

from __future__ import annotations

import time
from datetime import datetime, timezone

from learning_helper.persistence.db import Store

VALID_REMINDER_OUTCOMES = ("done", "snoozed", "adult_pause", "interrupted")


class ReminderTimeTracker:
    """Registra um evento por janela de lembrete exibida.

    O tempo é medido com relógio monotônico e gravado no SQLite ao finalizar a
    janela. O painel do lembrete de cocô não fecha sozinho, então a duração
    inclui todo o tempo em que ele ficou visível até uma resposta ou
    interrupção.
    """

    def __init__(
        self,
        store: Store,
        *,
        kind: str = "poop",
        now=lambda: datetime.now(timezone.utc),
        monotonic=time.monotonic,
    ) -> None:
        self._store = store
        self._kind = kind
        self._now = now
        self._monotonic = monotonic
        self._started_at: datetime | None = None
        self._started_monotonic: float | None = None
        self._message: str | None = None

    @property
    def active(self) -> bool:
        return self._started_at is not None

    def start(self, *, message: str | None = None) -> None:
        if self.active:
            self.finish(outcome="interrupted")
        self._started_at = self._now()
        self._started_monotonic = self._monotonic()
        self._message = message

    def finish(self, *, outcome: str) -> int | None:
        if outcome not in VALID_REMINDER_OUTCOMES:
            raise ValueError(f"Resultado de lembrete desconhecido: {outcome}")
        if not self.active:
            return None
        started_at = self._started_at
        started_monotonic = self._started_monotonic
        message = self._message
        self._started_at = None
        self._started_monotonic = None
        self._message = None
        assert started_at is not None
        assert started_monotonic is not None
        ended_at = self._now()
        duration_ms = max(
            0, int(round((self._monotonic() - started_monotonic) * 1000))
        )
        return self._store.insert_reminder_window(
            kind=self._kind,
            started_at=started_at,
            ended_at=ended_at,
            duration_ms=duration_ms,
            outcome=outcome,
            message=message,
        )
