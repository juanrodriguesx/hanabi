"""
Pacote principal do jogo Hanabi - Implementação de microsserviços.

Este pacote implementa um backend completo para o jogo de cartas cooperativo
Hanabi usando uma arquitetura de microsserviços bem estruturada.

Módulos:
- models: Classes de dados (Card, Player, Hint, etc.)
- services: Lógica de negócio (DeckService, PlayerService, GameStateService)
- actions: Ações do jogo (GiveHintAction, PlayCardAction, DiscardCardAction)
- exceptions: Exceções customizadas
- game_engine: Motor principal que integra todos os serviços

Exemplo de uso:
    >>> from src import create_game, GiveHintAction, Color, HintType
    >>> game = create_game(3, ["Alice", "Bob", "Carol"])
    >>> action = GiveHintAction(0, 1, HintType.COLOR, Color.BLUE)
    >>> result = game.execute_action(action)
"""

from .game_engine import GameEngine, create_game

# Importa modelos principais
from .models import (
    Color, GameStatus, ActionType, HintType,
    Card, Hint, Player
)

# Importa serviços
from .services import (
    DeckService, PlayerService, GameStateService
)

# Importa ações
from .actions import (
    BaseAction, GiveHintAction, PlayCardAction, DiscardCardAction
)

# Importa exceções
from .exceptions import (
    HanabiException, InvalidActionException, GameOverException,
    InvalidGameStateException, PlayerNotFoundException,
    InvalidCardException, InsufficientResourcesException
)

__version__ = "1.0.0"
__author__ = "Hanabi Team"
__description__ = "Backend completo do jogo Hanabi usando arquitetura de microsserviços"

__all__ = [
    # Motor principal
    'GameEngine',
    'create_game',
    
    # Modelos
    'Color',
    'GameStatus', 
    'ActionType',
    'HintType',
    'Card',
    'Hint',
    'Player',
    
    # Serviços
    'DeckService',
    'PlayerService',
    'GameStateService',
    
    # Ações
    'BaseAction',
    'GiveHintAction',
    'PlayCardAction',
    'DiscardCardAction',
    
    # Exceções
    'HanabiException',
    'InvalidActionException',
    'GameOverException',
    'InvalidGameStateException',
    'PlayerNotFoundException',
    'InvalidCardException',
    'InsufficientResourcesException'
]
