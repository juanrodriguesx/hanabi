"""
Configurações padrão para o sistema Hanabi IA.

Este arquivo contém configurações recomendadas para diferentes
cenários de treinamento e uso do sistema.
"""

# =============================================================================
# CONFIGURAÇÕES DE TREINAMENTO
# =============================================================================

# Treinamento Rápido (Demonstração/Teste)
QUICK_TRAINING = {
    'num_players': 2,
    'num_episodes': 1000,
    'eval_frequency': 200,
    'save_frequency': 500,
    'log_frequency': 50,
    'max_steps_per_episode': 100
}

# Treinamento Padrão (Desenvolvimento)
STANDARD_TRAINING = {
    'num_players': 2,
    'num_episodes': 20000,
    'eval_frequency': 1000,
    'save_frequency': 5000,
    'log_frequency': 100,
    'max_steps_per_episode': 200
}

# Treinamento Completo (Produção)
FULL_TRAINING = {
    'num_players': 2,
    'num_episodes': 100000,
    'eval_frequency': 2000,
    'save_frequency': 10000,
    'log_frequency': 200,
    'max_steps_per_episode': 300
}

# Treinamento Multi-Jogador
MULTI_PLAYER_TRAINING = {
    'num_players': 3,
    'num_episodes': 150000,
    'eval_frequency': 3000,
    'save_frequency': 15000,
    'log_frequency': 300,
    'max_steps_per_episode': 400
}

# =============================================================================
# CONFIGURAÇÕES DO AGENTE DQN
# =============================================================================

# Configuração Padrão
DQN_DEFAULT = {
    'learning_rate': 0.001,
    'gamma': 0.95,
    'epsilon': 1.0,
    'epsilon_min': 0.01,
    'epsilon_decay': 0.995,
    'batch_size': 32,
    'memory_size': 10000,
    'target_update_frequency': 1000,
    'hidden_sizes': [512, 256, 128]
}

# Configuração Conservadora (Mais Estável)
DQN_CONSERVATIVE = {
    'learning_rate': 0.0005,
    'gamma': 0.99,
    'epsilon': 1.0,
    'epsilon_min': 0.05,
    'epsilon_decay': 0.999,
    'batch_size': 64,
    'memory_size': 20000,
    'target_update_frequency': 2000,
    'hidden_sizes': [256, 128, 64]
}

# Configuração Agressiva (Aprendizado Rápido)
DQN_AGGRESSIVE = {
    'learning_rate': 0.002,
    'gamma': 0.90,
    'epsilon': 1.0,
    'epsilon_min': 0.01,
    'epsilon_decay': 0.990,
    'batch_size': 16,
    'memory_size': 5000,
    'target_update_frequency': 500,
    'hidden_sizes': [1024, 512, 256]
}

# =============================================================================
# CONFIGURAÇÕES DO AMBIENTE
# =============================================================================

# Ambiente Padrão
ENV_DEFAULT = {
    'max_steps': 200,
    'reward_scale': 1.0,
    'penalty_invalid_action': -10,
    'reward_correct_play': 10,
    'reward_incorrect_play': -5,
    'reward_useful_hint': 1,
    'reward_victory': 100
}

# Ambiente com Recompensas Densas
ENV_DENSE_REWARDS = {
    'max_steps': 200,
    'reward_scale': 1.0,
    'penalty_invalid_action': -5,
    'reward_correct_play': 15,
    'reward_incorrect_play': -3,
    'reward_useful_hint': 2,
    'reward_victory': 150,
    'reward_partial_progress': 5
}

# =============================================================================
# CONFIGURAÇÕES DE ANÁLISE
# =============================================================================

# Análise Padrão
ANALYSIS_DEFAULT = {
    'num_eval_games': 100,
    'baseline_strategies': ['random', 'conservative', 'aggressive'],
    'metrics': ['score', 'win_rate', 'hint_efficiency', 'error_rate'],
    'plot_moving_average_window': 100
}

# Análise Detalhada
ANALYSIS_DETAILED = {
    'num_eval_games': 500,
    'baseline_strategies': ['random', 'conservative', 'aggressive', 'heuristic'],
    'metrics': ['score', 'win_rate', 'hint_efficiency', 'error_rate', 'game_length'],
    'plot_moving_average_window': 50,
    'save_game_replays': True,
    'compute_action_distributions': True
}

# =============================================================================
# PRESETS RECOMENDADOS POR CENÁRIO
# =============================================================================

# Para teste/demonstração rápida
DEMO_PRESET = {
    'training': QUICK_TRAINING,
    'agent': DQN_DEFAULT,
    'environment': ENV_DEFAULT,
    'analysis': ANALYSIS_DEFAULT
}

# Para desenvolvimento e experimentação
DEV_PRESET = {
    'training': STANDARD_TRAINING,
    'agent': DQN_DEFAULT,
    'environment': ENV_DEFAULT,
    'analysis': ANALYSIS_DEFAULT
}

# Para treinamento de produção
PRODUCTION_PRESET = {
    'training': FULL_TRAINING,
    'agent': DQN_CONSERVATIVE,
    'environment': ENV_DENSE_REWARDS,
    'analysis': ANALYSIS_DETAILED
}

# Para pesquisa acadêmica
RESEARCH_PRESET = {
    'training': MULTI_PLAYER_TRAINING,
    'agent': DQN_DEFAULT,
    'environment': ENV_DEFAULT,
    'analysis': ANALYSIS_DETAILED
}

# =============================================================================
# FUNÇÕES UTILITÁRIAS
# =============================================================================

def get_preset(preset_name: str) -> dict:
    """
    Retorna configuração pré-definida por nome.
    
    Args:
        preset_name: Nome do preset ('demo', 'dev', 'production', 'research')
        
    Returns:
        Dicionário com configurações completas
    """
    presets = {
        'demo': DEMO_PRESET,
        'dev': DEV_PRESET,
        'production': PRODUCTION_PRESET,
        'research': RESEARCH_PRESET
    }
    
    if preset_name not in presets:
        raise ValueError(f"Preset '{preset_name}' não encontrado. Disponíveis: {list(presets.keys())}")
    
    return presets[preset_name]

def merge_configs(base_config: dict, override_config: dict) -> dict:
    """
    Mescla configurações, permitindo sobrescrever valores específicos.
    
    Args:
        base_config: Configuração base
        override_config: Configurações para sobrescrever
        
    Returns:
        Configuração mesclada
    """
    merged = base_config.copy()
    
    for key, value in override_config.items():
        if isinstance(value, dict) and key in merged and isinstance(merged[key], dict):
            merged[key] = merge_configs(merged[key], value)
        else:
            merged[key] = value
    
    return merged

# =============================================================================
# EXEMPLO DE USO
# =============================================================================

if __name__ == "__main__":
    print("🎯 CONFIGURAÇÕES HANABI IA")
    print("=" * 50)
    
    # Exemplo: carregar preset de desenvolvimento
    config = get_preset('dev')
    print("Configuração de Desenvolvimento:")
    print(f"  Episódios: {config['training']['num_episodes']:,}")
    print(f"  Jogadores: {config['training']['num_players']}")
    print(f"  Learning Rate: {config['agent']['learning_rate']}")
    
    # Exemplo: personalizar configuração
    custom_config = merge_configs(
        get_preset('dev'), 
        {
            'training': {'num_episodes': 50000},
            'agent': {'learning_rate': 0.002}
        }
    )
    print("\nConfiguração Personalizada:")
    print(f"  Episódios: {custom_config['training']['num_episodes']:,}")
    print(f"  Learning Rate: {custom_config['agent']['learning_rate']}")
