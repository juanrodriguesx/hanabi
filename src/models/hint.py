"""
Modelo de dica para o jogo Hanabi.

Este módulo define a estrutura de dicas dadas entre jogadores.
"""

from dataclasses import dataclass
from typing import List, Union
from .enums import Color, HintType


@dataclass
class Hint:
    """
    Representa uma dica dada a um jogador.
    
    Attributes:
        hint_type: Tipo da dica (HintType.COLOR ou HintType.NUMBER)
        hint_value: Valor da dica (Color ou int)
        target_player: Índice do jogador que recebeu a dica
        giver_player: Índice do jogador que deu a dica
        affected_positions: Posições das cartas que correspondem à dica
        turn_number: Número do turno em que a dica foi dada
    """
    hint_type: HintType
    hint_value: Union[Color, int]
    target_player: int
    giver_player: int
    affected_positions: List[int]
    turn_number: int
    
    def __str__(self) -> str:
        """Retorna representação em string da dica."""
        value_str = self.hint_value.value if isinstance(self.hint_value, Color) else str(self.hint_value)
        type_str = "cor" if self.hint_type == HintType.COLOR else "número"
        return f"Dica de {type_str} '{value_str}' para jogador {self.target_player}"
    
    def to_dict(self) -> dict:
        """
        Converte a dica para dicionário para serialização.
        
        Returns:
            Dicionário com os dados da dica
        """
        hint_value_serialized = (
            self.hint_value.name if isinstance(self.hint_value, Color) 
            else self.hint_value
        )
        
        return {
            "hint_type": self.hint_type.value,
            "hint_value": hint_value_serialized,
            "target_player": self.target_player,
            "giver_player": self.giver_player,
            "affected_positions": self.affected_positions,
            "turn_number": self.turn_number
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Hint':
        """
        Cria uma dica a partir de um dicionário.
        
        Args:
            data: Dicionário com os dados da dica
            
        Returns:
            Nova instância de Hint
        """
        hint_type = HintType(data["hint_type"])
        
        # Converte hint_value baseado no tipo
        if hint_type == HintType.COLOR:
            hint_value = Color[data["hint_value"]]
        else:
            hint_value = data["hint_value"]
        
        return cls(
            hint_type=hint_type,
            hint_value=hint_value,
            target_player=data["target_player"],
            giver_player=data["giver_player"],
            affected_positions=data["affected_positions"],
            turn_number=data["turn_number"]
        )
