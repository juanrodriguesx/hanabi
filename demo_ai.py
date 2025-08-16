"""
Demonstração do sistema de IA para Hanabi.

Este script mostra como usar o sistema completo de treinamento e avaliação
de agentes IA para o jogo Hanabi.
"""

import sys
import os
import time
from pathlib import Path

# Adiciona diretórios ao path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))
sys.path.append(str(current_dir / 'ai'))
sys.path.append(str(current_dir / 'src'))

try:
    from ai.environment.hanabi_env import HanabiEnvironment
    from ai.agents.dqn_agent import DQNAgent
    from ai.training.trainer import HanabiTrainer
    from ai.utils.analysis import compare_strategies, BaselineStrategy
    from src import create_game
except ImportError as e:
    print(f"Erro de importação: {e}")
    print("Verifique se todas as dependências estão instaladas e os caminhos estão corretos")
    sys.exit(1)


def demo_environment():
    """Demonstra o ambiente Hanabi."""
    print("🌍 DEMONSTRAÇÃO DO AMBIENTE HANABI")
    print("=" * 50)
    
    # Cria ambiente
    env = HanabiEnvironment(num_players=2, max_steps=50)
    
    print(f"Espaço de observação: {env.observation_space.shape}")
    print(f"Espaço de ação: {env.action_space.n}")
    
    # Executa alguns passos
    state = env.reset()
    print(f"\nEstado inicial (primeiras 10 dimensões): {state[:10]}")
    
    total_reward = 0
    steps = 0
    
    for step in range(10):
        # Ação aleatória válida
        action_mask = env.get_action_mask()
        valid_actions = [i for i, valid in enumerate(action_mask) if valid]
        
        if valid_actions:
            action = valid_actions[0]  # Primeira ação válida
            next_state, reward, done, info = env.step(action)
            
            total_reward += reward
            steps += 1
            
            print(f"Passo {step+1}: Ação {action}, Recompensa {reward:.2f}")
            
            if done:
                break
            
            state = next_state
    
    print(f"\nResumo: {steps} passos, recompensa total: {total_reward:.2f}")
    
    if env.game:
        print(f"Pontuação final: {env.game.game_state.score}")
        env.render()


def demo_agent():
    """Demonstra agente DQN básico."""
    print("\n🤖 DEMONSTRAÇÃO DO AGENTE DQN")
    print("=" * 50)
    
    # Cria ambiente e agente
    env = HanabiEnvironment(num_players=2)
    agent = DQNAgent(
        state_size=env.observation_space.shape[0],
        action_size=env.action_space.n,
        agent_id=0,
        epsilon=0.5  # 50% exploração para demonstração
    )
    
    print(f"Agente criado - Estado: {agent.state_size}, Ações: {agent.action_size}")
    print(f"Epsilon inicial: {agent.epsilon}")
    
    # Simula alguns episódios
    for episode in range(3):
        print(f"\n--- Episódio {episode + 1} ---")
        
        state = env.reset()
        total_reward = 0
        steps = 0
        
        while steps < 20:  # Limite para demonstração
            # Agente escolhe ação
            action_mask = env.get_action_mask()
            action = agent.act(state, action_mask)
            
            # Executa ação
            next_state, reward, done, info = env.step(action)
            
            # Armazena experiência
            agent.remember(state, action, reward, next_state, done)
            
            total_reward += reward
            steps += 1
            
            print(f"  Passo {steps}: Ação {action}, Recompensa {reward:.2f}")
            
            if done:
                break
            
            state = next_state
        
        # Treina agente se há experiências suficientes
        if len(agent.memory) >= agent.batch_size:
            loss = agent.replay()
            if loss:
                print(f"  Loss de treinamento: {loss:.4f}")
        
        agent.end_episode(total_reward)
        print(f"  Episódio finalizado - Recompensa total: {total_reward:.2f}")
        print(f"  Epsilon atual: {agent.epsilon:.3f}")


def demo_baseline_comparison():
    """Demonstra comparação entre estratégias baseline."""
    print("\n📊 COMPARAÇÃO DE ESTRATÉGIAS BASELINE")
    print("=" * 50)
    
    print("Comparando estratégias com 50 jogos cada...")
    
    try:
        results = compare_strategies(num_episodes=50, num_players=2)
        
        print("\nResultados:")
        print("-" * 40)
        
        for strategy, metrics in results.items():
            print(f"\n{strategy.upper()}:")
            print(f"  Pontuação média: {metrics['average_score']:.2f}")
            print(f"  Desvio padrão: {metrics['std_score']:.2f}")
            print(f"  Melhor jogo: {metrics['max_score']}")
            print(f"  Jogos perfeitos (25 pts): {metrics['perfect_games']}")
            print(f"  Taxa de sucesso (≥20 pts): {metrics['success_rate']:.1%}")
        
        # Determina melhor estratégia
        best_strategy = max(results.keys(), key=lambda x: results[x]['average_score'])
        print(f"\n🏆 Melhor estratégia baseline: {best_strategy.upper()}")
        
    except Exception as e:
        print(f"Erro na comparação: {e}")


