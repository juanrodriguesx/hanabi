#!/usr/bin/env python3
"""
Treinamento Completo de IA para Hanabi - Sistema de Aprendizagem por Reforço.

Este script executa um treinamento completo e robusto com agentes DQN
aprendendo a jogar Hanabi cooperativamente com múltiplos jogadores.
"""

import sys
import os
from pathlib import Path
import argparse

# Adiciona diretórios ao path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir / 'src'))
sys.path.append(str(current_dir / 'ai'))

from ai.training.trainer import HanabiTrainer

def main():
    """Treinamento completo configurável."""
    parser = argparse.ArgumentParser(description='Treinamento completo de IA para Hanabi')
    
    parser.add_argument('--players', type=int, default=2, choices=[2, 3, 4, 5],
                       help='Número de jogadores AI (2-5)')
    parser.add_argument('--episodes', type=int, default=50000,
                       help='Número de episódios de treinamento')
    parser.add_argument('--eval-freq', type=int, default=1000,
                       help='Frequência de avaliação')
    parser.add_argument('--save-freq', type=int, default=5000,
                       help='Frequência de salvamento')
    parser.add_argument('--log-freq', type=int, default=100,
                       help='Frequência de logging')
    parser.add_argument('--max-steps', type=int, default=200,
                       help='Máximo de passos por episódio')
    
    args = parser.parse_args()
    
    print("🧠 TREINAMENTO COMPLETO - HANABI IA")
    print("=" * 50)
    print(f"Configuração:")
    print(f"  • Jogadores: {args.players}")
    print(f"  • Episódios: {args.episodes:,}")
    print(f"  • Avaliação a cada: {args.eval_freq} episódios")
    print(f"  • Algoritmo: Deep Q-Learning (DQN)")
    print()
    
    # Estimativa de tempo
    time_per_episode = 0.05  # segundos (estimativa)
    estimated_time = (args.episodes * time_per_episode) / 3600
    print(f"⏱️  Tempo estimado: {estimated_time:.1f} horas")
    print()
    
    # Confirmar início
    response = input("Deseja iniciar o treinamento? (s/N): ")
    if response.lower() not in ['s', 'sim', 'y', 'yes']:
        print("Treinamento cancelado.")
        return
    
    # Criar trainer
    trainer = HanabiTrainer(
        num_players=args.players,
        num_episodes=args.episodes,
        eval_frequency=args.eval_freq,
        save_frequency=args.save_freq,
        log_frequency=args.log_freq,
        max_steps_per_episode=args.max_steps
    )
    
    # Executar treinamento
    try:
        print("\n🚀 INICIANDO TREINAMENTO COMPLETO...")
        history = trainer.train()
        
        print("\n✅ TREINAMENTO CONCLUÍDO COM SUCESSO!")
        print(f"📊 Score médio final: {sum(history['scores'][-100:]) / 100:.2f}")
        print(f"🏆 Melhor score: {max(history['scores'])}")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Treinamento interrompido pelo usuário")
        print("💾 Modelos foram salvos nos checkpoints intermediários")
        
    except Exception as e:
        print(f"\n❌ Erro durante o treinamento: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
