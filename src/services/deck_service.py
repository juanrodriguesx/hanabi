"""
Serviço de baralho para o jogo Hanabi.

Este serviço gerencia a criação, embaralhamento e distribuição de cartas.
"""

import random
from typing import List, Optional
from ..models import Card, Color
from ..exceptions import InvalidGameStateException


class DeckService:
    """
    Serviço responsável pelo gerenciamento do baralho.
    
    Cria o baralho conforme as regras do Hanabi e gerencia
    a distribuição de cartas durante o jogo.
    """
    
    def __init__(self):
        """Inicializa o serviço de baralho."""
        self._cards: List[Card] = []
        self._initialize_deck()
        self.shuffle()
    
    def _initialize_deck(self) -> None:
        """
        Cria todas as 50 cartas do baralho conforme as regras.
        
        Distribuição por cor:
        - 3 cartas "1"
        - 2 cartas "2", "3", "4"
        - 1 carta "5"
        """
        self._cards.clear()
        
        for color in Color:
            # 3 cartas "1" de cada cor
            for _ in range(3):
                self._cards.append(Card(color, 1))
            
            # 2 cartas de cada número 2, 3, 4 de cada cor
            for number in [2, 3, 4]:
                for _ in range(2):
                    self._cards.append(Card(color, number))
            
            # 1 carta "5" de cada cor
            self._cards.append(Card(color, 5))
    
    def shuffle(self) -> None:
        """Embaralha o baralho."""
        random.shuffle(self._cards)
    
    def draw_card(self) -> Optional[Card]:
        """
        Compra uma carta do topo do baralho.
        
        Returns:
            A carta comprada ou None se o baralho estiver vazio
        """
        if self.is_empty():
            return None
        return self._cards.pop()
    
    def draw_multiple_cards(self, count: int) -> List[Card]:
        """
        Compra múltiplas cartas do baralho.
        
        Args:
            count: Número de cartas a serem compradas
            
        Returns:
            Lista das cartas compradas
            
        Raises:
            InvalidGameStateException: Se não há cartas suficientes
        """
        if count > self.cards_remaining():
            raise InvalidGameStateException(
                f"Tentativa de comprar {count} cartas, mas só há {self.cards_remaining()} disponíveis"
            )
        
        cards = []
        for _ in range(count):
            card = self.draw_card()
            if card:
                cards.append(card)
        
        return cards
    
    def peek_top_card(self) -> Optional[Card]:
        """
        Visualiza a carta do topo sem removê-la.
        
        Returns:
            A carta do topo ou None se o baralho estiver vazio
        """
        if self.is_empty():
            return None
        return self._cards[-1]
    
    def is_empty(self) -> bool:
        """Verifica se o baralho está vazio."""
        return len(self._cards) == 0
    
    def cards_remaining(self) -> int:
        """Retorna o número de cartas restantes no baralho."""
        return len(self._cards)
    
    def reset_deck(self) -> None:
        """Reinicia o baralho com todas as cartas e embaralha."""
        self._initialize_deck()
        self.shuffle()
    
    def get_deck_composition(self) -> dict:
        """
        Retorna a composição atual do baralho.
        
        Returns:
            Dicionário com contagem de cartas por cor e número
        """
        composition = {}
        
        for card in self._cards:
            color_key = card.color.name
            if color_key not in composition:
                composition[color_key] = {}
            
            number_key = str(card.number)
            if number_key not in composition[color_key]:
                composition[color_key][number_key] = 0
            
            composition[color_key][number_key] += 1
        
        return composition
    
    def to_dict(self) -> dict:
        """
        Converte o estado do baralho para dicionário.
        
        Returns:
            Dicionário com informações do baralho
        """
        return {
            "cards_remaining": self.cards_remaining(),
            "is_empty": self.is_empty(),
            "composition": self.get_deck_composition()
        }
    
    def __len__(self) -> int:
        """Retorna o número de cartas no baralho."""
        return len(self._cards)
    
    def __str__(self) -> str:
        """Retorna representação em string do baralho."""
        return f"Deck(cards_remaining={self.cards_remaining()})"
