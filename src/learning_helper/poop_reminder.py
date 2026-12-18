"""Lógica do lembrete de cocô (sem Tk, para ser testável).

O lembrete aparece somente dentro de uma janela de horário configurável
(ex.: 18:00–20:00), uma vez por dia até a criança responder. Ele não fecha
sozinho; os botões "Já fui hoje" e "Me lembre em 5 minutos" controlam quando
voltar a aparecer.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta

from learning_helper.config import POOP_SNOOZE_SECONDS

MESSAGES: tuple[str, ...] = (
    "Hora de checar os dinossauros: você quer fazer cocô?",
    "Igual aos dinossauros, o corpo precisa ir ao banheiro. Quer ir fazer cocô?",
    "Sua barriga de dinossauro está normal ou precisa ir ao banheiro?",
    "Checagem jurássica: você precisa fazer cocô agora?",
    "Sabia que os dinossauros iam ao banheiro fazer cocô?",
    "Sabia que os dinossauros não faziam cocô na cueca?",
)


def parse_clock_minutes(value: str) -> int | None:
    """Converte ``HH:MM`` em minutos desde a meia-noite (ou ``None``)."""
    if not isinstance(value, str):
        return None
    parts = value.strip().split(":")
    if len(parts) != 2:
        return None
    hours, minutes = parts
    if len(hours) != 2 or len(minutes) != 2:
        return None
    if not (hours.isdigit() and minutes.isdigit()):
        return None
    hour = int(hours)
    minute = int(minutes)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None
    return hour * 60 + minute


class MessagePicker:
    """Sorteia as mensagens em rodadas embaralhadas, sem repetir em seguida."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()
        self._bag: list[str] = []
        self._last: str | None = None

    def next(self) -> str:
        if not self._bag:
            bag = list(MESSAGES)
            self._rng.shuffle(bag)
            if len(bag) > 1 and bag[-1] == self._last:
                bag[-1], bag[0] = bag[0], bag[-1]
            self._bag = bag
        message = self._bag.pop()
        self._last = message
        return message


def _as_local(moment: datetime, tzinfo) -> datetime:
    if moment.tzinfo is None:
        return moment.replace(tzinfo=tzinfo)
    return moment.astimezone(tzinfo)


def next_reminder_at(
    now: datetime,
    *,
    start_minutes: int,
    end_minutes: int,
    done_day: str | None = None,
    next_allowed_at: datetime | None = None,
) -> datetime:
    """Retorna o próximo instante local em que o lembrete pode aparecer.

    ``now`` deve ser um datetime com fuso local. O retorno pode ser menor ou
    igual a ``now`` quando o lembrete já está vencido (o chamador mostra na
    hora). Depois de "Já fui hoje" (``done_day`` igual ao dia local atual), o
    próximo horário é o início da janela do dia seguinte.
    """
    tzinfo = now.tzinfo
    today_start = now.replace(
        hour=start_minutes // 60,
        minute=start_minutes % 60,
        second=0,
        microsecond=0,
    )
    today_end = now.replace(
        hour=end_minutes // 60,
        minute=end_minutes % 60,
        second=0,
        microsecond=0,
    )
    tomorrow_start = today_start + timedelta(days=1)
    grace = timedelta(seconds=POOP_SNOOZE_SECONDS)
    grace_end = today_end + grace

    if done_day == now.date().isoformat():
        return tomorrow_start

    allowed = (
        _as_local(next_allowed_at, tzinfo) if next_allowed_at is not None else None
    )
    allowed_relevant = allowed is not None and today_start <= allowed <= grace_end

    if now < today_start:
        if allowed is not None and allowed > now and allowed > grace_end:
            return tomorrow_start
        if allowed_relevant and allowed is not None and allowed > today_start:
            return allowed
        return today_start

    if now < today_end:
        if allowed is not None and allowed > now and allowed > grace_end:
            return tomorrow_start
        if allowed_relevant and allowed is not None and allowed > now:
            return allowed
        return now

    # Fora da janela: só um adiamento de 5 min iniciado perto do fim ainda é
    # honrado, e uma única vez.
    if allowed_relevant and now <= grace_end and allowed is not None:
        return max(now, allowed)
    return tomorrow_start
