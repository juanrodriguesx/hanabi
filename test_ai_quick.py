#!/usr/bin/env python3
"""
Teste rápido do sistema de IA para Hanabi.
Demonstra o funcionamento básico dos componentes.
"""

import sys
import os
from pathlib import Path

# Adiciona diretórios ao path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir / 'src'))
sys.path.append(str(current_dir / 'ai'))

def test_backend():
    """Testa o backend do jogo."""
    print("🎮 TESTANDO BACKEND DO HANABI")
    print("=" * 40)
    
    try:
        from src import create_game
        game = create_game(num_players=2)
        
        print(f"✅ Jogo criado com {game.player_service.get_players_count()} jogadores")
        print(f"✅ Baralho tem {game.deck_service.cards_remaining()} cartas")
        players = game.player_service.get_all_players()
        print(f"✅ Jogador 1 tem {len(players[0].hand)} cartas na mão")
        print(f"✅ Estado inicial: {game.game_state.game_status}")
        
        return True
    except Exception as e:
        print(f"❌ Erro no backend: {e}")
        return False

def test_environment():
    """Testa o ambiente de RL."""
    print("\n🌍 TESTANDO AMBIENTE DE RL")
    print("=" * 40)
    
    try:
        from ai.environment.hanabi_env import HanabiEnvironment
        
        env = HanabiEnvironment(num_players=2, max_steps=20)
        print(f"✅ Ambiente criado para {env.num_players} jogadores")
        print(f"✅ Espaço de observação: {env.observation_space.shape}")
        print(f"✅ Espaço de ação: {env.action_space.n}")
        
        # Teste básico
        state = env.reset()
        print(f"✅ Reset OK - Estado shape: {state.shape}")
        
        # Ação aleatória
        action = env.action_space.sample()
        next_state, reward, done, info = env.step(action)
        print(f"✅ Step OK - Ação: {action}, Reward: {reward}, Done: {done}")
        
        return True
    except Exception as e:
        print(f"❌ Erro no ambiente: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_agent():
    """Testa o agente DQN."""
    print("\n🤖 TESTANDO AGENTE DQN")
    print("=" * 40)
    
    try:
        from ai.agents.dqn_agent import DQNAgent
        from ai.environment.hanabi_env import HanabiEnvironment
        
        env = HanabiEnvironment(num_players=2)
        state = env.reset()
        
        agent = DQNAgent(
            state_size=len(state),
            action_size=env.action_space.n,
            agent_id=0
        )
        
        print(f"✅ Agente criado - State size: {len(state)}, Action size: {env.action_space.n}")
        
        # Teste de ação
        action = agent.act(state)
        print(f"✅ Ação escolhida: {action}")
        
        # Teste de aprendizado
        next_state, reward, done, _ = env.step(action)
        agent.remember(state, action, reward, next_state, done)
        print(f"✅ Experiência adicionada ao buffer")
        
        return True
    except Exception as e:
        print(f"❌ Erro no agente: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_training_setup():
    """Testa configuração do treinamento."""
    print("\n🏋️ TESTANDO CONFIGURAÇÃO DE TREINAMENTO")
    print("=" * 40)
    
    try:
        from ai.training.trainer import HanabiTrainer
        
        trainer = HanabiTrainer(
            num_players=2,
            num_episodes=10,  # Poucos episódios para teste
            eval_frequency=5,
            log_frequency=2
        )
        
        print(f"✅ Trainer criado para {trainer.num_players} jogadores")
        print(f"✅ {trainer.num_episodes} episódios configurados")
        
        return True
    except Exception as e:
        print(f"❌ Erro no trainer: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Executa todos os testes."""
    print("🧠 TESTE RÁPIDO DO SISTEMA DE IA HANABI")
    print("=" * 50)
    
    tests = [
        test_backend,
        test_environment,
        test_agent,
        test_training_setup
    ]
    
    results = []
    for test in tests:
        result = test()
        results.append(result)
    
    print("\n📊 RESULTADOS DOS TESTES")
    print("=" * 30)
    
    if all(results):
        print("🎉 TODOS OS TESTES PASSARAM!")
        print("✅ Sistema de IA está pronto para treinamento")
        print("\n🚀 Para começar o treinamento, execute:")
        print("   python demo_ai.py")
    else:
        print("❌ Alguns testes falharam")
        print("🔧 Verifique os erros acima antes de prosseguir")
    
    return all(results)

if __name__ == "__main__":
    main()
