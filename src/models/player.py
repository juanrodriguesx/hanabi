"""
Modelo de jogador para o jogo Hanabi.

Este módulo define a estrutura e comportamento de um jogador.
"""

from typing import List, Optional
from .card import Card
from .hint import Hint
from ..exceptions import InvalidActionException


class Player:
    """
    Representa um jogador no jogo Hanabi.
    
    Cada jogador mantém suas cartas na mão e o histórico de dicas recebidas.
    """
    
    def __init__(self, player_id: int, name: str = "", hand_size: int = 5):
        """
        Inicializa um jogador.
        
        Args:
            player_id: Identificador único do jogador
            name: Nome do jogador (opcional)
            hand_size: Tamanho da mão (padrão 5 para 2-3 jogadores, 4 para 4-5)
        """
        self.player_id = player_id
        self.name = name or f"Jogador {player_id}"
        self._hand: List[Card] = []
        self._hints_received: List[Hint] = []
        self._max_hand_size = hand_size
    
    @property
    def hand(self) -> List[Card]:
        """Retorna uma cópia da mão do jogador."""
        return self._hand.copy()
    
    @property
    def hand_size(self) -> int:
        """Retorna o tamanho atual da mão."""
        return len(self._hand)
    
    @property
    def max_hand_size(self) -> int:
        """Retorna o tamanho máximo da mão."""
        return self._max_hand_size
    
    @property
    def hints_received(self) -> List[Hint]:
        """Retorna uma cópia do histórico de dicas recebidas."""
        return self._hints_received.copy()
    
    def add_card_to_hand(self, card: Card) -> None:
        """
        Adiciona uma carta à mão do jogador.
        
        Args:
            card: A carta a ser adicionada
            
        Raises:
            InvalidActionException: Se a mão já estiver cheia
        """
        if len(self._hand) >= self._max_hand_size:
            raise InvalidActionException(
                "Mão já está cheia", 
                action_type="add_card"
            )
        self._hand.append(card)
    
    def remove_card_from_hand(self, position: int) -> Card:
        """
        Remove uma carta da posição especificada da mão.
        
        Args:
            position: Posição da carta na mão (0-indexed)
            
        Returns:
            A carta removida
            
        Raises:
            InvalidActionException: Se a posição for inválida
        """
        if not 0 <= position < len(self._hand):
            raise InvalidActionException(
                f"Posição da carta inválida: {position}",
                action_type="remove_card"
            )
        return self._hand.pop(position)
    
    def receive_hint(self, hint: Hint) -> None:
        """
        Recebe uma dica e a adiciona ao histórico.
        
        Args:
            hint: A dica recebida
        """
        self._hints_received.append(hint)
    
    def get_card_at_position(self, position: int) -> Card:
        """
        Retorna a carta na posição especificada (para outros jogadores verem).
        
        Args:
            position: Posição da carta na mão
            
        Returns:
            A carta na posição especificada
            
        Raises:
            InvalidActionException: Se a posição for inválida
        """
        if not 0 <= position < len(self._hand):
            raise InvalidActionException(
                f"Posição da carta inválida: {position}",
                action_type="get_card"
            )
        return self._hand[position]
    
    def has_empty_slot(self) -> bool:
        """
        Verifica se o jogador tem espaço para mais cartas.
        
        Returns:
            True se há espaço, False caso contrário
        """
        return len(self._hand) < self._max_hand_size
    
    def get_hints_about_position(self, position: int) -> List[Hint]:
        """
        Retorna todas as dicas sobre uma carta específica.
        
        Args:
            position: Posição da carta na mão
            
        Returns:
            Lista de dicas que afetam a carta nesta posição
        """
        relevant_hints = []
        for hint in self._hints_received:
            if position in hint.affected_positions:
                relevant_hints.append(hint)
        return relevant_hints
    
    def to_dict(self, include_hand: bool = False) -> dict:
        """
        Converte o jogador para dicionário para serialização.
        
        Args:
            include_hand: Se deve incluir as cartas da mão (para outros jogadores)
            
        Returns:
            Dicionário com os dados do jogador
        """
        data = {
            "player_id": self.player_id,
            "name": self.name,
            "hand_size": self.hand_size,
            "max_hand_size": self._max_hand_size,
            "hints_received": [hint.to_dict() for hint in self._hints_received]
        }
        
        if include_hand:
            data["hand"] = [card.to_dict() for card in self._hand]
        
        return data
    
    def __str__(self) -> str:
        """Retorna representação em string do jogador."""
        return f"Player(id={self.player_id}, name='{self.name}', hand_size={self.hand_size})"
    
    def __repr__(self) -> str:
        """Retorna representação detalhada do jogador."""
        return (f"Player(id={self.player_id}, name='{self.name}', "
                f"hand_size={self.hand_size}, hints_received={len(self._hints_received)})")
