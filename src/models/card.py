"""
Modelo de carta para o jogo Hanabi.

Este módulo define a estrutura básica de uma carta do jogo.
"""

from dataclasses import dataclass
from typing import Union
from .enums import Color, HintType
from ..exceptions import InvalidCardException


@dataclass(frozen=True)
class Card:
    """
    Representa uma carta do jogo Hanabi.
    
    Attributes:
        color: A cor da carta (Color)
        number: O número da carta (1-5)
    """
    color: Color
    number: int
    
    def __post_init__(self):
        """Valida os atributos da carta após inicialização."""
        if not isinstance(self.color, Color):
            raise InvalidCardException("Cor deve ser uma instância de Color")
        if not 1 <= self.number <= 5:
            raise InvalidCardException("Número deve estar entre 1 e 5")
    
    def __str__(self) -> str:
        """Retorna representação em string da carta."""
        return f"{self.color.value} {self.number}"
    
    def __repr__(self) -> str:
        """Retorna representação detalhada da carta."""
        return f"Card(color={self.color.name}, number={self.number})"
    
    def matches_hint(self, hint_type: HintType, hint_value: Union[Color, int]) -> bool:
        """
        Verifica se a carta corresponde a uma dica dada.
        
        Args:
            hint_type: Tipo da dica (HintType.COLOR ou HintType.NUMBER)
            hint_value: Valor da dica (Color ou int)
            
        Returns:
            True se a carta corresponde à dica, False caso contrário
        """
        if hint_type == HintType.COLOR:
            return self.color == hint_value
        elif hint_type == HintType.NUMBER:
            return self.number == hint_value
        return False
    
    def can_be_played_on(self, pile_top: int) -> bool:
        """
        Verifica se esta carta pode ser jogada em uma pilha.
        
        Args:
            pile_top: Número da carta no topo da pilha (0 se vazia)
            
        Returns:
            True se a carta pode ser jogada, False caso contrário
        """
        return self.number == pile_top + 1
    
    def to_dict(self) -> dict:
        """
        Converte a carta para dicionário para serialização.
        
        Returns:
            Dicionário com os dados da carta
        """
        return {
            "color": self.color.name,
            "number": self.number
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Card':
        """
        Cria uma carta a partir de um dicionário.
        
        Args:
            data: Dicionário com color e number
            
        Returns:
            Nova instância de Card
        """
        color = Color[data["color"]]
        return cls(color=color, number=data["number"])
