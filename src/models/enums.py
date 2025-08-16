"""
Enumerações e tipos básicos para o jogo Hanabi.

Este módulo define as enumerações e tipos fundamentais usados em todo o sistema.
"""

from enum import Enum


class Color(Enum):
    """Enumera as cores disponíveis no jogo Hanabi."""
    BLUE = "azul"
    RED = "vermelho"
    GREEN = "verde"
    YELLOW = "amarelo"
    WHITE = "branco"
    
    @classmethod
    def get_all_colors(cls):
        """Retorna lista com todas as cores disponíveis."""
        return list(cls)
    
    def __str__(self) -> str:
        """Retorna representação em string da cor."""
        return self.value


class GameStatus(Enum):
    """Status possíveis do jogo."""
    NOT_STARTED = "não_iniciado"
    IN_PROGRESS = "em_andamento"
    COMPLETED_SUCCESS = "completado_sucesso"
    COMPLETED_FAILURE = "completado_falha"
    ABORTED = "abortado"


class ActionType(Enum):
    """Tipos de ações possíveis no jogo."""
    GIVE_HINT = "dar_dica"
    PLAY_CARD = "jogar_carta"
    DISCARD_CARD = "descartar_carta"


class HintType(Enum):
    """Tipos de dicas possíveis."""
    COLOR = "color"
    NUMBER = "number"
