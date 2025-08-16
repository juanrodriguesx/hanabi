"""
Sistema de treinamento para agentes DQN no Hanabi.

Este módulo coordena o treinamento de múltiplos agentes DQN para aprender
a jogar Hanabi de forma cooperativa.
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import time
import os
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import sys

# Adiciona o diretório ai ao path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from environment.hanabi_env import HanabiEnvironment
from agents.dqn_agent import DQNAgent


class HanabiTrainer:
    """
    Sistema de treinamento para agentes Hanabi.
    
    Coordena o treinamento de múltiplos agentes DQN para aprender
    a jogar Hanabi cooperativamente.
    """
    
    def __init__(self,
                 num_players: int = 2,
                 num_episodes: int = 50000,
                 eval_frequency: int = 1000,
                 save_frequency: int = 5000,
                 log_frequency: int = 100,
                 max_steps_per_episode: int = 200):
        """
        Inicializa o sistema de treinamento.
        
        Args:
            num_players: Número de agentes/jogadores
            num_episodes: Número total de episódios de treinamento
            eval_frequency: Frequência de avaliação
            save_frequency: Frequência de salvamento de modelos
            log_frequency: Frequência de logging
            max_steps_per_episode: Máximo de passos por episódio
        """
        self.num_players = num_players
        self.num_episodes = num_episodes
        self.eval_frequency = eval_frequency
        self.save_frequency = save_frequency
        self.log_frequency = log_frequency
        
        # Inicializa ambiente
        self.env = HanabiEnvironment(num_players, max_steps_per_episode)
        
        # Inicializa agentes
        self.agents = self._create_agents()
        
        # Métricas de treinamento
        self.training_scores = []
        self.training_rewards = []
        self.eval_scores = []
        self.eval_rewards = []
        self.training_losses = []
        
        # Setup de logging
        self.setup_logging()
    
    def _create_agents(self) -> List[DQNAgent]:
        """
        Cria agentes DQN para treinamento.
        
        Returns:
            Lista de agentes DQN
        """
        agents = []
        state_size = self.env.observation_space.shape[0]
        action_size = self.env.action_space.n
        
        for i in range(self.num_players):
            agent = DQNAgent(
                state_size=state_size,
                action_size=action_size,
                agent_id=i,
                learning_rate=0.001,
                gamma=0.95,
                epsilon=1.0,
                epsilon_min=0.01,
                epsilon_decay=0.995,
                batch_size=32,
                memory_size=10000,
                target_update_frequency=1000
            )
            agents.append(agent)
        
        return agents
    
    def setup_logging(self):
        """Configura sistema de logging e diretórios."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_name = f"hanabi_{self.num_players}p_{timestamp}"
        
        # Cria diretórios
        self.log_dir = f"logs/{self.run_name}"
        self.model_dir = f"models/{self.run_name}"
        self.plot_dir = f"plots/{self.run_name}"
        
        for directory in [self.log_dir, self.model_dir, self.plot_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Salva configuração
        config = {
            'num_players': self.num_players,
            'num_episodes': self.num_episodes,
            'eval_frequency': self.eval_frequency,
            'save_frequency': self.save_frequency,
            'log_frequency': self.log_frequency,
            'timestamp': timestamp
        }
        
        with open(f"{self.log_dir}/config.json", 'w') as f:
            json.dump(config, f, indent=2)
    
    def train(self):
        """Executa o treinamento completo."""
        print(f"🚀 Iniciando treinamento: {self.run_name}")
        print(f"📊 Parâmetros: {self.num_players} jogadores, {self.num_episodes} episódios")
        print(f"💾 Logs: {self.log_dir}")
        
        start_time = time.time()
        
        for episode in range(self.num_episodes):
            # Treina um episódio
            episode_score, episode_reward, episode_steps = self._train_episode()
            
            # Registra métricas
            self.training_scores.append(episode_score)
            self.training_rewards.append(episode_reward)
            
            # Treina agentes
            self._train_agents()
            
            # Logging periódico
            if episode % self.log_frequency == 0:
                self._log_progress(episode, episode_score, episode_reward, episode_steps)
            
            # Avaliação periódica
            if episode % self.eval_frequency == 0 and episode > 0:
                self._evaluate(episode)
            
            # Salvamento periódico
            if episode % self.save_frequency == 0 and episode > 0:
                self._save_models(episode)
        
        # Finaliza treinamento
        total_time = time.time() - start_time
        self._finalize_training(total_time)
        
        # Retorna histórico de treinamento
        return {
            'scores': self.training_scores,
            'rewards': self.training_rewards,
            'losses': self.training_losses,
            'eval_scores': self.eval_scores,
            'eval_rewards': self.eval_rewards,
            'epsilons': [agent.epsilon for agent in self.agents],
            'episode_lengths': []  # Placeholder para compatibilidade
        }
    
    def _train_episode(self) -> Tuple[int, float, int]:
        """
        Treina um episódio completo.
        
        Returns:
            Tupla (pontuação, recompensa total, número de passos)
        """
        state = self.env.reset()
        total_reward = 0
        steps = 0
        done = False
        
        while not done:
            # Agente atual toma ação
            current_agent = self.agents[self.env.current_player_perspective]
            
            # Obtém máscara de ações válidas
            action_mask = self.env.get_action_mask()
            
            # Agente escolhe ação
            action = current_agent.act(state, action_mask)
            
            # Executa ação no ambiente
            next_state, reward, done, info = self.env.step(action)
            
            # Armazena experiência
            current_agent.remember(state, action, reward, next_state, done)
            
            # Atualiza estado
            state = next_state
            total_reward += reward
            steps += 1
        
        # Finaliza episódio para todos os agentes
        for agent in self.agents:
            agent.end_episode(total_reward / self.num_players)
        
        final_score = self.env.game.game_state.score if self.env.game else 0
        
        return final_score, total_reward, steps
    
    def _train_agents(self):
        """Treina todos os agentes com experiências acumuladas."""
        total_loss = 0
        num_trained = 0
        
        for agent in self.agents:
            loss = agent.replay()
            if loss is not None:
                total_loss += loss
                num_trained += 1
        
        if num_trained > 0:
            avg_loss = total_loss / num_trained
            self.training_losses.append(avg_loss)
    
    def _evaluate(self, episode: int, num_eval_episodes: int = 10):
        """
        Avalia agentes sem exploração.
        
        Args:
            episode: Episódio atual de treinamento
            num_eval_episodes: Número de episódios de avaliação
        """
        print(f"\n🔍 Avaliando agentes (episódio {episode})...")
        
        # Salva epsilons atuais e define modo avaliação
        original_epsilons = [agent.epsilon for agent in self.agents]
        for agent in self.agents:
            agent.set_eval_mode()
        
        eval_scores = []
        eval_rewards = []
        
        for eval_ep in range(num_eval_episodes):
            state = self.env.reset()
            total_reward = 0
            done = False
            
            while not done:
                current_agent = self.agents[self.env.current_player_perspective]
                action_mask = self.env.get_action_mask()
                action = current_agent.act(state, action_mask)
                
                state, reward, done, _ = self.env.step(action)
                total_reward += reward
            
            eval_scores.append(self.env.game.game_state.score)
            eval_rewards.append(total_reward)
        
        # Restaura modo de treinamento
        for agent, epsilon in zip(self.agents, original_epsilons):
            agent.epsilon = epsilon
            agent.set_train_mode()
        
        # Registra métricas de avaliação
        avg_score = np.mean(eval_scores)
        avg_reward = np.mean(eval_rewards)
        
        self.eval_scores.append((episode, avg_score))
        self.eval_rewards.append((episode, avg_reward))
        
        print(f"📈 Avaliação - Pontuação média: {avg_score:.2f}, Recompensa média: {avg_reward:.2f}")
        
        # Plota progresso
        self._plot_progress()
    
    def _log_progress(self, episode: int, score: int, reward: float, steps: int):
        """Log do progresso do treinamento."""
        # Calcula métricas recentes
        recent_scores = self.training_scores[-100:] if len(self.training_scores) >= 100 else self.training_scores
        recent_rewards = self.training_rewards[-100:] if len(self.training_rewards) >= 100 else self.training_rewards
        recent_losses = self.training_losses[-100:] if len(self.training_losses) >= 100 else self.training_losses
        
        avg_score = np.mean(recent_scores)
        avg_reward = np.mean(recent_rewards)
        avg_loss = np.mean(recent_losses) if recent_losses else 0
        
        # Estatísticas dos agentes
        agent_stats = [agent.get_stats() for agent in self.agents]
        avg_epsilon = np.mean([stats['epsilon'] for stats in agent_stats])
        
        print(f"Ep {episode:6d} | Score: {score:2d} | Avg Score: {avg_score:5.2f} | "
              f"Reward: {reward:7.2f} | Avg Reward: {avg_reward:7.2f} | "
              f"Loss: {avg_loss:6.4f} | ε: {avg_epsilon:.3f} | Steps: {steps}")
    
    def _save_models(self, episode: int):
        """Salva modelos dos agentes."""
        print(f"\n💾 Salvando modelos (episódio {episode})...")
        
        for i, agent in enumerate(self.agents):
            model_path = f"{self.model_dir}/agent_{i}_episode_{episode}.pth"
            agent.save_model(model_path)
        
        # Salva métricas
        metrics = {
            'episode': episode,
            'training_scores': self.training_scores,
            'training_rewards': self.training_rewards,
            'training_losses': self.training_losses,
            'eval_scores': self.eval_scores,
            'eval_rewards': self.eval_rewards
        }
        
        metrics_path = f"{self.log_dir}/metrics_episode_{episode}.json"
        with open(metrics_path, 'w') as f:
            json.dump(metrics, f, indent=2)
    
    def _plot_progress(self):
        """Gera gráficos de progresso."""
        try:
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle(f'Progresso do Treinamento - {self.run_name}', fontsize=16)
            
            # 1. Pontuação ao longo do tempo
            if self.training_scores:
                axes[0, 0].plot(self.training_scores, alpha=0.3, label='Episódios')
                # Média móvel
                window = min(100, len(self.training_scores))
                if window > 1:
                    moving_avg = pd.Series(self.training_scores).rolling(window=window).mean()
                    axes[0, 0].plot(moving_avg, label=f'Média móvel ({window})')
                
                # Pontos de avaliação
                if self.eval_scores:
                    eval_episodes, eval_vals = zip(*self.eval_scores)
                    axes[0, 0].scatter(eval_episodes, eval_vals, color='red', 
                                     label='Avaliações', zorder=5)
                
                axes[0, 0].set_title('Pontuação por Episódio')
                axes[0, 0].set_xlabel('Episódio')
                axes[0, 0].set_ylabel('Pontuação')
                axes[0, 0].legend()
                axes[0, 0].grid(True, alpha=0.3)
            
            # 2. Recompensa ao longo do tempo
            if self.training_rewards:
                axes[0, 1].plot(self.training_rewards, alpha=0.3, label='Episódios')
                window = min(100, len(self.training_rewards))
                if window > 1:
                    moving_avg = pd.Series(self.training_rewards).rolling(window=window).mean()
                    axes[0, 1].plot(moving_avg, label=f'Média móvel ({window})')
                
                axes[0, 1].set_title('Recompensa por Episódio')
                axes[0, 1].set_xlabel('Episódio')
                axes[0, 1].set_ylabel('Recompensa Total')
                axes[0, 1].legend()
                axes[0, 1].grid(True, alpha=0.3)
            
            # 3. Loss de treinamento
            if self.training_losses:
                axes[1, 0].plot(self.training_losses, alpha=0.7)
                window = min(50, len(self.training_losses))
                if window > 1:
                    moving_avg = pd.Series(self.training_losses).rolling(window=window).mean()
                    axes[1, 0].plot(moving_avg, label=f'Média móvel ({window})')
                
                axes[1, 0].set_title('Loss de Treinamento')
                axes[1, 0].set_xlabel('Passo de Treinamento')
                axes[1, 0].set_ylabel('Loss')
                axes[1, 0].legend()
                axes[1, 0].grid(True, alpha=0.3)
            
            # 4. Comparação treinamento vs avaliação
            if self.eval_scores and len(self.training_scores) > 0:
                # Pontuação de treinamento (média móvel)
                window = min(100, len(self.training_scores))
                if window > 1:
                    train_moving_avg = pd.Series(self.training_scores).rolling(window=window).mean()
                    axes[1, 1].plot(range(len(train_moving_avg)), train_moving_avg, 
                                   label='Treinamento (média móvel)', alpha=0.7)
                
                # Pontuação de avaliação
                eval_episodes, eval_vals = zip(*self.eval_scores)
                axes[1, 1].plot(eval_episodes, eval_vals, 'ro-', 
                               label='Avaliação', linewidth=2, markersize=6)
                
                axes[1, 1].set_title('Treinamento vs Avaliação')
                axes[1, 1].set_xlabel('Episódio')
                axes[1, 1].set_ylabel('Pontuação')
                axes[1, 1].legend()
                axes[1, 1].grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            # Salva gráfico
            plot_path = f"{self.plot_dir}/progress.png"
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            plt.close()
            
        except Exception as e:
            print(f"Erro ao gerar gráficos: {e}")
    
    def _finalize_training(self, total_time: float):
        """Finaliza o treinamento e salva resultados finais."""
        print(f"\n🎉 Treinamento concluído!")
        print(f"⏱️  Tempo total: {total_time/3600:.2f} horas")
        
        # Salva modelos finais
        self._save_models(self.num_episodes)
        
        # Gera relatório final
        self._generate_final_report(total_time)
        
        # Gráfico final
        self._plot_progress()
        
        print(f"📁 Resultados salvos em: {self.log_dir}")
    
    def _generate_final_report(self, total_time: float):
        """Gera relatório final do treinamento."""
        report = {
            'training_summary': {
                'total_episodes': self.num_episodes,
                'total_time_hours': total_time / 3600,
                'num_players': self.num_players,
                'final_average_score': np.mean(self.training_scores[-100:]) if self.training_scores else 0,
                'best_score': max(self.training_scores) if self.training_scores else 0,
                'final_average_reward': np.mean(self.training_rewards[-100:]) if self.training_rewards else 0
            },
            'agent_stats': [agent.get_stats() for agent in self.agents],
            'evaluation_results': {
                'eval_episodes': len(self.eval_scores),
                'best_eval_score': max([score for _, score in self.eval_scores]) if self.eval_scores else 0,
                'final_eval_score': self.eval_scores[-1][1] if self.eval_scores else 0
            }
        }
        
        report_path = f"{self.log_dir}/final_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"📊 Relatório final salvo: {report_path}")


def main():
    """Função principal para executar treinamento."""
    print("🧠 Sistema de Treinamento Hanabi DQN")
    print("=" * 50)
    
    # Configurações de treinamento
    trainer = HanabiTrainer(
        num_players=2,          # Começando com 2 jogadores
        num_episodes=20000,     # Menos episódios para teste inicial
        eval_frequency=500,     # Avaliação mais frequente
        save_frequency=2000,    # Salvamento a cada 2000 episódios
        log_frequency=50        # Log mais frequente
    )
    
    # Executa treinamento
    trainer.train()


if __name__ == "__main__":
    main()