def demo_quick_training():
    """Demonstra treinamento rápido para fins de teste."""
    print("\n🏋️ DEMONSTRAÇÃO DE TREINAMENTO RÁPIDO")
    print("=" * 50)
    
    print("Iniciando treinamento rápido (100 episódios para demonstração)...")
    
    try:
        # Cria trainer com configurações mínimas
        trainer = HanabiTrainer(
            num_players=2,
            num_episodes=100,      # Muito poucos episódios para demo
            eval_frequency=25,     # Avaliação frequente
            save_frequency=50,     # Salvamento frequente
            log_frequency=10       # Log frequente
        )
        
        print("Configuração:")
        print(f"  Jogadores: {trainer.num_players}")
        print(f"  Episódios: {trainer.num_episodes}")
        print(f"  Diretório de logs: {trainer.log_dir}")
        
        start_time = time.time()
        
        # Executa treinamento
        trainer.train()
        
        end_time = time.time()
        print(f"\n⏱️ Treinamento concluído em {end_time - start_time:.2f} segundos")
        
        # Mostra resultados
        if trainer.training_scores:
            avg_score = sum(trainer.training_scores) / len(trainer.training_scores)
            best_score = max(trainer.training_scores)
            print(f"📈 Pontuação média: {avg_score:.2f}")
            print(f"🎯 Melhor pontuação: {best_score}")
        
    except Exception as e:
        print(f"Erro no treinamento: {e}")
        import traceback
        traceback.print_exc()


def demo_interactive_game():
    """Demonstra jogo interativo básico."""
    print("\n🎮 DEMONSTRAÇÃO DE JOGO INTERATIVO")
    print("=" * 50)
    
    try:
        # Cria jogo simples
        game = create_game(2, ["Humano", "IA_Simples"])
        env = HanabiEnvironment(2)
        env.game = game
        
        print("Jogo criado com 2 jogadores")
        print("Estado inicial:")
        env.render()
        
        # Simula algumas jogadas
        moves = 0
        while not game.game_state.is_game_over and moves < 10:
            current_player = game.game_state.current_player
            
            # Estratégia simples: conservadora
            action = BaselineStrategy.conservative_strategy(env)
            
            try:
                next_state, reward, done, info = env.step(action)
                moves += 1
                
                print(f"\nJogada {moves} - Jogador {current_player}:")
                print(f"  Ação: {action}")
                print(f"  Recompensa: {reward:.2f}")
                
                if info.get('message'):
                    print(f"  Resultado: {info['message']}")
                
                if done:
                    break
                    
            except Exception as e:
                print(f"Erro na jogada: {e}")
                break
        
        print(f"\nJogo finalizado após {moves} jogadas")
        print(f"Pontuação final: {game.game_state.score}/25")
        
    except Exception as e:
        print(f"Erro no jogo interativo: {e}")


def main():
    """Função principal da demonstração."""
    print("🧠 SISTEMA DE IA PARA HANABI - DEMONSTRAÇÃO COMPLETA")
    print("=" * 70)
    
    try:
        # 1. Demonstra ambiente
        demo_environment()
        
        # 2. Demonstra agente DQN
        demo_agent()
        
        # 3. Compara estratégias baseline
        demo_baseline_comparison()
        
        # 4. Demonstra jogo interativo
        demo_interactive_game()
        
        # 5. Pergunta sobre treinamento
        print("\n" + "=" * 70)
        response = input("\n🤔 Deseja executar treinamento rápido (100 episódios)? [y/N]: ")
        
        if response.lower() in ['y', 'yes', 'sim', 's']:
            demo_quick_training()
        else:
            print("⏭️ Treinamento pulado. Para treinamento completo, execute:")
            print("   python ai/training/trainer.py")
        
        print("\n" + "=" * 70)
        print("✅ DEMONSTRAÇÃO CONCLUÍDA!")
        print("\nPróximos passos:")
        print("1. Execute treinamento completo: python ai/training/trainer.py")
        print("2. Analise resultados: python ai/utils/analysis.py")
        print("3. Ajuste hiperparâmetros conforme necessário")
        print("4. Teste com mais jogadores (3-5)")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Demonstração interrompida pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro na demonstração: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
