from __future__ import annotations

from dataclasses import dataclass

MODULE_ORDER = (
    "colors",
    "not_colors",
    "compare",
    "math",
    "problems",
    "questions",
    "reading",
)
MODULE_LABELS = {
    "colors": "Cores",
    "not_colors": "Cores diferentes",
    "compare": "Comparação",
    "math": "Contas",
    "problems": "Problemas",
    "questions": "Perguntas",
    "reading": "Leitura",
}
DEFAULT_UNLOCKED = ("colors",)
MAX_LEVEL = 5
ACCURACY_WINDOW = 10
UNLOCK_THRESHOLD = 0.8
LEVEL_UP_THRESHOLD = 0.8
LEVEL_DOWN_THRESHOLD = 0.4

MIN_INTERVAL_SECONDS = 60
MAX_INTERVAL_SECONDS = 5 * 60
INITIAL_INTERVAL_SECONDS = 3 * 60
INTERVAL_STEP_SECONDS = 30
MIN_PAUSE_AFTER_ANSWER_SECONDS = 60
ADULT_PAUSE_SECONDS = 30 * 60
DEBUG_INTERVAL_SECONDS = 10
FEEDBACK_MS = 1000

# Depois de uma resposta errada, a tela fica bloqueada com uma contagem
# regressiva antes de liberar o computador novamente.
WRONG_ANSWER_WAIT_SECONDS = 60
DEBUG_WRONG_ANSWER_WAIT_SECONDS = 10
# As alternativas só podem ser acionadas depois deste tempo.
ANSWER_UNLOCK_DELAY_MS = 5 * 1000

# Limite diário de uso: o tempo é contado enquanto o app está em execução.
DAILY_USAGE_LIMIT_SECONDS = 2 * 60 * 60
DEBUG_DAILY_USAGE_LIMIT_SECONDS = 2 * 60
DAILY_USAGE_TICK_MS = 10 * 1000
DAILY_USAGE_FLUSH_SECONDS = 30
EXTENSION_MINUTES_MIN = 1
EXTENSION_MINUTES_MAX = 240
EXTENSION_PASSWORD_MIN_LENGTH = 4

# Lembrete de banheiro: não é desafio, apenas bloqueia a tela por um tempo.
BATHROOM_INTERVAL_SECONDS = 30 * 60
BATHROOM_DURATION_SECONDS = 60
# Quando um desafio está na tela, o lembrete tenta de novo depois disso.
BATHROOM_DEFER_SECONDS = 15
DEBUG_BATHROOM_INTERVAL_SECONDS = 20
DEBUG_BATHROOM_DURATION_SECONDS = 10

# Lembrete de cocô: aparece dentro de uma janela de horário configurável.
# Fica na tela até a criança escolher um dos botões (ou o adulto interromper).
POOP_WINDOW_START = "18:00"
POOP_WINDOW_END = "20:00"
POOP_REMINDER_INTERVAL_SECONDS = 30 * 60
POOP_SNOOZE_SECONDS = 5 * 60

ADULT_SHORTCUT = "<Control-Alt-Shift-p>"
ADULT_SHORTCUT_LABEL = "Control+Alt+Shift+P"


@dataclass(frozen=True)
class RuntimeConfig:
    debug: bool = False

    def delay_ms(self, adaptive_seconds: int, minimum: int, maximum: int) -> int:
        if self.debug:
            return DEBUG_INTERVAL_SECONDS * 1000
        bounded = max(minimum, min(maximum, adaptive_seconds))
        return bounded * 1000
