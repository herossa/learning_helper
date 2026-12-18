"""Gera os sons curtos de acerto e erro usados no overlay.

Rode com `uv run python packaging/make_sounds.py` para regerar os arquivos em
`src/learning_helper/overlay/sounds/` (commitados no repositório).
"""

from __future__ import annotations

import math
import sys
import wave
from array import array
from pathlib import Path

SAMPLE_RATE = 44100
OUTPUT_DIR = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "learning_helper"
    / "overlay"
    / "sounds"
)

# Cada nota termina com um decaimento suave para não estalar nos alto-falantes.
CORRECT_NOTES = ((523.25, 0.13), (659.25, 0.13), (783.99, 0.24))
WRONG_NOTES = ((392.00, 0.18), (293.66, 0.28))


def _render_note(frequency: float, duration: float, volume: float) -> array:
    count = int(SAMPLE_RATE * duration)
    samples = array("h")
    for index in range(count):
        moment = index / SAMPLE_RATE
        attack = min(1.0, moment / 0.012)
        release = min(1.0, (duration - moment) / 0.045)
        decay = max(0.0, 1.0 - moment / duration) ** 0.6
        envelope = max(0.0, min(attack, release)) * (0.35 + 0.65 * decay)
        wave_value = math.sin(2 * math.pi * frequency * moment)
        wave_value += 0.25 * math.sin(4 * math.pi * frequency * moment)
        sample = int(32767 * volume * envelope * wave_value / 1.25)
        samples.append(max(-32767, min(32767, sample)))
    return samples


def build_sound(notes: tuple[tuple[float, float], ...], volume: float) -> array:
    samples = array("h")
    for frequency, duration in notes:
        samples.extend(_render_note(frequency, duration, volume))
    return samples


def write_wav(path: Path, samples: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = samples
    if sys.byteorder != "little":
        data = array("h", samples)
        data.byteswap()
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(data.tobytes())


def main() -> None:
    write_wav(OUTPUT_DIR / "acerto.wav", build_sound(CORRECT_NOTES, 0.38))
    write_wav(OUTPUT_DIR / "erro.wav", build_sound(WRONG_NOTES, 0.3))
    print(f"Sons gravados em {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
