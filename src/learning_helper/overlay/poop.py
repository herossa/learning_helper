from __future__ import annotations

from collections.abc import Callable

import customtkinter

from learning_helper.overlay.countdown import CARD_COLOR, IMAGE_SIZE, SUBTITLE_COLOR
from learning_helper.overlay.images import load_poop_image


class PoopReminderPanel(customtkinter.CTkFrame):
    """Tela do lembrete de cocô com pergunta e dois botões de resposta.

    Não fecha sozinha: permanece na tela até a criança escolher "Já fui hoje"
    ou "Me lembre em 5 minutos" (ou o adulto interromper pelo atalho).
    """

    def __init__(
        self,
        parent,
        *,
        message: str,
        on_done: Callable[[], None],
        on_snooze: Callable[[], None],
    ) -> None:
        super().__init__(parent, corner_radius=24, fg_color=CARD_COLOR)
        self._on_done = on_done
        self._on_snooze = on_snooze
        self._answered = False

        customtkinter.CTkLabel(
            self,
            text=message,
            font=("Arial", 32, "bold"),
            justify="center",
            wraplength=700,
        ).pack(pady=(36, 8))

        self._image = customtkinter.CTkImage(
            light_image=load_poop_image(),
            size=(IMAGE_SIZE, IMAGE_SIZE),
        )
        customtkinter.CTkLabel(self, image=self._image, text="").pack(pady=8)

        customtkinter.CTkLabel(
            self,
            text="Escolha uma opção:",
            font=("Arial", 18),
            text_color=SUBTITLE_COLOR,
            justify="center",
        ).pack(pady=(4, 14))

        buttons = customtkinter.CTkFrame(self, fg_color="transparent")
        buttons.pack(pady=(0, 36))
        self._done_button = customtkinter.CTkButton(
            buttons,
            text="Já fui hoje",
            width=250,
            height=64,
            font=("Arial", 21, "bold"),
            command=self._handle_done,
        )
        self._done_button.pack(side="left", padx=(0, 14))
        self._snooze_button = customtkinter.CTkButton(
            buttons,
            text="Me lembre em 5 minutos",
            width=290,
            height=64,
            font=("Arial", 21),
            fg_color="transparent",
            border_width=1,
            text_color="#333333",
            command=self._handle_snooze,
        )
        self._snooze_button.pack(side="left")

    def _handle_done(self) -> None:
        if self._answered:
            return
        self._answered = True
        self._on_done()

    def _handle_snooze(self) -> None:
        if self._answered:
            return
        self._answered = True
        self._on_snooze()
