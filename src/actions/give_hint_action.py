"""
Ação de dar dica no jogo Hanabi.

Este módulo implementa a ação de dar dicas entre jogadores.
"""

from typing import List, Union, TYPE_CHECKING
from .base_action import BaseAction
from ..models import Color, HintType, Hint
from ..exceptions import InvalidActionException, InsufficientResourcesException

if TYPE_CHECKING:
    from ..game_engine import GameEngine


class GiveHintAction(BaseAction):
    """
    Ação de dar uma dica a outro jogador.
    
    Permite que um jogador dê informações sobre cor ou número
    das cartas de outro jogador.
    """
    
    def __init__(self, player_id: int, target_player: int, hint_type: HintType, hint_value: Union[Color, int]):
        """
        Inicializa a ação de dar dica.
        
        Args:
            player_id: ID do jogador que está dando a dica
            target_player: ID do jogador que receberá a dica
            hint_type: Tipo da dica (HintType.COLOR ou HintType.NUMBER)
            hint_value: Valor da dica (Color ou int 1-5)
        """
        super().__init__(player_id)
        self.target_player = target_player
        self.hint_type = hint_type
        self.hint_value = hint_value
        
        # Validações básicas
        self._validate_hint_value()
    
    def _validate_hint_value(self) -> None:
        """Valida se o valor da dica é apropriado para o tipo."""
        if self.hint_type == HintType.COLOR:
            if not isinstance(self.hint_value, Color):
                raise InvalidActionException("Dica de cor deve usar uma instância de Color")
        elif self.hint_type == HintType.NUMBER:
            if not isinstance(self.hint_value, int) or not 1 <= self.hint_value <= 5:
                raise InvalidActionException("Dica de número deve ser um inteiro entre 1 e 5")
        else:
            raise InvalidActionException(f"Tipo de dica inválido: {self.hint_type}")
    
    def is_valid(self, game_engine: 'GameEngine') -> bool:
        """
        Verifica se é possível dar a dica.
        
        Condições para validade:
        - Deve haver fichas de dica disponíveis
        - Jogador alvo deve ser diferente do jogador atual
        - Jogador alvo deve existir
        - Deve ser o turno do jogador que está dando a dica
        - A dica deve afetar pelo menos uma carta
        """
        try:
            # Verifica se é o turno do jogador
            if game_engine.game_state.current_player != self.player_id:
                return False
            
            # Verifica se há fichas de dica
            if game_engine.game_state.hint_tokens <= 0:
                return False
            
            # Verifica se jogador alvo é válido e diferente
            if (self.target_player == self.player_id or 
                not 0 <= self.target_player < game_engine.player_service.get_players_count()):
                return False
            
            # Verifica se a dica afeta pelo menos uma carta
            affected_positions = self._get_affected_positions(game_engine)
            return len(affected_positions) > 0
            
        except Exception:
            return False
    
    def _get_affected_positions(self, game_engine: 'GameEngine') -> List[int]:
        """
        Encontra as posições das cartas que correspondem à dica.
        
        Args:
            game_engine: Motor do jogo
            
        Returns:
            Lista com posições das cartas afetadas
        """
        target_player = game_engine.player_service.get_player(self.target_player)
        affected_positions = []
        
        for i, card in enumerate(target_player.hand):
            if card.matches_hint(self.hint_type, self.hint_value):
                affected_positions.append(i)
        
        return affected_positions
    
    def execute(self, game_engine: 'GameEngine') -> dict:
        """
        Executa a ação de dar dica.
        
        Args:
            game_engine: Motor do jogo
            
        Returns:
            Dicionário com resultado da execução
        """
        if not self.is_valid(game_engine):
            raise InvalidActionException("Não é possível dar dica no momento")
        
        # Verifica recursos
        if game_engine.game_state.hint_tokens <= 0:
            raise InsufficientResourcesException("fichas de dica", 1, game_engine.game_state.hint_tokens)
        
        # Encontra cartas afetadas
        affected_positions = self._get_affected_positions(game_engine)
        
        if not affected_positions:
            raise InvalidActionException("Dica deve afetar pelo menos uma carta")
        
        # Cria e entrega a dica
        hint = Hint(
            hint_type=self.hint_type,
            hint_value=self.hint_value,
            target_player=self.target_player,
            giver_player=self.player_id,
            affected_positions=affected_positions,
            turn_number=game_engine.game_state.turn_number
        )
        
        # Entrega a dica ao jogador
        game_engine.player_service.give_hint(hint)
        
        # Usa ficha de dica
        game_engine.game_state.use_hint_token()
        
        return {
            "success": True,
            "action_type": self.get_action_type(),
            "hint": hint.to_dict(),
            "affected_positions": affected_positions,
            "hint_tokens_remaining": game_engine.game_state.hint_tokens
        }
    
    def get_action_type(self) -> str:
        """Retorna o tipo da ação."""
        return "give_hint"
    
    def get_description(self) -> str:
        """Retorna descrição da ação."""
        hint_type_str = "cor" if self.hint_type == HintType.COLOR else "número"
        hint_value_str = self.hint_value.value if isinstance(self.hint_value, Color) else str(self.hint_value)
        
        return f"Jogador {self.player_id} dá dica de {hint_type_str} '{hint_value_str}' para jogador {self.target_player}"
    
    def to_dict(self) -> dict:
        """Converte a ação para dicionário."""
        base_dict = super().to_dict()
        
        hint_value_serialized = (
            self.hint_value.name if isinstance(self.hint_value, Color) 
            else self.hint_value
        )
        
        base_dict.update({
            "target_player": self.target_player,
            "hint_type": self.hint_type.value,
            "hint_value": hint_value_serialized
        })
        
        return base_dict
