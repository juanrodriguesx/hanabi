"""
Ação de descartar carta no jogo Hanabi.

Este módulo implementa a ação de descartar uma carta para recuperar fichas de dica.
"""

from typing import TYPE_CHECKING
from .base_action import BaseAction
from ..exceptions import InvalidActionException

if TYPE_CHECKING:
    from ..game_engine import GameEngine


class DiscardCardAction(BaseAction):
    """
    Ação de descartar uma carta.
    
    O jogador remove uma carta de sua mão, a coloca na pilha de descarte
    e recupera uma ficha de dica (se não estiver no máximo).
    """
    
    def __init__(self, player_id: int, card_position: int):
        """
        Inicializa a ação de descartar carta.
        
        Args:
            player_id: ID do jogador que está descartando a carta
            card_position: Posição da carta na mão do jogador (0-indexed)
        """
        super().__init__(player_id)
        self.card_position = card_position
        
        if card_position < 0:
            raise InvalidActionException("Posição da carta deve ser não negativa")
    
    def is_valid(self, game_engine: 'GameEngine') -> bool:
        """
        Verifica se é possível descartar a carta.
        
        Condições para validade:
        - Deve ser o turno do jogador
        - A posição da carta deve ser válida
        - O jogador deve ter uma carta na posição especificada
        - Só faz sentido descartar se não estiver com fichas de dica no máximo
        """
        try:
            # Verifica se é o turno do jogador
            if game_engine.game_state.current_player != self.player_id:
                return False
            
            # Verifica se a posição é válida
            player = game_engine.player_service.get_player(self.player_id)
            if not 0 <= self.card_position < player.hand_size:
                return False
            
            # Tecnicamente sempre é possível descartar, mesmo com fichas máximas
            # (a ficha extra simplesmente não é ganha)
            return True
            
        except Exception:
            return False
    
    def execute(self, game_engine: 'GameEngine') -> dict:
        """
        Executa a ação de descartar carta.
        
        Args:
            game_engine: Motor do jogo
            
        Returns:
            Dicionário com resultado da execução
        """
        if not self.is_valid(game_engine):
            raise InvalidActionException("Não é possível descartar esta carta")
        
        # Remove a carta da mão do jogador
        card = game_engine.player_service.discard_card_from_hand(self.player_id, self.card_position)
        
        # Descarta a carta e ganha ficha de dica
        hint_tokens_before = game_engine.game_state.hint_tokens
        game_engine.game_state.discard_card(card)
        hint_tokens_after = game_engine.game_state.hint_tokens
        
        result = {
            "success": True,
            "action_type": self.get_action_type(),
            "card_discarded": card.to_dict(),
            "card_position": self.card_position,
            "hint_tokens_before": hint_tokens_before,
            "hint_tokens_after": hint_tokens_after,
            "hint_token_gained": hint_tokens_after > hint_tokens_before,
            "message": f"Carta {card} descartada"
        }
        
        if hint_tokens_after > hint_tokens_before:
            result["message"] += " - ficha de dica recuperada"
        else:
            result["message"] += " - já estava com máximo de fichas de dica"
        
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
        return "discard_card"
    
    def get_description(self) -> str:
        """Retorna descrição da ação."""
        return f"Jogador {self.player_id} descarta carta na posição {self.card_position}"
    
    def to_dict(self) -> dict:
        """Converte a ação para dicionário."""
        base_dict = super().to_dict()
        base_dict.update({
            "card_position": self.card_position
        })
        return base_dict
