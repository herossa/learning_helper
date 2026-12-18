"""Mede o tempo em que cada janela de desafio fica na tela."""

from __future__ import annotations

import time
from datetime import datetime, timezone

from learning_helper.persistence.db import Store

VALID_OUTCOMES = ("correct", "wrong", "adult_pause", "interrupted")


class ChallengeTimeTracker:
    """Registra um evento por janela de desafio exibida.

    O tempo é medido com relógio monotônico (para não sofrer ajustes no relógio
    do sistema) e gravado no SQLite ao finalizar a janela. A tela de espera por
    resposta errada não faz parte da janela do desafio.
    """

    def __init__(
        self,
        store: Store,
        *,
        now=lambda: datetime.now(timezone.utc),
        monotonic=time.monotonic,
    ) -> None:
        self._store = store
        self._now = now
        self._monotonic = monotonic
        self._started_at: datetime | None = None
        self._started_monotonic: float | None = None
        self._module_id: str | None = None
        self._level: int | None = None

    @property
    def active(self) -> bool:
        return self._started_at is not None

    def start(self, *, module_id: str, level: int) -> None:
        if self.active:
            self.finish(outcome="interrupted")
        self._started_at = self._now()
        self._started_monotonic = self._monotonic()
        self._module_id = module_id
        self._level = int(level)

    def finish(
        self,
        *,
        outcome: str,
        attempt_id: int | None = None,
    ) -> int | None:
        if outcome not in VALID_OUTCOMES:
            raise ValueError(f"Resultado de janela desconhecido: {outcome}")
        if not self.active:
            return None
        started_at = self._started_at
        started_monotonic = self._started_monotonic
        module_id = self._module_id
        level = self._level
        self._started_at = None
        self._started_monotonic = None
        self._module_id = None
        self._level = None
        assert started_at is not None
        assert started_monotonic is not None
        assert module_id is not None
        assert level is not None
        ended_at = self._now()
        duration_ms = max(
            0, int(round((self._monotonic() - started_monotonic) * 1000))
        )
        return self._store.insert_challenge_window(
            started_at=started_at,
            ended_at=ended_at,
            duration_ms=duration_ms,
            module_id=module_id,
            level=level,
            outcome=outcome,
            attempt_id=attempt_id,
        )
