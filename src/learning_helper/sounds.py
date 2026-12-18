"""Reprodução assíncrona dos sons curtos de acerto e erro.

Não depende de Tk. No Windows usa o `winsound` da biblioteca padrão; no Linux
tenta os players mais comuns instalados no sistema. Qualquer falha é apenas
registrada no log: o aplicativo continua funcionando em silêncio.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

LOGGER = logging.getLogger(__name__)

SOUND_FILES = {
    "correct": "acerto.wav",
    "wrong": "erro.wav",
}

# Cada player recebe o caminho do WAV por último e roda sem bloquear a UI.
LINUX_PLAYERS: tuple[tuple[str, Callable[[Path], list[str]]], ...] = (
    ("paplay", lambda path: ["paplay", str(path)]),
    ("pw-play", lambda path: ["pw-play", str(path)]),
    ("aplay", lambda path: ["aplay", "-q", str(path)]),
    (
        "ffplay",
        lambda path: [
            "ffplay",
            "-nodisp",
            "-autoexit",
            "-loglevel",
            "quiet",
            str(path),
        ],
    ),
)


def sound_path(name: str) -> Path:
    try:
        filename = SOUND_FILES[name]
    except KeyError as exc:
        raise ValueError(f"Som desconhecido: {name}") from exc
    return Path(__file__).with_name("overlay") / "sounds" / filename


class SoundPlayer:
    def __init__(
        self,
        *,
        platform: str | None = None,
        which: Callable[[str], str | None] = shutil.which,
        popen: Callable[..., object] = subprocess.Popen,
        winsound_module=None,
    ) -> None:
        self._platform = platform or sys.platform
        self._which = which
        self._popen = popen
        self._winsound_module = winsound_module
        self._searched_linux = False
        self._linux_builder: Callable[[Path], list[str]] | None = None
        self._warned_missing_player = False

    def play(self, sound: str) -> bool:
        path = sound_path(sound)
        try:
            if not path.is_file():
                LOGGER.warning("Arquivo de som não encontrado: %s", path)
                return False
            if self._platform == "win32":
                return self._play_windows(path)
            return self._play_linux(path)
        except Exception:
            LOGGER.exception("Falha ao reproduzir o som %s", sound)
            return False

    def _play_windows(self, path: Path) -> bool:
        if self._winsound_module is None:
            import winsound

            module = winsound
        else:
            module = self._winsound_module
        flags = module.SND_FILENAME | module.SND_ASYNC | module.SND_NODEFAULT
        module.PlaySound(str(path), flags)
        return True

    def _find_linux_builder(self) -> Callable[[Path], list[str]] | None:
        if not self._searched_linux:
            self._searched_linux = True
            for name, builder in LINUX_PLAYERS:
                if self._which(name):
                    self._linux_builder = builder
                    break
        return self._linux_builder

    def _play_linux(self, path: Path) -> bool:
        builder = self._find_linux_builder()
        if builder is None:
            if not self._warned_missing_player:
                self._warned_missing_player = True
                LOGGER.warning(
                    "Nenhum player de áudio encontrado (paplay, pw-play, aplay "
                    "ou ffplay); os sons ficarão desativados."
                )
            return False
        self._popen(
            builder(path),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
