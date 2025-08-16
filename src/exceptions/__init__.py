"""
Exceções customizadas para o jogo Hanabi.

Este módulo define todas as exceções específicas do domínio do jogo Hanabi,
permitindo um tratamento de erros mais granular e específico.
"""

from typing import Optional


class HanabiException(Exception):
    """Exceção base para erros específicos do jogo Hanabi."""
    
    def __init__(self, message: str, error_code: Optional[str] = None):
        """
        Inicializa a exceção base.
        
        Args:
            message: Mensagem de erro
            error_code: Código de erro opcional para categorização
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code


class InvalidActionException(HanabiException):
    """Exceção lançada quando uma ação inválida é tentada."""
    
    def __init__(self, message: str, action_type: Optional[str] = None):
        """
        Inicializa exceção de ação inválida.
        
        Args:
            message: Mensagem de erro
            action_type: Tipo da ação que falhou
        """
        super().__init__(message, "INVALID_ACTION")
        self.action_type = action_type


class GameOverException(HanabiException):
    """Exceção lançada quando o jogo termina."""
    
    def __init__(self, message: str, reason: Optional[str] = None):
        """
        Inicializa exceção de fim de jogo.
        
        Args:
            message: Mensagem de erro
            reason: Razão do fim do jogo (vitória, derrota, etc.)
        """
        super().__init__(message, "GAME_OVER")
        self.reason = reason


class InvalidGameStateException(HanabiException):
    """Exceção lançada quando o estado do jogo é inválido."""
    
    def __init__(self, message: str, state_issue: Optional[str] = None):
        """
        Inicializa exceção de estado inválido.
        
        Args:
            message: Mensagem de erro
            state_issue: Descrição específica do problema de estado
        """
        super().__init__(message, "INVALID_STATE")
        self.state_issue = state_issue


class PlayerNotFoundException(HanabiException):
    """Exceção lançada quando um jogador não é encontrado."""
    
    def __init__(self, player_id: int):
        """
        Inicializa exceção de jogador não encontrado.
        
        Args:
            player_id: ID do jogador não encontrado
        """
        message = f"Jogador com ID {player_id} não encontrado"
        super().__init__(message, "PLAYER_NOT_FOUND")
        self.player_id = player_id


class InvalidCardException(HanabiException):
    """Exceção lançada quando uma carta é inválida."""
    
    def __init__(self, message: str, card_info: Optional[str] = None):
        """
        Inicializa exceção de carta inválida.
        
        Args:
            message: Mensagem de erro
            card_info: Informações sobre a carta inválida
        """
        super().__init__(message, "INVALID_CARD")
        self.card_info = card_info


class InsufficientResourcesException(HanabiException):
    """Exceção lançada quando não há recursos suficientes (fichas, cartas, etc.)."""
    
    def __init__(self, resource_type: str, required: int, available: int):
        """
        Inicializa exceção de recursos insuficientes.
        
        Args:
            resource_type: Tipo do recurso (fichas de dica, erro, etc.)
            required: Quantidade necessária
            available: Quantidade disponível
        """
        message = f"Recursos insuficientes: {resource_type}. Necessário: {required}, Disponível: {available}"
        super().__init__(message, "INSUFFICIENT_RESOURCES")
        self.resource_type = resource_type
        self.required = required
        self.available = available
