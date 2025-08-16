"""
Motor principal do jogo Hanabi.

Este módulo integra todos os serviços e fornece a interface principal
para controlar um jogo de Hanabi.
"""

from typing import List, Dict, Optional, Union
from .models import Color, HintType, GameStatus
from .services import DeckService, PlayerService, GameStateService
from .actions import BaseAction, GiveHintAction, PlayCardAction, DiscardCardAction
from .exceptions import (
    InvalidActionException, 
    GameOverException,
    InvalidGameStateException,
    PlayerNotFoundException
)


class GameEngine:
    """
    Motor principal que coordena todos os aspectos do jogo Hanabi.
    
    Esta classe integra todos os serviços e fornece uma interface
    unificada para gerenciar partidas de Hanabi.
    """
    
    def __init__(self, num_players: int, player_names: Optional[List[str]] = None):
        """
        Inicializa um novo jogo de Hanabi.
        
        Args:
            num_players: Número de jogadores (2-5)
            player_names: Nomes dos jogadores (opcional)
            
        Raises:
            InvalidActionException: Se número de jogadores for inválido
        """
        if not 2 <= num_players <= 5:
            raise InvalidActionException("Número de jogadores deve estar entre 2 e 5")
        
        # Inicializa serviços
        self.deck_service = DeckService()
        self.player_service = PlayerService()
        self.game_state = GameStateService(num_players)
        
        # Configura jogadores
        self._setup_players(num_players, player_names)
        
        # Distribui cartas iniciais
        self._deal_initial_cards()
        
        # Inicia o jogo
        self.game_state.start_game()
    
    def _setup_players(self, num_players: int, player_names: Optional[List[str]]) -> None:
        """
        Configura os jogadores para o jogo.
        
        Args:
            num_players: Número de jogadores
            player_names: Nomes dos jogadores (opcional)
        """
        self.player_service.create_players(num_players, player_names)
    
    def _deal_initial_cards(self) -> None:
        """Distribui as cartas iniciais para todos os jogadores."""
        num_players = self.player_service.get_players_count()
        hand_size = 5 if num_players <= 3 else 4
        
        # Prepara cartas para cada jogador
        cards_per_player = []
        for _ in range(num_players):
            player_cards = self.deck_service.draw_multiple_cards(hand_size)
            cards_per_player.append(player_cards)
        
        # Distribui as cartas
        self.player_service.distribute_cards(cards_per_player)
    
    def execute_action(self, action: BaseAction) -> Dict:
        """
        Executa uma ação no jogo.
        
        Args:
            action: A ação a ser executada
            
        Returns:
            Dicionário com o resultado da execução
            
        Raises:
            GameOverException: Se o jogo já terminou
            InvalidActionException: Se a ação for inválida
        """
        if self.game_state.is_game_over:
            raise GameOverException("O jogo já terminou")
        
        # Valida e executa a ação
        if not action.is_valid(self):
            raise InvalidActionException(f"Ação inválida: {action.get_description()}")
        
        result = action.execute(self)
        
        # Avança turno se o jogo não terminou
        if not self.game_state.is_game_over:
            self._advance_turn()
        
        # Adiciona informações do estado atual ao resultado
        result.update({
            "game_state": self.get_current_game_state(),
            "is_game_over": self.game_state.is_game_over
        })
        
        return result
    
    def _advance_turn(self) -> None:
        """Avança para o próximo jogador."""
        self.game_state.advance_turn()
    
    def get_visible_game_state(self, player_id: int) -> Dict:
        """
        Retorna o estado do jogo visível para um jogador específico.
        
        Args:
            player_id: ID do jogador solicitante
            
        Returns:
            Dicionário com informações visíveis do jogo
        """
        if not 0 <= player_id < self.player_service.get_players_count():
            raise PlayerNotFoundException(player_id)
        
        # Cartas dos outros jogadores (visíveis)
        other_players_hands = self.player_service.get_player_visible_hands(player_id)
        
        # Informações do próprio jogador
        current_player = self.player_service.get_player(player_id)
        
        return {
            "player_id": player_id,
            "current_player": self.game_state.current_player,
            "is_your_turn": self.game_state.current_player == player_id,
            "other_players_hands": {
                pid: [card.to_dict() for card in hand] 
                for pid, hand in other_players_hands.items()
            },
            "own_hand_size": current_player.hand_size,
            "hints_received": [hint.to_dict() for hint in current_player.hints_received],
            "firework_piles": self.game_state.get_firework_status(),
            "discard_pile_size": len(self.game_state.discard_pile),
            "hint_tokens": self.game_state.hint_tokens,
            "error_tokens": self.game_state.error_tokens,
            "deck_size": self.deck_service.cards_remaining(),
            "score": self.game_state.score,
            "max_score": self.game_state.max_possible_score,
            "is_game_over": self.game_state.is_game_over,
            "game_status": self.game_state.game_status.value,
            "turn_number": self.game_state.turn_number
        }
    
    def get_current_game_state(self) -> Dict:
        """
        Retorna o estado geral atual do jogo (visão administrativa).
        
        Returns:
            Dicionário com o estado completo do jogo
        """
        return {
            "game_state": self.game_state.to_dict(),
            "players": self.player_service.get_players_summary(),
            "deck": self.deck_service.to_dict()
        }
    
    def get_possible_actions(self, player_id: int) -> List[str]:
        """
        Retorna as ações possíveis para um jogador.
        
        Args:
            player_id: ID do jogador
            
        Returns:
            Lista de strings descrevendo ações possíveis
        """
        if (self.game_state.is_game_over or 
            player_id != self.game_state.current_player or
            not 0 <= player_id < self.player_service.get_players_count()):
            return []
        
        actions = []
        
        # Ações de jogar e descartar cartas
        player = self.player_service.get_player(player_id)
        for i in range(player.hand_size):
            actions.append(f"play_card_{i}")
            actions.append(f"discard_card_{i}")
        
        # Ações de dar dicas (se há fichas de dica)
        if self.game_state.hint_tokens > 0:
            for target_id in range(self.player_service.get_players_count()):
                if target_id != player_id:
                    # Dicas de cor
                    for color in Color:
                        actions.append(f"hint_color_{target_id}_{color.name.lower()}")
                    # Dicas de número
                    for number in range(1, 6):
                        actions.append(f"hint_number_{target_id}_{number}")
        
        return actions
    
    def create_action_from_string(self, player_id: int, action_string: str) -> BaseAction:
        """
        Cria uma ação a partir de uma string de comando.
        
        Args:
            player_id: ID do jogador executando a ação
            action_string: String descrevendo a ação
            
        Returns:
            Instância da ação correspondente
            
        Raises:
            InvalidActionException: Se a string de ação for inválida
        """
        parts = action_string.split('_')
        
        if len(parts) < 2:
            raise InvalidActionException(f"Formato de ação inválido: {action_string}")
        
        action_type = parts[0]
        
        if action_type == "play" and len(parts) == 3:
            # play_card_N
            try:
                position = int(parts[2])
                return PlayCardAction(player_id, position)
            except ValueError:
                raise InvalidActionException(f"Posição inválida na ação: {action_string}")
        
        elif action_type == "discard" and len(parts) == 3:
            # discard_card_N
            try:
                position = int(parts[2])
                return DiscardCardAction(player_id, position)
            except ValueError:
                raise InvalidActionException(f"Posição inválida na ação: {action_string}")
        
        elif action_type == "hint" and len(parts) == 4:
            # hint_type_target_value
            hint_type_str = parts[1]
            try:
                target_player = int(parts[2])
                value_str = parts[3]
                
                if hint_type_str == "color":
                    color = Color[value_str.upper()]
                    return GiveHintAction(player_id, target_player, HintType.COLOR, color)
                elif hint_type_str == "number":
                    number = int(value_str)
                    return GiveHintAction(player_id, target_player, HintType.NUMBER, number)
                else:
                    raise InvalidActionException(f"Tipo de dica inválido: {hint_type_str}")
                    
            except (ValueError, KeyError):
                raise InvalidActionException(f"Valores inválidos na ação: {action_string}")
        
        raise InvalidActionException(f"Ação não reconhecida: {action_string}")
    
    def get_game_summary(self) -> Dict:
        """
        Retorna um resumo final do jogo.
        
        Returns:
            Dicionário com resumo da partida
        """
        return {
            "final_score": self.game_state.score,
            "max_possible_score": self.game_state.max_possible_score,
            "success_rate": self.game_state.score / self.game_state.max_possible_score,
            "game_status": self.game_state.game_status.value,
            "total_turns": self.game_state.turn_number,
            "firework_status": self.game_state.get_firework_status(),
            "cards_remaining": self.deck_service.cards_remaining(),
            "tokens_remaining": {
                "hint": self.game_state.hint_tokens,
                "error": self.game_state.error_tokens
            },
            "progress": self.game_state.get_game_progress()
        }
    
    def abort_game(self, reason: str = "Jogo abortado pelo usuário") -> None:
        """
        Aborta o jogo prematuramente.
        
        Args:
            reason: Razão do abort
        """
        self.game_state.abort_game(reason)


def create_game(num_players: int, player_names: Optional[List[str]] = None) -> GameEngine:
    """
    Função de conveniência para criar um novo jogo.
    
    Args:
        num_players: Número de jogadores
        player_names: Nomes dos jogadores (opcional)
        
    Returns:
        Nova instância do motor do jogo Hanabi
    """
    return GameEngine(num_players, player_names)
