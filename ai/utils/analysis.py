"""
Utilitários para análise e visualização do treinamento de IA.

Este módulo fornece ferramentas para analisar o desempenho dos agentes
e comparar diferentes estratégias.
"""

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json
import os
import sys
from typing import List, Dict, Tuple, Optional
from pathlib import Path

# Adiciona src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from src import create_game, Color, HintType
from ..agents.dqn_agent import DQNAgent
from ..environment.hanabi_env import HanabiEnvironment


class BaselineStrategy:
    """
    Estratégias baseline para comparação com agentes IA.
    
    Implementa estratégias simples e heurísticas para servir
    como baseline de comparação.
    """
    
    @staticmethod
    def random_strategy(env: HanabiEnvironment) -> int:
        """Estratégia completamente aleatória."""
        action_mask = env.get_action_mask()
        valid_actions = np.where(action_mask)[0]
        if len(valid_actions) > 0:
            return np.random.choice(valid_actions)
        return np.random.randint(0, env.action_space.n)
    
    @staticmethod
    def conservative_strategy(env: HanabiEnvironment) -> int:
        """
        Estratégia conservadora:
        - Prioriza dar dicas se há fichas disponíveis
        - Descarta se fichas de dica estão baixas
        - Joga carta apenas se confiante
        """
        action_mask = env.get_action_mask()
        valid_actions = np.where(action_mask)[0]
        
        if len(valid_actions) == 0:
            return 0
        
        # Se há muitas fichas de dica, dê dicas
        if env.game.game_state.hint_tokens >= 6:
            # Procura ações de dar dica
            hint_actions = [a for a in valid_actions if a >= 10]
            if hint_actions:
                return np.random.choice(hint_actions)
        
        # Se fichas de dica estão baixas, descarte
        if env.game.game_state.hint_tokens <= 2:
            # Procura ações de descartar
            discard_actions = [a for a in valid_actions if 5 <= a <= 9]
            if discard_actions:
                return np.random.choice(discard_actions)
        
        # Caso contrário, escolha aleatória entre as válidas
        return np.random.choice(valid_actions)
    
    @staticmethod
    def greedy_strategy(env: HanabiEnvironment) -> int:
        """
        Estratégia gananciosa:
        - Sempre tenta jogar carta se possível
        - Descarta se não conseguir jogar
        - Dá dica como último recurso
        """
        action_mask = env.get_action_mask()
        valid_actions = np.where(action_mask)[0]
        
        if len(valid_actions) == 0:
            return 0
        
        # Prioriza jogar cartas
        play_actions = [a for a in valid_actions if 0 <= a <= 4]
        if play_actions:
            return np.random.choice(play_actions)
        
        # Se não pode jogar, descarta
        discard_actions = [a for a in valid_actions if 5 <= a <= 9]
        if discard_actions:
            return np.random.choice(discard_actions)
        
        # Como último recurso, dá dica
        hint_actions = [a for a in valid_actions if a >= 10]
        if hint_actions:
            return np.random.choice(hint_actions)
        
        return np.random.choice(valid_actions)


