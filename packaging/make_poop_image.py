"""Gera a imagem do lembrete de cocô (dinossauro).

Rode com `uv run python packaging/make_poop_image.py` para regerar
`src/learning_helper/overlay/poop.png` (commitado no repositório).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 512
OUTPUT = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "learning_helper"
    / "overlay"
    / "poop.png"
)
BACKGROUND = (255, 241, 176, 255)
DINO = (76, 175, 80, 255)
DINO_DARK = (46, 125, 50, 255)
DINO_BELLY = (197, 225, 165, 255)
SPIKE = (255, 152, 0, 255)
EYE_WHITE = (255, 255, 255, 255)
PUPIL = (38, 50, 56, 255)
CHEEK = (255, 171, 145, 255)


def build_image(size: int = SIZE) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    margin = size // 16
    draw.rounded_rectangle(
        (margin, margin, size - margin, size - margin),
        radius=size // 5,
        fill=BACKGROUND,
    )

    # Cauda.
    draw.polygon(
        [
            (int(size * 0.18), int(size * 0.62)),
            (int(size * 0.05), int(size * 0.52)),
            (int(size * 0.16), int(size * 0.76)),
        ],
        fill=DINO,
    )
    # Corpo.
    draw.ellipse(
        (int(size * 0.22), int(size * 0.46), int(size * 0.68), int(size * 0.84)),
        fill=DINO,
    )
    # Pescoço e cabeça.
    draw.rounded_rectangle(
        (int(size * 0.47), int(size * 0.26), int(size * 0.64), int(size * 0.62)),
        radius=int(size * 0.07),
        fill=DINO,
    )
    draw.ellipse(
        (int(size * 0.46), int(size * 0.18), int(size * 0.86), int(size * 0.52)),
        fill=DINO,
    )
    # Focinho.
    draw.ellipse(
        (int(size * 0.70), int(size * 0.34), int(size * 0.93), int(size * 0.50)),
        fill=DINO,
    )
    # Barriga.
    draw.ellipse(
        (int(size * 0.31), int(size * 0.56), int(size * 0.55), int(size * 0.82)),
        fill=DINO_BELLY,
    )
    # Pernas.
    draw.rounded_rectangle(
        (int(size * 0.29), int(size * 0.74), int(size * 0.42), int(size * 0.90)),
        radius=int(size * 0.04),
        fill=DINO_DARK,
    )
    draw.rounded_rectangle(
        (int(size * 0.52), int(size * 0.74), int(size * 0.65), int(size * 0.90)),
        radius=int(size * 0.04),
        fill=DINO_DARK,
    )
    # Placas nas costas.
    for x, y in ((0.26, 0.44), (0.36, 0.34), (0.47, 0.27)):
        cx, cy = int(size * x), int(size * y)
        draw.polygon(
            [
                (cx - int(size * 0.045), cy + int(size * 0.07)),
                (cx, cy - int(size * 0.04)),
                (cx + int(size * 0.045), cy + int(size * 0.07)),
            ],
            fill=SPIKE,
        )
    # Olho e bochecha.
    draw.ellipse(
        (int(size * 0.67), int(size * 0.27), int(size * 0.78), int(size * 0.38)),
        fill=EYE_WHITE,
    )
    draw.ellipse(
        (int(size * 0.71), int(size * 0.30), int(size * 0.76), int(size * 0.35)),
        fill=PUPIL,
    )
    draw.ellipse(
        (int(size * 0.61), int(size * 0.39), int(size * 0.67), int(size * 0.44)),
        fill=CHEEK,
    )
    # Narina e sorriso.
    draw.ellipse(
        (int(size * 0.87), int(size * 0.39), int(size * 0.91), int(size * 0.42)),
        fill=DINO_DARK,
    )
    draw.arc(
        (int(size * 0.73), int(size * 0.39), int(size * 0.89), int(size * 0.47)),
        start=20,
        end=120,
        fill=DINO_DARK,
        width=max(3, size // 64),
    )
    return image


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    build_image().save(OUTPUT)
    print(f"Imagem gravada em {OUTPUT}")


if __name__ == "__main__":
    main()
