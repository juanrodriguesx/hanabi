"""
Ação de jogar carta no jogo Hanabi.

Este módulo implementa a ação de jogar uma carta nas pilhas de fogo.
"""

from typing import TYPE_CHECKING
from .base_action import BaseAction
from ..exceptions import InvalidActionException

if TYPE_CHECKING:
    from ..game_engine import GameEngine


class PlayCardAction(BaseAction):
    """
    Ação de jogar uma carta nas pilhas de fogo.
    
    O jogador tenta colocar uma carta na pilha correspondente.
    Se a carta for válida, é adicionada à pilha. Caso contrário,
    é descartada e uma ficha de erro é perdida.
    """
    
    def __init__(self, player_id: int, card_position: int):
        """
        Inicializa a ação de jogar carta.
        
        Args:
            player_id: ID do jogador que está jogando a carta
            card_position: Posição da carta na mão do jogador (0-indexed)
        """
        super().__init__(player_id)
        self.card_position = card_position
        
        if card_position < 0:
            raise InvalidActionException("Posição da carta deve ser não negativa")
    
    def is_valid(self, game_engine: 'GameEngine') -> bool:
        """
        Verifica se é possível jogar a carta.
        
        Condições para validade:
        - Deve ser o turno do jogador
        - A posição da carta deve ser válida
        - O jogador deve ter uma carta na posição especificada
        """
        try:
            # Verifica se é o turno do jogador
            if game_engine.game_state.current_player != self.player_id:
                return False
            
            # Verifica se a posição é válida
            player = game_engine.player_service.get_player(self.player_id)
            return 0 <= self.card_position < player.hand_size
            
        except Exception:
            return False
    
    def execute(self, game_engine: 'GameEngine') -> dict:
        """
        Executa a ação de jogar carta.
        
        Args:
            game_engine: Motor do jogo
            
        Returns:
            Dicionário com resultado da execução
        """
        if not self.is_valid(game_engine):
            raise InvalidActionException("Não é possível jogar esta carta")
        
        # Remove a carta da mão do jogador
        card = game_engine.player_service.play_card_from_hand(self.player_id, self.card_position)
        
        # Tenta jogar a carta na pilha correspondente
        play_successful = game_engine.game_state.play_card(card)
        
        result = {
            "success": True,
            "action_type": self.get_action_type(),
            "card_played": card.to_dict(),
            "card_position": self.card_position,
            "play_successful": play_successful,
            "score": game_engine.game_state.score
        }
        
        if play_successful:
            result.update({
                "message": f"Carta {card} jogada com sucesso!",
                "firework_level": game_engine.game_state.firework_piles[card.color],
                "hint_tokens": game_engine.game_state.hint_tokens  # Pode ter ganhado por completar pilha
            })
        else:
            result.update({
                "message": f"Carta {card} não pode ser jogada - descartada",
                "error_tokens": game_engine.game_state.error_tokens
            })
        
        # Tenta dar nova carta ao jogador se o baralho não estiver vazio
        new_card = game_engine.deck_service.draw_card()
        if new_card and game_engine.player_service.can_player_receive_card(self.player_id):
            game_engine.player_service.add_card_to_player(self.player_id, new_card)
            result["new_card_drawn"] = True
        else:
            result["new_card_drawn"] = False
        
        # Verifica se o baralho acabou (inicia rodadas finais)
        if game_engine.deck_service.is_empty():
            game_engine.game_state.trigger_final_turns()
            result["final_turns_triggered"] = True
        
        return result
    
    def get_action_type(self) -> str:
        """Retorna o tipo da ação."""
        return "play_card"
    
    def get_description(self) -> str:
        """Retorna descrição da ação."""
        return f"Jogador {self.player_id} joga carta na posição {self.card_position}"
    
    def to_dict(self) -> dict:
        """Converte a ação para dicionário."""
        base_dict = super().to_dict()
        base_dict.update({
            "card_position": self.card_position
        })
        return base_dict