class PerformanceAnalyzer:
    """
    Analisador de desempenho para agentes IA.
    
    Fornece métricas detalhadas e comparações entre diferentes
    estratégias e configurações de treinamento.
    """
    
    def __init__(self, log_dir: str):
        """
        Inicializa analisador.
        
        Args:
            log_dir: Diretório com logs de treinamento
        """
        self.log_dir = Path(log_dir)
        self.metrics = {}
        self.load_metrics()
    
    def load_metrics(self):
        """Carrega métricas de treinamento."""
        try:
            # Procura pelo arquivo de métricas mais recente
            metrics_files = list(self.log_dir.glob("metrics_episode_*.json"))
            if metrics_files:
                latest_metrics = max(metrics_files, key=lambda x: x.stat().st_mtime)
                with open(latest_metrics, 'r') as f:
                    self.metrics = json.load(f)
                print(f"Métricas carregadas de: {latest_metrics}")
            else:
                print("Nenhum arquivo de métricas encontrado")
        except Exception as e:
            print(f"Erro ao carregar métricas: {e}")
    
    def plot_training_curves(self, save_path: Optional[str] = None):
        """Plota curvas de treinamento."""
        if not self.metrics:
            print("Nenhuma métrica disponível para plotar")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # 1. Pontuação de treinamento
        scores = self.metrics.get('training_scores', [])
        if scores:
            axes[0, 0].plot(scores, alpha=0.3, label='Pontuação por episódio')
            # Média móvel
            window = min(100, len(scores))
            moving_avg = pd.Series(scores).rolling(window=window).mean()
            axes[0, 0].plot(moving_avg, label=f'Média móvel ({window})', linewidth=2)
            axes[0, 0].set_title('Pontuação ao Longo do Treinamento')
            axes[0, 0].set_xlabel('Episódio')
            axes[0, 0].set_ylabel('Pontuação')
            axes[0, 0].legend()
            axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Recompensa de treinamento
        rewards = self.metrics.get('training_rewards', [])
        if rewards:
            axes[0, 1].plot(rewards, alpha=0.3, label='Recompensa por episódio')
            window = min(100, len(rewards))
            moving_avg = pd.Series(rewards).rolling(window=window).mean()
            axes[0, 1].plot(moving_avg, label=f'Média móvel ({window})', linewidth=2)
            axes[0, 1].set_title('Recompensa ao Longo do Treinamento')
            axes[0, 1].set_xlabel('Episódio')
            axes[0, 1].set_ylabel('Recompensa Total')
            axes[0, 1].legend()
            axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Loss de treinamento
        losses = self.metrics.get('training_losses', [])
        if losses:
            axes[1, 0].plot(losses, alpha=0.7, label='Loss')
            window = min(50, len(losses))
            moving_avg = pd.Series(losses).rolling(window=window).mean()
            axes[1, 0].plot(moving_avg, label=f'Média móvel ({window})', linewidth=2)
            axes[1, 0].set_title('Loss de Treinamento')
            axes[1, 0].set_xlabel('Passo de Treinamento')
            axes[1, 0].set_ylabel('Loss')
            axes[1, 0].legend()
            axes[1, 0].grid(True, alpha=0.3)
        
        # 4. Avaliação vs Treinamento
        eval_scores = self.metrics.get('eval_scores', [])
        if eval_scores and scores:
            # Pontuação de avaliação
            eval_episodes, eval_vals = zip(*eval_scores)
            axes[1, 1].plot(eval_episodes, eval_vals, 'ro-', 
                           label='Avaliação', linewidth=2, markersize=6)
            
            # Média móvel do treinamento
            window = min(100, len(scores))
            moving_avg = pd.Series(scores).rolling(window=window).mean()
            axes[1, 1].plot(range(len(moving_avg)), moving_avg, 
                           label='Treinamento (média móvel)', alpha=0.7)
            
            axes[1, 1].set_title('Treinamento vs Avaliação')
            axes[1, 1].set_xlabel('Episódio')
            axes[1, 1].set_ylabel('Pontuação')
            axes[1, 1].legend()
            axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Gráfico salvo em: {save_path}")
        else:
            plt.show()
        
        plt.close()
    
    def get_performance_summary(self) -> Dict:
        """Retorna resumo de desempenho."""
        if not self.metrics:
            return {}
        
        scores = self.metrics.get('training_scores', [])
        rewards = self.metrics.get('training_rewards', [])
        eval_scores = self.metrics.get('eval_scores', [])
        
        summary = {
            'total_episodes': len(scores),
            'final_average_score': np.mean(scores[-100:]) if len(scores) >= 100 else np.mean(scores) if scores else 0,
            'best_score': max(scores) if scores else 0,
            'final_average_reward': np.mean(rewards[-100:]) if len(rewards) >= 100 else np.mean(rewards) if rewards else 0,
            'convergence_episode': self._estimate_convergence(scores),
            'improvement_rate': self._calculate_improvement_rate(scores)
        }
        
        if eval_scores:
            eval_vals = [score for _, score in eval_scores]
            summary.update({
                'best_eval_score': max(eval_vals),
                'final_eval_score': eval_vals[-1],
                'eval_score_std': np.std(eval_vals)
            })
        
        return summary
    
    def _estimate_convergence(self, scores: List[float], window: int = 1000) -> Optional[int]:
        """Estima episódio de convergência."""
        if len(scores) < window * 2:
            return None
        
        # Procura por platô na média móvel
        moving_avg = pd.Series(scores).rolling(window=window).mean()
        
        # Considera convergido quando variação é pequena
        for i in range(window, len(moving_avg) - window):
            recent_std = moving_avg[i:i+window].std()
            if recent_std < 0.5:  # Threshold de convergência
                return i
        
        return None
    
    def _calculate_improvement_rate(self, scores: List[float]) -> float:
        """Calcula taxa de melhoria."""
        if len(scores) < 100:
            return 0
        
        early_avg = np.mean(scores[:100])
        late_avg = np.mean(scores[-100:])
        
        if early_avg == 0:
            return 0
        
        return (late_avg - early_avg) / early_avg * 100


def compare_strategies(num_episodes: int = 100, num_players: int = 2) -> Dict:
    """
    Compara diferentes estratégias baseline.
    
    Args:
        num_episodes: Número de episódios para teste
        num_players: Número de jogadores
        
    Returns:
        Dicionário com resultados da comparação
    """
    print(f"🔍 Comparando estratégias baseline ({num_episodes} episódios)")
    
    env = HanabiEnvironment(num_players)
    strategies = {
        'random': BaselineStrategy.random_strategy,
        'conservative': BaselineStrategy.conservative_strategy,
        'greedy': BaselineStrategy.greedy_strategy
    }
    
    results = {}
    
    for strategy_name, strategy_func in strategies.items():
        print(f"Testando estratégia: {strategy_name}")
        
        scores = []
        rewards = []
        
        for episode in range(num_episodes):
            state = env.reset()
            total_reward = 0
            done = False
            
            while not done:
                action = strategy_func(env)
                state, reward, done, _ = env.step(action)
                total_reward += reward
            
            scores.append(env.game.game_state.score)
            rewards.append(total_reward)
        
        results[strategy_name] = {
            'average_score': np.mean(scores),
            'std_score': np.std(scores),
            'max_score': np.max(scores),
            'average_reward': np.mean(rewards),
            'perfect_games': sum(1 for s in scores if s == 25),
            'success_rate': sum(1 for s in scores if s >= 20) / len(scores)
        }
    
    return results


