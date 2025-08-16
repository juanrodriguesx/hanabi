"""
Serviço de estado do jogo Hanabi.

Este serviço gerencia o estado geral do jogo, incluindo pilhas de fogo,
fichas, pontuação e condições de vitória/derrota.
"""

from typing import Dict, List, Optional, Tuple
from ..models import Card, Color, GameStatus
from ..exceptions import InvalidGameStateException, GameOverException


class GameStateService:
    """
    Serviço responsável pelo gerenciamento do estado do jogo.
    
    Controla pilhas de fogo, fichas, pontuação, turnos e
    condições de fim de jogo.
    """
    
    def __init__(self, num_players: int):
        """
        Inicializa o serviço de estado do jogo.
        
        Args:
            num_players: Número de jogadores no jogo
        """
        self.num_players = num_players
        self.current_player = 0
        self.turn_number = 0
        
        # Estado das pilhas de fogo (uma por cor)
        self.firework_piles: Dict[Color, int] = {color: 0 for color in Color}
        
        # Pilha de descarte
        self.discard_pile: List[Card] = []
        
        # Fichas do jogo
        self.max_hint_tokens = 8
        self._hint_tokens = self.max_hint_tokens
        self.max_error_tokens = 3
        self._error_tokens = self.max_error_tokens
        
        # Estado do jogo
        self._game_status = GameStatus.NOT_STARTED
        self._final_turns_remaining: Optional[int] = None
        self._winner_reason: Optional[str] = None
    
    @property
    def hint_tokens(self) -> int:
        """Retorna o número atual de fichas de dica."""
        return self._hint_tokens
    
    @property
    def error_tokens(self) -> int:
        """Retorna o número atual de fichas de erro."""
        return self._error_tokens
    
    @property
    def game_status(self) -> GameStatus:
        """Retorna o status atual do jogo."""
        return self._game_status
    
    @property
    def is_game_over(self) -> bool:
        """Verifica se o jogo terminou."""
        return self._game_status in [
            GameStatus.COMPLETED_SUCCESS,
            GameStatus.COMPLETED_FAILURE,
            GameStatus.ABORTED
        ]
    
    @property
    def score(self) -> int:
        """Calcula e retorna a pontuação atual do jogo."""
        return sum(self.firework_piles.values())
    
    @property
    def max_possible_score(self) -> int:
        """Retorna a pontuação máxima possível (25)."""
        return len(Color) * 5  # 5 cores × 5 pontos cada
    
    def start_game(self) -> None:
        """Inicia o jogo."""
        if self._game_status != GameStatus.NOT_STARTED:
            raise InvalidGameStateException("Jogo já foi iniciado")
        
        self._game_status = GameStatus.IN_PROGRESS
    
    def use_hint_token(self) -> None:
        """
        Usa uma ficha de dica.
        
        Raises:
            InvalidGameStateException: Se não há fichas de dica disponíveis
        """
        if self._hint_tokens <= 0:
            raise InvalidGameStateException("Não há fichas de dica disponíveis")
        
        self._hint_tokens -= 1
    
    def gain_hint_token(self) -> None:
        """Ganha uma ficha de dica (limitado ao máximo)."""
        if self._hint_tokens < self.max_hint_tokens:
            self._hint_tokens += 1
    
    def use_error_token(self) -> None:
        """
        Usa uma ficha de erro.
        
        Raises:
            GameOverException: Se não há mais fichas de erro
        """
        if self._error_tokens <= 0:
            raise GameOverException("Fichas de erro esgotadas", reason="no_error_tokens")
        
        self._error_tokens -= 1
        
        if self._error_tokens <= 0:
            self._game_status = GameStatus.COMPLETED_FAILURE
            self._winner_reason = "Fichas de erro esgotadas"
            raise GameOverException("Game Over - Fichas de erro esgotadas!", reason="no_error_tokens")
    
    def can_play_card(self, card: Card) -> bool:
        """
        Verifica se uma carta pode ser jogada na pilha correspondente.
        
        Args:
            card: Carta a ser verificada
            
        Returns:
            True se a carta pode ser jogada, False caso contrário
        """
        current_top = self.firework_piles[card.color]
        return card.number == current_top + 1
    
    def play_card(self, card: Card) -> bool:
        """
        Tenta jogar uma carta na pilha correspondente.
        
        Args:
            card: Carta a ser jogada
            
        Returns:
            True se a carta foi jogada com sucesso, False se foi inválida
        """
        if self.can_play_card(card):
            # Jogada válida
            self.firework_piles[card.color] = card.number
            
            # Se completou uma pilha (número 5), ganha uma ficha de dica
            if card.number == 5:
                self.gain_hint_token()
            
            # Verifica vitória completa
            self._check_perfect_score()
            
            return True
        else:
            # Jogada inválida - carta vai para descarte e perde ficha de erro
            self.discard_pile.append(card)
            self.use_error_token()
            return False
    
    def discard_card(self, card: Card) -> None:
        """
        Descarta uma carta e ganha uma ficha de dica.
        
        Args:
            card: Carta a ser descartada
        """
        self.discard_pile.append(card)
        self.gain_hint_token()
    
    def advance_turn(self) -> None:
        """Avança para o próximo jogador."""
        if self.is_game_over:
            raise InvalidGameStateException("Não é possível avançar turno - jogo terminou")
        
        self.current_player = (self.current_player + 1) % self.num_players
        self.turn_number += 1
        
        # Se estamos nas rodadas finais, decrementa contador
        if self._final_turns_remaining is not None:
            self._final_turns_remaining -= 1
            if self._final_turns_remaining <= 0:
                self._end_game_deck_empty()
    
    def trigger_final_turns(self) -> None:
        """Inicia as rodadas finais quando o baralho acaba."""
        if self._final_turns_remaining is None:
            self._final_turns_remaining = self.num_players
    
    def _check_perfect_score(self) -> None:
        """Verifica se todas as pilhas foram completadas (vitória perfeita)."""
        if all(pile == 5 for pile in self.firework_piles.values()):
            self._game_status = GameStatus.COMPLETED_SUCCESS
            self._winner_reason = "Todas as pilhas de fogo foram completadas!"
    
    def _end_game_deck_empty(self) -> None:
        """Termina o jogo quando o baralho acaba e todos jogaram uma vez."""
        self._game_status = GameStatus.COMPLETED_SUCCESS
        self._winner_reason = f"Baralho esgotado - Pontuação final: {self.score}"
    
    def abort_game(self, reason: str = "Jogo abortado") -> None:
        """
        Aborta o jogo prematuramente.
        
        Args:
            reason: Razão do abort
        """
        self._game_status = GameStatus.ABORTED
        self._winner_reason = reason
    
    def get_firework_status(self) -> Dict[str, int]:
        """
        Retorna o status das pilhas de fogo.
        
        Returns:
            Dicionário com status de cada cor
        """
        return {color.name: level for color, level in self.firework_piles.items()}
    
    def get_remaining_cards_in_color(self, color: Color) -> List[int]:
        """
        Retorna os números das cartas que ainda podem ser jogadas em uma cor.
        
        Args:
            color: Cor a ser verificada
            
        Returns:
            Lista com números das cartas restantes para esta cor
        """
        current_level = self.firework_piles[color]
        return list(range(current_level + 1, 6))
    
    def get_game_progress(self) -> Dict[str, float]:
        """
        Retorna o progresso do jogo em percentuais.
        
        Returns:
            Dicionário com diferentes métricas de progresso
        """
        total_progress = self.score / self.max_possible_score
        
        color_progress = {}
        for color in Color:
            color_progress[color.name] = self.firework_piles[color] / 5
        
        return {
            "total": total_progress,
            "colors": color_progress,
            "turns_elapsed": self.turn_number,
            "hint_tokens_used": self.max_hint_tokens - self._hint_tokens,
            "error_tokens_used": self.max_error_tokens - self._error_tokens
        }
    
    def to_dict(self) -> Dict:
        """
        Converte o estado do jogo para dicionário.
        
        Returns:
            Dicionário com o estado completo do jogo
        """
        return {
            "num_players": self.num_players,
            "current_player": self.current_player,
            "turn_number": self.turn_number,
            "game_status": self._game_status.value,
            "firework_piles": self.get_firework_status(),
            "discard_pile_size": len(self.discard_pile),
            "hint_tokens": self._hint_tokens,
            "error_tokens": self._error_tokens,
            "score": self.score,
            "max_possible_score": self.max_possible_score,
            "is_game_over": self.is_game_over,
            "final_turns_remaining": self._final_turns_remaining,
            "winner_reason": self._winner_reason,
            "progress": self.get_game_progress()
        }
    
    def __str__(self) -> str:
        """Retorna representação em string do estado do jogo."""
        return (f"GameState(player={self.current_player}, turn={self.turn_number}, "
                f"score={self.score}, status={self._game_status.value})")
