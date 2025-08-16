"""
Ambiente Hanabi para Aprendizagem por Reforço.

Este módulo implementa um ambiente compatível com OpenAI Gym para treinar
agentes de IA no jogo Hanabi usando aprendizagem por reforço.
"""

import numpy as np
import gym
from gym import spaces
import sys
import os

# Adiciona src ao path para importar o motor do jogo
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from src import (
    create_game, GameEngine, Color, HintType,
    GiveHintAction, PlayCardAction, DiscardCardAction,
    InvalidActionException, GameOverException
)
from typing import Dict, List, Tuple, Optional, Any


class HanabiEnvironment(gym.Env):
    """
    Ambiente Hanabi compatível com OpenAI Gym.
    
    Este ambiente permite treinar agentes de IA usando bibliotecas
    de aprendizagem por reforço padrão.
    """
    
    def __init__(self, num_players: int = 2, max_steps: int = 200):
        """
        Inicializa o ambiente Hanabi.
        
        Args:
            num_players: Número de jogadores IA (2-5)
            max_steps: Máximo de passos por episódio
        """
        super().__init__()
        
        self.num_players = num_players
        self.max_steps = max_steps
        self.current_step = 0
        
        # Inicializa o jogo
        self.game: Optional[GameEngine] = None
        self.current_player_perspective = 0
        
        # Define espaços de observação e ação
        self._setup_spaces()
        
        # Métricas do episódio
        self.episode_reward = 0
        self.episode_score = 0
    
    def _setup_spaces(self):
        """Define os espaços de observação e ação."""
        # Espaço de ação: jogar carta (5) + descartar carta (5) + dar dicas
        # Dicas: 5 cores * (num_players-1) + 5 números * (num_players-1)
        num_hint_actions = 10 * (self.num_players - 1)  # 10 tipos de dica por jogador alvo
        self.action_space = spaces.Discrete(10 + num_hint_actions)
        
        # Espaço de observação: representação vetorial do estado do jogo
        # Calculamos o tamanho baseado na representação de estado
        obs_size = self._calculate_observation_size()
        self.observation_space = spaces.Box(
            low=0, high=1, shape=(obs_size,), dtype=np.float32
        )
    
    def _calculate_observation_size(self) -> int:
        """Calcula o tamanho da observação."""
        # Cartas visíveis de outros jogadores: (num_players-1) * hand_size * (5 cores + 5 números)
        hand_size = 5 if self.num_players <= 3 else 4
        visible_cards = (self.num_players - 1) * hand_size * 10
        
        # Estado das pilhas de fogo: 5 cores * 6 níveis possíveis (0-5)
        firework_state = 5 * 6
        
        # Fichas: 9 níveis de dica + 4 níveis de erro
        tokens = 9 + 4
        
        # Informações do próprio jogador: tamanho da mão + histórico de dicas (simplificado)
        own_info = hand_size + 20  # 20 slots para histórico de dicas
        
        # Informações gerais: turno, jogador atual, cartas no baralho
        general_info = 10
        
        return visible_cards + firework_state + tokens + own_info + general_info
    
    def reset(self) -> np.ndarray:
        """
        Reinicia o ambiente para um novo episódio.
        
        Returns:
            Observação inicial do ambiente
        """
        # Cria novo jogo
        player_names = [f"AI_Agent_{i}" for i in range(self.num_players)]
        self.game = create_game(self.num_players, player_names)
        
        # Reinicia métricas
        self.current_step = 0
        self.current_player_perspective = 0
        self.episode_reward = 0
        self.episode_score = 0
        
        return self._get_observation()
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, Dict]:
        """
        Executa uma ação no ambiente.
        
        Args:
            action: Ação a ser executada
            
        Returns:
            Tupla (observação, recompensa, done, info)
        """
        if self.game is None:
            raise RuntimeError("Environment not initialized. Call reset() first.")
        
        # Converte ação numérica para ação do jogo
        game_action = self._action_to_game_action(action)
        
        # Executa ação e calcula recompensa
        reward = 0
        done = False
        info = {}
        
        try:
            if game_action and game_action.is_valid(self.game):
                result = self.game.execute_action(game_action)
                reward = self._calculate_reward(result)
                info.update(result)
            else:
                # Ação inválida recebe penalidade
                reward = -2
                info['invalid_action'] = True
        
        except GameOverException as e:
            done = True
            info['game_over_reason'] = str(e)
            # Recompensa baseada na pontuação final
            final_score = self.game.game_state.score
            reward += final_score * 2  # Bonus por pontuação
            if final_score == 25:  # Vitória perfeita
                reward += 100
        
        except Exception as e:
            # Erro inesperado
            reward = -5
            info['error'] = str(e)
        
        # Verifica condições de parada
        if self.game.game_state.is_game_over:
            done = True
            self.episode_score = self.game.game_state.score
        
        self.current_step += 1
        if self.current_step >= self.max_steps:
            done = True
            info['max_steps_reached'] = True
        
        # Atualiza perspectiva do jogador para próxima observação
        if not done:
            self.current_player_perspective = self.game.game_state.current_player
        
        self.episode_reward += reward
        
        observation = self._get_observation()
        
        return observation, reward, done, info
    
    def _action_to_game_action(self, action: int):
        """
        Converte ação numérica para ação do jogo.
        
        Args:
            action: Número da ação (0 a action_space.n-1)
            
        Returns:
            Instância de ação do jogo ou None se inválida
        """
        current_player = self.game.game_state.current_player
        
        try:
            # Ações 0-4: Jogar cartas nas posições 0-4
            if 0 <= action <= 4:
                return PlayCardAction(current_player, action)
            
            # Ações 5-9: Descartar cartas nas posições 0-4
            elif 5 <= action <= 9:
                card_position = action - 5
                return DiscardCardAction(current_player, card_position)
            
            # Ações 10+: Dar dicas
            else:
                hint_action_index = action - 10
                return self._decode_hint_action(hint_action_index, current_player)
        
        except Exception:
            return None
    
    def _decode_hint_action(self, hint_index: int, current_player: int):
        """
        Decodifica ação de dica a partir do índice.
        
        Args:
            hint_index: Índice da ação de dica
            current_player: Jogador atual
            
        Returns:
            GiveHintAction ou None se inválida
        """
        num_targets = self.num_players - 1
        
        # Determina jogador alvo
        target_index = hint_index // 10
        if target_index >= num_targets:
            return None
        
        # Mapeia para ID real do jogador (pula o jogador atual)
        target_players = [i for i in range(self.num_players) if i != current_player]
        target_player = target_players[target_index]
        
        # Determina tipo de dica
        hint_type_index = hint_index % 10
        
        if hint_type_index < 5:
            # Dica de cor
            colors = list(Color)
            if hint_type_index < len(colors):
                return GiveHintAction(
                    current_player, target_player,
                    HintType.COLOR, colors[hint_type_index]
                )
        else:
            # Dica de número
            number = hint_type_index - 4  # números 1-5
            if 1 <= number <= 5:
                return GiveHintAction(
                    current_player, target_player,
                    HintType.NUMBER, number
                )
        
        return None
    
    def _get_observation(self) -> np.ndarray:
        """
        Gera observação do estado atual do jogo.
        
        Returns:
            Array numpy com representação do estado
        """
        if self.game is None:
            return np.zeros(self.observation_space.shape[0], dtype=np.float32)
        
        # Obtém estado visível para o jogador da perspectiva atual
        state = self.game.get_visible_game_state(self.current_player_perspective)
        
        # Constrói vetor de observação
        observation = []
        
        # 1. Cartas visíveis de outros jogadores
        hand_size = 5 if self.num_players <= 3 else 4
        for player_id in range(self.num_players):
            if player_id != self.current_player_perspective:
                if player_id in state['other_players_hands']:
                    hand = state['other_players_hands'][player_id]
                    for i in range(hand_size):
                        if i < len(hand):
                            card = hand[i]
                            # One-hot para cor (5 dimensões)
                            color_vector = [0] * 5
                            color_vector[list(Color).index(Color[card['color']])] = 1
                            observation.extend(color_vector)
                            
                            # One-hot para número (5 dimensões)
                            number_vector = [0] * 5
                            number_vector[card['number'] - 1] = 1
                            observation.extend(number_vector)
                        else:
                            # Slot vazio
                            observation.extend([0] * 10)
                else:
                    # Jogador sem cartas visíveis
                    observation.extend([0] * (hand_size * 10))
        
        # 2. Estado das pilhas de fogo
        for color in Color:
            color_name = color.name
            level = state['firework_piles'].get(color_name, 0)
            # One-hot para nível (0-5)
            level_vector = [0] * 6
            level_vector[level] = 1
            observation.extend(level_vector)
        
        # 3. Fichas
        # Fichas de dica (0-8)
        hint_tokens = state['hint_tokens']
        hint_vector = [0] * 9
        if hint_tokens < 9:
            hint_vector[hint_tokens] = 1
        observation.extend(hint_vector)
        
        # Fichas de erro (0-3)
        error_tokens = state['error_tokens']
        error_vector = [0] * 4
        if error_tokens < 4:
            error_vector[error_tokens] = 1
        observation.extend(error_vector)
        
        # 4. Informações do próprio jogador
        # Tamanho da mão
        own_hand_size = state['own_hand_size']
        hand_size_vector = [0] * hand_size
        if own_hand_size <= hand_size:
            hand_size_vector[own_hand_size - 1] = 1
        observation.extend(hand_size_vector)
        
        # Histórico de dicas (simplificado - últimas 20 dicas)
        hints = state.get('hints_received', [])
        hint_history = [0] * 20
        for i, hint in enumerate(hints[-20:]):
            if i < 20:
                hint_history[i] = 1  # Simplified: just mark if hint exists
        observation.extend(hint_history)
        
        # 5. Informações gerais
        general = [
            state['is_your_turn'],  # É seu turno
            state['current_player'] / self.num_players,  # Jogador atual normalizado
            state['deck_size'] / 50,  # Tamanho do baralho normalizado
            state['score'] / 25,  # Pontuação normalizada
            state['turn_number'] / 100,  # Turno normalizado
            1 if state['is_game_over'] else 0,  # Jogo terminou
            0, 0, 0, 0  # Padding para informações futuras
        ]
        observation.extend(general)
        
        return np.array(observation, dtype=np.float32)
    
    def _calculate_reward(self, result: Dict) -> float:
        """
        Calcula recompensa baseada no resultado da ação.
        
        Args:
            result: Resultado da execução da ação
            
        Returns:
            Valor da recompensa
        """
        reward = 0
        
        action_type = result.get('action_type', '')
        
        if action_type == 'play_card':
            if result.get('play_successful', False):
                reward += 10  # Recompensa por jogar carta corretamente
                # Bonus se completou uma pilha
                if result.get('firework_level', 0) == 5:
                    reward += 5
            else:
                reward -= 5  # Penalidade por jogar carta incorretamente
        
        elif action_type == 'give_hint':
            # Recompensa por dar dica (assumindo que é útil)
            reward += 1
            # Penalidade se gastou última ficha de dica
            if result.get('hint_tokens_remaining', 0) == 0:
                reward -= 1
        
        elif action_type == 'discard_card':
            # Pequena recompensa por descartar (recupera ficha)
            if result.get('hint_token_gained', False):
                reward += 0.5
        
        # Bonus por progresso na pontuação
        score_progress = result.get('score', 0)
        if score_progress > self.episode_score:
            reward += (score_progress - self.episode_score) * 2
            self.episode_score = score_progress
        
        return reward
    
    def render(self, mode='human'):
        """
        Renderiza o estado atual do ambiente.
        
        Args:
            mode: Modo de renderização
        """
        if self.game is None:
            print("Game not initialized")
            return
        
        state = self.game.get_current_game_state()
        
        print(f"\n=== Hanabi Game State (Step {self.current_step}) ===")
        print(f"Current Player: {state['game_state']['current_player']}")
        print(f"Score: {state['game_state']['score']}/25")
        print(f"Hint Tokens: {state['game_state']['hint_tokens']}")
        print(f"Error Tokens: {state['game_state']['error_tokens']}")
        print(f"Fireworks: {state['game_state']['firework_piles']}")
        print(f"Game Status: {state['game_state']['game_status']}")
        print(f"Episode Reward: {self.episode_reward:.2f}")
    
    def get_action_mask(self) -> np.ndarray:
        """
        Retorna máscara de ações válidas.
        
        Returns:
            Array booleano indicando ações válidas
        """
        if self.game is None or self.game.game_state.is_game_over:
            return np.zeros(self.action_space.n, dtype=bool)
        
        mask = np.zeros(self.action_space.n, dtype=bool)
        
        # Testa cada ação para ver se é válida
        for action in range(self.action_space.n):
            game_action = self._action_to_game_action(action)
            if game_action and game_action.is_valid(self.game):
                mask[action] = True
        
        return mask
