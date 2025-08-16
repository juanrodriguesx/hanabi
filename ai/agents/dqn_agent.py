"""
Agente DQN para aprender a jogar Hanabi.

Este módulo implementa um agente Deep Q-Network que aprende a jogar Hanabi
através de aprendizagem por reforço.
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
import random
from collections import deque, namedtuple
from typing import List, Tuple, Optional, Dict
import pickle
import os

# Experiência para replay buffer
Experience = namedtuple('Experience', ['state', 'action', 'reward', 'next_state', 'done'])


class DQNNetwork(nn.Module):
    """
    Rede neural para o agente DQN.
    
    Arquitetura: Fully Connected com camadas ocultas para aproximar Q(s,a).
    """
    
    def __init__(self, input_size: int, output_size: int, hidden_sizes: List[int] = [512, 256, 128]):
        """
        Inicializa a rede neural.
        
        Args:
            input_size: Tamanho da entrada (observação)
            output_size: Tamanho da saída (número de ações)
            hidden_sizes: Lista com tamanhos das camadas ocultas
        """
        super(DQNNetwork, self).__init__()
        
        layers = []
        prev_size = input_size
        
        # Camadas ocultas
        for hidden_size in hidden_sizes:
            layers.extend([
                nn.Linear(prev_size, hidden_size),
                nn.ReLU(),
                nn.Dropout(0.1)
            ])
            prev_size = hidden_size
        
        # Camada de saída
        layers.append(nn.Linear(prev_size, output_size))
        
        self.network = nn.Sequential(*layers)
        
        # Inicialização dos pesos
        self.apply(self._init_weights)
    
    def _init_weights(self, module):
        """Inicializa pesos da rede."""
        if isinstance(module, nn.Linear):
            torch.nn.init.xavier_uniform_(module.weight)
            module.bias.data.fill_(0.01)
    
    def forward(self, x):
        """Forward pass da rede."""
        return self.network(x)


class ReplayBuffer:
    """
    Buffer de experiências para DQN.
    
    Armazena experiências passadas para treinamento em batch,
    quebrando correlações temporais.
    """
    
    def __init__(self, capacity: int):
        """
        Inicializa o buffer.
        
        Args:
            capacity: Capacidade máxima do buffer
        """
        self.buffer = deque(maxlen=capacity)
    
    def push(self, experience: Experience):
        """Adiciona experiência ao buffer."""
        self.buffer.append(experience)
    
    def sample(self, batch_size: int) -> List[Experience]:
        """
        Amostra batch de experiências.
        
        Args:
            batch_size: Tamanho do batch
            
        Returns:
            Lista de experiências amostradas
        """
        return random.sample(self.buffer, batch_size)
    
    def __len__(self):
        """Retorna tamanho atual do buffer."""
        return len(self.buffer)


class DQNAgent:
    """
    Agente DQN para Hanabi.
    
    Implementa Deep Q-Learning com experience replay e target network
    para aprender a jogar Hanabi de forma cooperativa.
    """
    
    def __init__(self, 
                 state_size: int,
                 action_size: int,
                 agent_id: int = 0,
                 learning_rate: float = 0.001,
                 gamma: float = 0.95,
                 epsilon: float = 1.0,
                 epsilon_min: float = 0.01,
                 epsilon_decay: float = 0.995,
                 batch_size: int = 32,
                 memory_size: int = 10000,
                 target_update_frequency: int = 1000,
                 device: Optional[str] = None):
        """
        Inicializa o agente DQN.
        
        Args:
            state_size: Tamanho do estado de entrada
            action_size: Número de ações possíveis
            agent_id: ID único do agente
            learning_rate: Taxa de aprendizagem
            gamma: Fator de desconto
            epsilon: Taxa de exploração inicial
            epsilon_min: Taxa de exploração mínima
            epsilon_decay: Decaimento da taxa de exploração
            batch_size: Tamanho do batch para treinamento
            memory_size: Tamanho do buffer de experiências
            target_update_frequency: Frequência de atualização da target network
            device: Dispositivo de computação (cpu/cuda)
        """
        self.state_size = state_size
        self.action_size = action_size
        self.agent_id = agent_id
        
        # Hiperparâmetros
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.batch_size = batch_size
        self.target_update_frequency = target_update_frequency
        
        # Dispositivo de computação
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Redes neurais
        self.q_network = DQNNetwork(state_size, action_size).to(self.device)
        self.target_network = DQNNetwork(state_size, action_size).to(self.device)
        self.optimizer = optim.Adam(self.q_network.parameters(), lr=learning_rate)
        
        # Inicializa target network com mesmos pesos
        self.update_target_network()
        
        # Replay buffer
        self.memory = ReplayBuffer(memory_size)
        
        # Métricas de treinamento
        self.training_step = 0
        self.episode_count = 0
        self.losses = []
        self.rewards_history = []
        
    def act(self, state: np.ndarray, action_mask: Optional[np.ndarray] = None) -> int:
        """
        Escolhe ação baseada na política ε-greedy.
        
        Args:
            state: Estado atual do ambiente
            action_mask: Máscara de ações válidas (opcional)
            
        Returns:
            Ação escolhida
        """
        # Exploração vs Exploitação
        if random.random() < self.epsilon:
            # Exploração: ação aleatória (respeitando máscara se fornecida)
            if action_mask is not None:
                valid_actions = np.where(action_mask)[0]
                if len(valid_actions) > 0:
                    return random.choice(valid_actions)
            return random.randint(0, self.action_size - 1)
        
        # Exploitação: melhor ação segundo Q-network
        state_tensor = torch.FloatTensor(state).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            q_values = self.q_network(state_tensor)
            
            # Aplica máscara se fornecida
            if action_mask is not None:
                q_values = q_values.cpu().numpy()[0]
                # Mascara ações inválidas com valor muito baixo
                masked_q_values = np.where(action_mask, q_values, -np.inf)
                return np.argmax(masked_q_values)
            else:
                return q_values.argmax().item()
    
    def remember(self, state: np.ndarray, action: int, reward: float, 
                 next_state: np.ndarray, done: bool):
        """
        Armazena experiência no replay buffer.
        
        Args:
            state: Estado atual
            action: Ação executada
            reward: Recompensa recebida
            next_state: Próximo estado
            done: Se o episódio terminou
        """
        experience = Experience(state, action, reward, next_state, done)
        self.memory.push(experience)
    
    def replay(self) -> Optional[float]:
        """
        Treina a rede neural com experiências do buffer.
        
        Returns:
            Loss do treinamento ou None se buffer insuficiente
        """
        if len(self.memory) < self.batch_size:
            return None
        
        # Amostra batch de experiências
        experiences = self.memory.sample(self.batch_size)
        
        # Converte para tensores
        states = torch.FloatTensor([e.state for e in experiences]).to(self.device)
        actions = torch.LongTensor([e.action for e in experiences]).to(self.device)
        rewards = torch.FloatTensor([e.reward for e in experiences]).to(self.device)
        next_states = torch.FloatTensor([e.next_state for e in experiences]).to(self.device)
        dones = torch.BoolTensor([e.done for e in experiences]).to(self.device)
        
        # Q-values atuais
        current_q_values = self.q_network(states).gather(1, actions.unsqueeze(1))
        
        # Q-values do próximo estado (usando target network)
        with torch.no_grad():
            next_q_values = self.target_network(next_states).max(1)[0]
            target_q_values = rewards + (self.gamma * next_q_values * ~dones)
        
        # Calcula loss
        loss = F.mse_loss(current_q_values.squeeze(), target_q_values)
        
        # Backpropagation
        self.optimizer.zero_grad()
        loss.backward()
        
        # Gradient clipping para estabilidade
        torch.nn.utils.clip_grad_norm_(self.q_network.parameters(), 1.0)
        
        self.optimizer.step()
        
        # Decai epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
        
        # Atualiza target network periodicamente
        self.training_step += 1
        if self.training_step % self.target_update_frequency == 0:
            self.update_target_network()
        
        loss_value = loss.item()
        self.losses.append(loss_value)
        
        return loss_value
    
    def update_target_network(self):
        """Atualiza target network com pesos da main network."""
        self.target_network.load_state_dict(self.q_network.state_dict())
    
    def end_episode(self, episode_reward: float):
        """
        Finaliza episódio e atualiza métricas.
        
        Args:
            episode_reward: Recompensa total do episódio
        """
        self.episode_count += 1
        self.rewards_history.append(episode_reward)
    
    def save_model(self, filepath: str):
        """
        Salva modelo treinado.
        
        Args:
            filepath: Caminho para salvar o modelo
        """
        checkpoint = {
            'q_network_state_dict': self.q_network.state_dict(),
            'target_network_state_dict': self.target_network.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'hyperparameters': {
                'state_size': self.state_size,
                'action_size': self.action_size,
                'learning_rate': self.learning_rate,
                'gamma': self.gamma,
                'epsilon': self.epsilon,
                'epsilon_min': self.epsilon_min,
                'epsilon_decay': self.epsilon_decay,
                'batch_size': self.batch_size,
                'target_update_frequency': self.target_update_frequency
            },
            'training_metrics': {
                'training_step': self.training_step,
                'episode_count': self.episode_count,
                'losses': self.losses,
                'rewards_history': self.rewards_history
            },
            'agent_id': self.agent_id
        }
        
        torch.save(checkpoint, filepath)
        print(f"Agent {self.agent_id} model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Carrega modelo salvo.
        
        Args:
            filepath: Caminho do modelo salvo
        """
        if not os.path.exists(filepath):
            print(f"Model file {filepath} not found")
            return
        
        checkpoint = torch.load(filepath, map_location=self.device)
        
        # Carrega pesos das redes
        self.q_network.load_state_dict(checkpoint['q_network_state_dict'])
        self.target_network.load_state_dict(checkpoint['target_network_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        
        # Carrega hiperparâmetros
        hyperparams = checkpoint['hyperparameters']
        self.epsilon = hyperparams['epsilon']
        
        # Carrega métricas de treinamento
        metrics = checkpoint['training_metrics']
        self.training_step = metrics['training_step']
        self.episode_count = metrics['episode_count']
        self.losses = metrics['losses']
        self.rewards_history = metrics['rewards_history']
        
        print(f"Agent {self.agent_id} model loaded from {filepath}")
    
    def set_eval_mode(self):
        """Define modo de avaliação (sem exploração)."""
        self.epsilon = 0.0
        self.q_network.eval()
    
    def set_train_mode(self):
        """Define modo de treinamento."""
        self.q_network.train()
    
    def get_stats(self) -> Dict:
        """
        Retorna estatísticas do agente.
        
        Returns:
            Dicionário com métricas do agente
        """
        recent_rewards = self.rewards_history[-100:] if self.rewards_history else [0]
        
        return {
            'agent_id': self.agent_id,
            'episode_count': self.episode_count,
            'training_step': self.training_step,
            'epsilon': self.epsilon,
            'average_reward_recent': np.mean(recent_rewards),
            'average_reward_all': np.mean(self.rewards_history) if self.rewards_history else 0,
            'total_episodes': len(self.rewards_history),
            'recent_loss': np.mean(self.losses[-100:]) if self.losses else 0
        }
