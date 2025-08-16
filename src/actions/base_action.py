"""
Classe base para ações do jogo Hanabi.

Este módulo define a interface comum para todas as ações possíveis no jogo.
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..game_engine import GameEngine


class BaseAction(ABC):
    """
    Classe abstrata base para representar ações no jogo.
    
    Todas as ações concretas devem herdar desta classe e implementar
    os métodos abstratos para validação e execução.
    """
    
    def __init__(self, player_id: int):
        """
        Inicializa a ação base.
        
        Args:
            player_id: ID do jogador que está executando a ação
        """
        self.player_id = player_id
    
    @abstractmethod
    def is_valid(self, game_engine: 'GameEngine') -> bool:
        """
        Verifica se a ação é válida no estado atual do jogo.
        
        Args:
            game_engine: Instância do motor do jogo para verificação
            
        Returns:
            True se a ação é válida, False caso contrário
        """
        pass
    
    @abstractmethod
    def execute(self, game_engine: 'GameEngine') -> dict:
        """
        Executa a ação no contexto do jogo.
        
        Args:
            game_engine: Instância do motor do jogo onde a ação será executada
            
        Returns:
            Dicionário com o resultado da execução
        """
        pass
    
    @abstractmethod
    def get_action_type(self) -> str:
        """
        Retorna o tipo da ação.
        
        Returns:
            String identificando o tipo da ação
        """
        pass
    
    def get_description(self) -> str:
        """
        Retorna uma descrição legível da ação.
        
        Returns:
            Descrição da ação em português
        """
        return f"Ação de {self.get_action_type()} do jogador {self.player_id}"
    
    def to_dict(self) -> dict:
        """
        Converte a ação para dicionário para serialização.
        
        Returns:
            Dicionário com dados da ação
        """
        return {
            "action_type": self.get_action_type(),
            "player_id": self.player_id,
            "description": self.get_description()
        }
    
    def __str__(self) -> str:
        """Retorna representação em string da ação."""
        return self.get_description()
    
    def __repr__(self) -> str:
        """Retorna representação detalhada da ação."""
        return f"{self.__class__.__name__}(player_id={self.player_id})"