def evaluate_trained_agent(model_path: str, num_episodes: int = 100) -> Dict:
    """
    Avalia agente treinado contra estratégias baseline.
    
    Args:
        model_path: Caminho para modelo treinado
        num_episodes: Número de episódios para avaliação
        
    Returns:
        Resultados da avaliação
    """
    print(f"🤖 Avaliando agente treinado: {model_path}")
    
    # Carrega agente
    env = HanabiEnvironment(2)  # Assume 2 jogadores
    agent = DQNAgent(
        state_size=env.observation_space.shape[0],
        action_size=env.action_space.n,
        agent_id=0
    )
    
    try:
        agent.load_model(model_path)
        agent.set_eval_mode()
    except:
        print(f"Erro ao carregar modelo: {model_path}")
        return {}
    
    scores = []
    rewards = []
    
    for episode in range(num_episodes):
        state = env.reset()
        total_reward = 0
        done = False
        
        while not done:
            if env.current_player_perspective == 0:
                # Agente treinado
                action_mask = env.get_action_mask()
                action = agent.act(state, action_mask)
            else:
                # Estratégia baseline para outros jogadores
                action = BaselineStrategy.conservative_strategy(env)
            
            state, reward, done, _ = env.step(action)
            total_reward += reward
        
        scores.append(env.game.game_state.score)
        rewards.append(total_reward)
    
    return {
        'average_score': np.mean(scores),
        'std_score': np.std(scores),
        'max_score': np.max(scores),
        'average_reward': np.mean(rewards),
        'perfect_games': sum(1 for s in scores if s == 25),
        'success_rate': sum(1 for s in scores if s >= 20) / len(scores)
    }


def main():
    """Função principal para análise."""
    print("📊 Análise de Desempenho - Hanabi IA")
    print("=" * 50)
    
    # 1. Compara estratégias baseline
    print("\n1. Comparando estratégias baseline...")
    baseline_results = compare_strategies(num_episodes=200)
    
    print("\nResultados das estratégias baseline:")
    for strategy, results in baseline_results.items():
        print(f"\n{strategy.upper()}:")
        print(f"  Pontuação média: {results['average_score']:.2f} ± {results['std_score']:.2f}")
        print(f"  Pontuação máxima: {results['max_score']}")
        print(f"  Jogos perfeitos: {results['perfect_games']}")
        print(f"  Taxa de sucesso (≥20): {results['success_rate']:.1%}")
    
    # 2. Procura por modelos treinados
    models_dir = Path("models")
    if models_dir.exists():
        model_files = list(models_dir.glob("**/agent_0_episode_*.pth"))
        if model_files:
            latest_model = max(model_files, key=lambda x: x.stat().st_mtime)
            print(f"\n2. Avaliando modelo treinado: {latest_model}")
            
            agent_results = evaluate_trained_agent(str(latest_model))
            if agent_results:
                print("\nResultados do agente treinado:")
                print(f"  Pontuação média: {agent_results['average_score']:.2f} ± {agent_results['std_score']:.2f}")
                print(f"  Pontuação máxima: {agent_results['max_score']}")
                print(f"  Jogos perfeitos: {agent_results['perfect_games']}")
                print(f"  Taxa de sucesso (≥20): {agent_results['success_rate']:.1%}")
    
    # 3. Analisa logs de treinamento
    logs_dir = Path("logs")
    if logs_dir.exists():
        log_folders = [d for d in logs_dir.iterdir() if d.is_dir()]
        if log_folders:
            latest_log = max(log_folders, key=lambda x: x.stat().st_mtime)
            print(f"\n3. Analisando logs de treinamento: {latest_log}")
            
            analyzer = PerformanceAnalyzer(str(latest_log))
            summary = analyzer.get_performance_summary()
            
            if summary:
                print("\nResumo do treinamento:")
                print(f"  Total de episódios: {summary['total_episodes']}")
                print(f"  Pontuação final (média): {summary['final_average_score']:.2f}")
                print(f"  Melhor pontuação: {summary['best_score']}")
                if summary.get('convergence_episode'):
                    print(f"  Convergência (estimada): episódio {summary['convergence_episode']}")
                print(f"  Taxa de melhoria: {summary['improvement_rate']:.1f}%")
            
            # Gera gráficos
            plot_path = f"analysis_plots_{latest_log.name}.png"
            analyzer.plot_training_curves(plot_path)


if __name__ == "__main__":
    main()
