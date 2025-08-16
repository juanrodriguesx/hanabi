"""
Serviço de gerenciamento de jogadores para o jogo Hanabi.

Este serviço gerencia a criação, validação e operações relacionadas aos jogadores.
"""

from typing import List, Dict, Optional
from ..models import Player, Card, Hint
from ..exceptions import PlayerNotFoundException, InvalidActionException


class PlayerService:
    """
    Serviço responsável pelo gerenciamento de jogadores.
    
    Coordena operações relacionadas aos jogadores como distribuição
    de cartas, dicas e validações.
    """
    
    def __init__(self):
        """Inicializa o serviço de jogadores."""
        self._players: List[Player] = []
    
    def create_players(self, num_players: int, player_names: Optional[List[str]] = None) -> List[Player]:
        """
        Cria jogadores para o jogo.
        
        Args:
            num_players: Número de jogadores (2-5)
            player_names: Nomes dos jogadores (opcional)
            
        Returns:
            Lista de jogadores criados
            
        Raises:
            InvalidActionException: Se número de jogadores for inválido
        """
        if not 2 <= num_players <= 5:
            raise InvalidActionException("Número de jogadores deve estar entre 2 e 5")
        
        # Determina tamanho da mão baseado no número de jogadores
        hand_size = 5 if num_players <= 3 else 4
        
        self._players.clear()
        
        for i in range(num_players):
            name = ""
            if player_names and i < len(player_names):
                name = player_names[i]
            
            player = Player(player_id=i, name=name, hand_size=hand_size)
            self._players.append(player)
        
        return self._players.copy()
    
    def get_player(self, player_id: int) -> Player:
        """
        Recupera um jogador pelo ID.
        
        Args:
            player_id: ID do jogador
            
        Returns:
            Instância do jogador
            
        Raises:
            PlayerNotFoundException: Se jogador não existir
        """
        if not 0 <= player_id < len(self._players):
            raise PlayerNotFoundException(player_id)
        
        return self._players[player_id]
    
    def get_all_players(self) -> List[Player]:
        """
        Retorna todos os jogadores.
        
        Returns:
            Lista com todos os jogadores
        """
        return self._players.copy()
    
    def get_players_count(self) -> int:
        """
        Retorna o número total de jogadores.
        
        Returns:
            Número de jogadores
        """
        return len(self._players)
    
    def distribute_cards(self, cards_per_player: List[List[Card]]) -> None:
        """
        Distribui cartas para os jogadores.
        
        Args:
            cards_per_player: Lista de listas de cartas, uma para cada jogador
            
        Raises:
            InvalidActionException: Se número de listas não corresponder ao número de jogadores
        """
        if len(cards_per_player) != len(self._players):
            raise InvalidActionException(
                f"Número de listas de cartas ({len(cards_per_player)}) deve corresponder ao número de jogadores ({len(self._players)})"
            )
        
        for i, cards in enumerate(cards_per_player):
            player = self._players[i]
            for card in cards:
                player.add_card_to_hand(card)
    
    def give_hint(self, hint: Hint) -> None:
        """
        Entrega uma dica a um jogador.
        
        Args:
            hint: A dica a ser entregue
            
        Raises:
            PlayerNotFoundException: Se jogador alvo não existir
        """
        target_player = self.get_player(hint.target_player)
        target_player.receive_hint(hint)
    
    def get_player_visible_hands(self, requesting_player_id: int) -> Dict[int, List[Card]]:
        """
        Retorna as mãos visíveis para um jogador específico.
        
        Args:
            requesting_player_id: ID do jogador que está solicitando
            
        Returns:
            Dicionário com as mãos dos outros jogadores
        """
        visible_hands = {}
        
        for player in self._players:
            if player.player_id != requesting_player_id:
                visible_hands[player.player_id] = player.hand
        
        return visible_hands
    
    def get_player_hand_size(self, player_id: int) -> int:
        """
        Retorna o tamanho da mão de um jogador.
        
        Args:
            player_id: ID do jogador
            
        Returns:
            Tamanho da mão do jogador
        """
        player = self.get_player(player_id)
        return player.hand_size
    
    def can_player_receive_card(self, player_id: int) -> bool:
        """
        Verifica se um jogador pode receber uma nova carta.
        
        Args:
            player_id: ID do jogador
            
        Returns:
            True se o jogador pode receber carta, False caso contrário
        """
        player = self.get_player(player_id)
        return player.has_empty_slot()
    
    def play_card_from_hand(self, player_id: int, card_position: int) -> Card:
        """
        Remove uma carta da mão de um jogador (para jogar).
        
        Args:
            player_id: ID do jogador
            card_position: Posição da carta na mão
            
        Returns:
            A carta removida
        """
        player = self.get_player(player_id)
        return player.remove_card_from_hand(card_position)
    
    def discard_card_from_hand(self, player_id: int, card_position: int) -> Card:
        """
        Remove uma carta da mão de um jogador (para descartar).
        
        Args:
            player_id: ID do jogador
            card_position: Posição da carta na mão
            
        Returns:
            A carta removida
        """
        player = self.get_player(player_id)
        return player.remove_card_from_hand(card_position)
    
    def add_card_to_player(self, player_id: int, card: Card) -> None:
        """
        Adiciona uma carta à mão de um jogador.
        
        Args:
            player_id: ID do jogador
            card: Carta a ser adicionada
        """
        player = self.get_player(player_id)
        player.add_card_to_hand(card)
    
    def get_players_summary(self) -> List[Dict]:
        """
        Retorna resumo de todos os jogadores.
        
        Returns:
            Lista com resumos dos jogadores
        """
        return [
            {
                "player_id": player.player_id,
                "name": player.name,
                "hand_size": player.hand_size,
                "hints_received_count": len(player.hints_received)
            }
            for player in self._players
        ]
    
    def reset(self) -> None:
        """Reinicia o serviço, removendo todos os jogadores."""
        self._players.clear()
    
    def __len__(self) -> int:
        """Retorna o número de jogadores."""
        return len(self._players)
