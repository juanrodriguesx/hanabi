# Hanabi Backend - Arquitetura de Microsserviços

Este projeto implementa um backend completo para o jogo de cartas cooperativo **Hanabi** em Python, usando **arquitetura de microsserviços** com separação clara de responsabilidades e boas práticas de design.

## 📋 Sobre o Jogo

Hanabi é um jogo cooperativo de 2 a 5 jogadores onde o objetivo é construir fogos de artifício (pilhas de cartas) em ordem crescente. A peculiaridade é que cada jogador vê apenas as cartas dos outros, mas não as próprias!

### Regras Principais

- **Baralho**: 50 cartas com 5 cores (azul, vermelho, verde, amarelo, branco) e números 1-5
- **Distribuição**: 3 cartas "1", 2 cartas "2,3,4", 1 carta "5" por cor
- **Objetivo**: Construir pilhas de 1 a 5 em cada cor (pontuação máxima: 25)
- **Recursos**: 8 fichas de dica, 3 fichas de erro

### Ações Possíveis

1. **Dar Dica**: Informar cor ou número das cartas de outro jogador (consome 1 ficha de dica)
2. **Jogar Carta**: Tentar colocar carta na pilha correta (erro consome 1 ficha de erro)
3. **Descartar Carta**: Descartar e recuperar 1 ficha de dica

## 🏗️ Arquitetura de Microsserviços

### Estrutura do Projeto

```
hanabi/
├── src/
│   ├── models/           # Modelos de dados
│   │   ├── __init__.py
│   │   ├── enums.py      # Color, GameStatus, HintType, etc.
│   │   ├── card.py       # Classe Card
│   │   ├── hint.py       # Classe Hint
│   │   └── player.py     # Classe Player
│   ├── services/         # Lógica de negócio (microsserviços)
│   │   ├── __init__.py
│   │   ├── deck_service.py      # Gerenciamento do baralho
│   │   ├── player_service.py    # Gerenciamento de jogadores
│   │   └── game_state_service.py # Estado do jogo
│   ├── actions/          # Ações do jogo
│   │   ├── __init__.py
│   │   ├── base_action.py       # Interface base
│   │   ├── give_hint_action.py  # Dar dicas
│   │   ├── play_card_action.py  # Jogar cartas
│   │   └── discard_card_action.py # Descartar cartas
│   ├── exceptions/       # Exceções customizadas
│   │   └── __init__.py
│   ├── game_engine.py    # Motor principal (orquestrador)
│   └── __init__.py
```
├── ai/                   # Sistema de Inteligência Artificial
│   ├── environment/      # Ambiente de Aprendizagem por Reforço
│   │   └── hanabi_env.py # Ambiente compatível com OpenAI Gym
│   ├── agents/           # Agentes de IA
│   │   └── dqn_agent.py  # Agente Deep Q-Network
│   ├── training/         # Sistema de treinamento
│   │   └── trainer.py    # Coordenador de treinamento multi-agente
│   └── utils/            # Utilitários de análise
│       └── analysis.py   # Estratégias baseline e análise
├── tests/               # Testes unitários
├── logs/                # Logs de treinamento (gerado automaticamente)
├── models/              # Modelos treinados (gerado automaticamente)
├── plots/               # Gráficos de análise (gerado automaticamente)
├── README.md            # Esta documentação
├── requirements.txt     # Dependências do projeto
├── architecture_overview.py  # Visão geral da arquitetura
├── example_usage.py     # Exemplo de uso do backend
├── ai_strategy.py       # Estratégia detalhada de IA
├── demo_ai.py          # Demonstração completa do sistema de IA
├── test_ai_quick.py    # Teste rápido dos componentes
├── quick_train.py      # Treinamento rápido de demonstração
└── train_complete.py   # Treinamento completo configurável
├── example_usage.py     # Exemplos de uso
├── requirements.txt     # Dependências
└── README.md           # Este arquivo
```

### Microsserviços Implementados

#### 1. **DeckService** - Gerenciamento do Baralho
- Criação e inicialização das 50 cartas
- Embaralhamento e distribuição
- Controle de cartas restantes
- Composição do baralho

#### 2. **PlayerService** - Gerenciamento de Jogadores  
- Criação e configuração de jogadores
- Distribuição de cartas iniciais
- Operações na mão dos jogadores
- Histórico de dicas recebidas

#### 3. **GameStateService** - Estado do Jogo
- Controle de turnos e pontuação
- Gerenciamento de fichas (dica/erro)
- Pilhas de fogo de artifício
- Condições de vitória/derrota

### Design Patterns Utilizados

- **Microservices Architecture**: Separação clara de responsabilidades
- **Command Pattern**: Ações do jogo implementadas como comandos
- **Strategy Pattern**: Diferentes estratégias de IA e baseline
- **Observer Pattern**: Sistema de eventos para ações do jogo
- **Factory Pattern**: Criação de jogos e agentes

## 🤖 Sistema de Inteligência Artificial

### Visão Geral

O sistema de IA implementa **Aprendizagem por Reforço** usando **Deep Q-Learning (DQN)** para treinar agentes independentes que aprendem a jogar Hanabi cooperativamente.

### Características Principais

- **Multi-Agente**: Múltiplos agentes AI independentes (2-5 jogadores)
- **Cooperativo**: Todos os agentes trabalham para o mesmo objetivo
- **Deep Q-Learning**: Redes neurais para aproximar função Q(s,a)
- **Experience Replay**: Buffer de experiências para estabilidade
- **Target Network**: Rede alvo para convergência estável
- **ε-greedy**: Estratégia de exploração vs exploitação

### Componentes da IA

#### 1. **Ambiente de Aprendizagem** (`ai/environment/hanabi_env.py`)
```python
# Ambiente compatível com OpenAI Gym
env = HanabiEnvironment(num_players=2, max_steps=200)
state = env.reset()
action = agent.act(state)
next_state, reward, done, info = env.step(action)
```

#### 2. **Agente DQN** (`ai/agents/dqn_agent.py`)
```python
# Agente com rede neural e replay buffer
agent = DQNAgent(
    state_size=128,
    action_size=20,
    agent_id=0,
    learning_rate=0.001,
    gamma=0.95
)
```

#### 3. **Sistema de Treinamento** (`ai/training/trainer.py`)
```python
# Treinamento coordenado de múltiplos agentes
trainer = HanabiTrainer(
    num_players=2,
    num_episodes=50000,
    eval_frequency=1000
)
history = trainer.train()
```

### Representação de Estado

- **Cartas Visíveis**: One-hot encoding das cartas dos outros jogadores
- **Histórico de Dicas**: Dicas recebidas e processadas
- **Estado das Pilhas**: Progresso dos fogos de artifício
- **Fichas Disponíveis**: Dicas e erros restantes
- **Contexto do Jogo**: Turno atual, cartas restantes

### Espaço de Ações

- **Ações 0-4**: Jogar carta nas posições 0-4 da mão
- **Ações 5-9**: Descartar carta nas posições 0-4 da mão  
- **Ações 10+**: Dar dicas de cor/número para outros jogadores

### Sistema de Recompensas

- **+10**: Carta jogada corretamente nas pilhas
- **-5**: Carta jogada incorretamente (erro)
- **+1**: Dica útil fornecida a outro jogador
- **+100**: Vitória completa (pontuação máxima 25)
- **+score**: Recompensa proporcional à pontuação final

## 🚀 Como Usar o Sistema de IA

### Teste Rápido
```bash
# Testa todos os componentes
python test_ai_quick.py

# Demonstração com treinamento curto
python quick_train.py
```

### Treinamento Completo
```bash
# Treinamento padrão (2 jogadores, 50k episódios)
python train_complete.py

# Treinamento customizado
python train_complete.py --players 3 --episodes 100000 --eval-freq 2000
```

### Demonstração Completa
```bash
# Demonstra ambiente, agente, baseline e treinamento
python demo_ai.py
```

### Análise de Resultados
```python
from ai.utils.analysis import compare_strategies, BaselineStrategy

# Compara IA treinada com estratégias baseline
results = compare_strategies(
    trained_agents=[agent1, agent2],
    baseline_strategies=[BaselineStrategy.RANDOM, BaselineStrategy.CONSERVATIVE],
    num_games=100
)
```

## 📊 Métricas e Avaliação

### Métricas de Treinamento
- **Score por Episódio**: Pontuação final (0-25)
- **Recompensa Total**: Soma de recompensas do episódio
- **Taxa de Exploração (ε)**: Diminui ao longo do treinamento
- **Loss da Rede Neural**: Erro na aproximação Q(s,a)

### Métricas de Avaliação
- **Pontuação Média**: Performance média em modo avaliação
- **Taxa de Vitórias**: Percentual de jogos com pontuação máxima
- **Eficiência**: Uso otimizado de fichas de dica/erro
- **Qualidade das Dicas**: Impacto nas jogadas subsequentes

### Comparação com Baselines
- **Estratégia Aleatória**: Ações completamente aleatórias
- **Estratégia Conservadora**: Foca em dar dicas e descartar
- **Estratégia Agressiva**: Tenta jogar cartas frequentemente

## 📈 Resultados Esperados

### Progressão do Treinamento
- **Episódios 0-10k**: Exploração, score baixo (0-5)
- **Episódios 10k-30k**: Aprendizado básico, score médio (5-15)
- **Episódios 30k-50k**: Convergência, score alto (15-25)

### Performance Final
- **2 Jogadores**: Score médio 18-22/25
- **3 Jogadores**: Score médio 15-20/25  
- **4+ Jogadores**: Score médio 12-18/25

## 🔧 Configuração e Hiperparâmetros

### Parâmetros DQN
```python
# Rede Neural
hidden_layers = [512, 256, 128]
learning_rate = 0.001
dropout = 0.1

# Treinamento
gamma = 0.95              # Fator de desconto
epsilon_start = 1.0       # Exploração inicial
epsilon_end = 0.01        # Exploração final
epsilon_decay = 0.995     # Decaimento de exploração
batch_size = 32           # Tamanho do batch
memory_size = 10000       # Tamanho do buffer
target_update = 1000      # Atualização da target network
```

### Parâmetros de Treinamento
```python
# Configuração de Episódios
num_episodes = 50000      # Total de episódios
max_steps = 200          # Máximo de passos por episódio
eval_frequency = 1000    # Avaliação a cada N episódios
save_frequency = 5000    # Salvamento a cada N episódios
log_frequency = 100      # Log a cada N episódios
```

## 📁 Estrutura de Arquivos Gerados

```
logs/hanabi_2p_YYYYMMDD_HHMMSS/
├── config.json              # Configuração do treinamento
├── final_report.json        # Relatório final
└── metrics_episode_X.json   # Métricas intermediárias

models/hanabi_2p_YYYYMMDD_HHMMSS/
├── agent_0_episode_X.pth    # Modelo do agente 0
└── agent_1_episode_X.pth    # Modelo do agente 1

plots/hanabi_2p_YYYYMMDD_HHMMSS/
└── training_progress.png    # Gráficos de progresso
```

## 🎯 Estratégias de IA Implementadas

### Estratégias Baseline
1. **RandomStrategy**: Ações completamente aleatórias
2. **ConservativeStrategy**: Prioriza dar dicas e descartar
3. **AggressiveStrategy**: Tenta jogar cartas frequentemente
4. **HeuristicStrategy**: Usa regras básicas do jogo

### Estratégias Avançadas (Futuro)
1. **Self-Play**: Agentes treinam uns contra os outros
2. **Multi-Agent PPO**: Algoritmo actor-critic para múltiplos agentes
3. **Curriculum Learning**: Treinamento progressivo de dificuldade
4. **Hierarchical RL**: Decomposição de ações em sub-objetivos

## 🔮 Desenvolvimento Futuro

### Próximas Implementações
- [ ] **Algoritmos Avançados**: A3C, PPO, Rainbow DQN
- [ ] **Self-Play Training**: Agentes aprendem jogando entre si
- [ ] **Interface Humano vs IA**: Jogos mistos humano-IA
- [ ] **Distributed Training**: Treinamento distribuído em múltiplas GPUs
- [ ] **Communication Learning**: Aprender protocolos de comunicação
- [ ] **Transfer Learning**: Transferir conhecimento entre configurações

### Melhorias Planejadas
- [ ] **Estado Mais Rico**: Incluir mais contexto histórico
- [ ] **Recompensas Adaptativas**: Sistema de recompensas que evolui
- [ ] **Análise de Teoria dos Jogos**: Equilíbrios de Nash cooperativos
- [ ] **Visualização Avançada**: Dashboard interativo de treinamento
- [ ] **API REST**: Interface web para jogos remotos
- [ ] **Mobile App**: Aplicativo para jogar contra IA

## 🤝 Como Usar (Backend + IA)

### Exemplo Básico (Backend)

```python
from src import create_game, GiveHintAction, PlayCardAction, Color, HintType

# Criar jogo com 3 jogadores
game = create_game(3, ["Alice", "Bob", "Carol"])

# Alice dá dica de cor vermelha para Bob
hint_action = GiveHintAction(
    game=game,
    target_player_id=1,  # Bob
    hint_type=HintType.COLOR,
    hint_value=Color.RED
)
result = hint_action.execute()

# Bob joga primeira carta
play_action = PlayCardAction(
    game=game,
    player_id=1,  # Bob
    card_position=0
)
result = play_action.execute()
```

### Exemplo de IA

```python
from ai.environment.hanabi_env import HanabiEnvironment
from ai.agents.dqn_agent import DQNAgent

# Criar ambiente e agentes
env = HanabiEnvironment(num_players=2)
agents = [
    DQNAgent(state_size=128, action_size=20, agent_id=0),
    DQNAgent(state_size=128, action_size=20, agent_id=1)
]

# Jogo com IA
state = env.reset()
done = False

while not done:
    current_agent = agents[env.current_player_perspective]
    action = current_agent.act(state)
    state, reward, done, info = env.step(action)
    
    if done:
        print(f"Jogo finalizado! Score: {env.game.game_state.score}/25")
```

## 🧪 Testes

### Executar Testes
```bash
# Testes básicos do backend
python -m pytest tests/

# Teste rápido de todos os componentes (backend + IA)
python test_ai_quick.py

# Demonstração completa
python demo_ai.py
```

### Estrutura de Testes
```
tests/
├── test_models.py       # Testes dos modelos
├── test_services.py     # Testes dos serviços
├── test_actions.py      # Testes das ações
├── test_game_engine.py  # Testes do motor do jogo
├── test_ai_env.py       # Testes do ambiente de IA
├── test_dqn_agent.py    # Testes do agente DQN
└── test_trainer.py      # Testes do sistema de treinamento
```

## 📋 Dependências

### Dependências Core
```
# Backend do jogo
python>=3.8

# IA e Machine Learning  
torch>=1.12.0
numpy>=1.21.0
gym>=0.21.0  # Nota: migrar para gymnasium no futuro

# Análise e visualização
matplotlib>=3.5.0
pandas>=1.4.0
scikit-learn>=1.1.0

# Logging e monitoramento
tensorboard>=2.8.0
wandb>=0.12.0  # Opcional para tracking avançado
```

### Instalação
```bash
# Instalar dependências
pip install -r requirements.txt

# Ou instalação específica para IA
pip install torch numpy gym matplotlib pandas scikit-learn
```

## 📚 Referências e Inspirações

### Artigos Científicos
- **"Hanabi: A New Challenge for Multi-Agent Reinforcement Learning"** (DeepMind, 2019)
- **"Playing Atari with Deep Reinforcement Learning"** (Mnih et al., 2013)
- **"Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments"** (Lowe et al., 2017)

### Implementações de Referência
- **Hanabi Learning Environment** (DeepMind): Base para ambiente
- **OpenAI Gym**: Interface padrão para RL
- **PyTorch**: Framework de deep learning

### Estratégias de Hanabi
- **Rainbow**: Agente DQN com múltiplas melhorias
- **MARL**: Multi-Agent Reinforcement Learning approaches
- **Theory of Mind**: Modelagem de outros agentes

## 🏆 Contribuições

### Como Contribuir
1. **Fork** o repositório
2. **Crie** uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. **Push** para a branch (`git push origin feature/AmazingFeature`)
5. **Abra** um Pull Request

### Áreas de Contribuição
- [ ] Implementação de novos algoritmos de RL
- [ ] Melhoria na representação de estado
- [ ] Estratégias baseline mais sofisticadas
- [ ] Interface gráfica para visualização
- [ ] Testes mais abrangentes
- [ ] Documentação e tutoriais

## 📄 Licença

Este projeto está licenciado sob a **MIT License** - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 👨‍💻 Autores

- **Desenvolvedor Principal** - Implementação inicial do backend e sistema de IA
- **Comunidade** - Contribuições futuras bem-vindas!

## 🙏 Agradecimentos

- **DeepMind** pelo ambiente Hanabi Learning Environment
- **OpenAI** pela interface Gym
- **PyTorch Team** pelo framework de deep learning
- **Comunidade Hanabi** pelas estratégias e insights

---

*"Hanabi é um jogo sobre cooperação e comunicação limitada - perfeito para testar IA multi-agente!"* 🎆

# Ver estado do jogo para jogador 0
state = game.get_visible_game_state(0)
print(f"Pontuação atual: {state['score']}")
print(f"Fichas de dica: {state['hint_tokens']}")

# Dar uma dica (se for o turno do jogador 0)
if game.game_state.current_player == 0:
    hint_action = GiveHintAction(0, 1, HintType.COLOR, Color.BLUE)
    if hint_action.is_valid(game):
        result = game.execute_action(hint_action)

# Jogar uma carta
if game.game_state.current_player == 0:
    play_action = PlayCardAction(0, 0)  # Jogar primeira carta
    if play_action.is_valid(game):
        result = game.execute_action(play_action)
```

### Usando os Microsserviços Isoladamente

```python
# Usar apenas o serviço de baralho
from src.services import DeckService

deck = DeckService()
cards = deck.draw_multiple_cards(5)
print(f"Cartas restantes: {deck.cards_remaining()}")

# Usar apenas o serviço de jogadores
from src.services import PlayerService

player_service = PlayerService()
players = player_service.create_players(3, ["Ana", "Bruno", "Carlos"])
player_service.distribute_cards([cards[:2], cards[2:4], cards[4:]])

# Usar apenas o serviço de estado
from src.services import GameStateService

game_state = GameStateService(3)
game_state.start_game()
game_state.use_hint_token()
```

### Estrutura de Estado do Jogo

O método `get_visible_game_state(player_id)` retorna:

```python
{
    "player_id": int,                    # ID do jogador solicitante
    "current_player": int,               # Jogador da vez
    "other_players_hands": dict,         # Cartas dos outros jogadores
    "firework_piles": dict,              # Estado das pilhas de fogo
    "discard_pile": list,                # Cartas descartadas
    "hint_tokens": int,                  # Fichas de dica restantes
    "error_tokens": int,                 # Fichas de erro restantes
    "deck_size": int,                    # Cartas no baralho
    "score": int,                        # Pontuação atual
    "is_game_over": bool,                # Status do jogo
    "hints_received": list               # Histórico de dicas recebidas
}
```

## 🔧 Instalação e Configuração

### Requisitos

- Python 3.8+
- Apenas bibliotecas padrão (typing, enum, dataclasses, abc, random)

### Instalação

```bash
# Clone o repositório
git clone <seu-repositorio>
cd hanabi

# (Opcional) Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# (Opcional) Instalar dependências de desenvolvimento
pip install -r requirements.txt

# Executar exemplo básico
python example_usage.py
```

## 🧪 Exemplos de Uso Avançado

### Criando uma Partida Completa

```python
from src import create_game, PlayCardAction, DiscardCardAction

# Criar jogo
game = create_game(num_players=4, player_names=["Ana", "Bruno", "Carlos", "Diana"])

# Loop principal do jogo
while not game.game_state.is_game_over:
    current_player_id = game.game_state.current_player
    
    # Obter ações possíveis
    possible_actions = game.get_possible_actions(current_player_id)
    print(f"Jogador {current_player_id} pode fazer: {possible_actions[:5]}...")
    
    # Estratégia simples: sempre descartar se não há fichas de dica máximas
    try:
        if game.game_state.hint_tokens < game.game_state.max_hint_tokens:
            action = DiscardCardAction(current_player_id, 0)
        else:
            action = PlayCardAction(current_player_id, 0)
        
        if action.is_valid(game):
            result = game.execute_action(action)
            print(f"Ação executada: {result.get('message', 'N/A')}")
        
    except Exception as e:
        print(f"Erro: {e}")
        break

# Resumo final
summary = game.get_game_summary()
print(f"Pontuação final: {summary['final_score']}/{summary['max_possible_score']}")
```
```

### Tratamento de Exceções

```python
from src import create_game, PlayCardAction
from src.exceptions import InvalidActionException, GameOverException

try:
    game = create_game(3)
    
    # Tentar jogar uma carta
    action = PlayCardAction(0, 0)
    result = game.execute_action(action)
    
except InvalidActionException as e:
    print(f"Ação inválida: {e}")
    
except GameOverException as e:
    print(f"Jogo terminou: {e}")
    summary = game.get_game_summary()
    print(f"Pontuação final: {summary['final_score']}")
```

## 🔮 Extensões Futuras

A **arquitetura de microsserviços** permite fácil extensão para:

- **Variantes do Hanabi**: Multicolor, cartas especiais
- **IA Players**: Implementar diferentes estratégias como novos serviços
- **Interface Gráfica**: Frontend conectado via API REST
- **Multiplayer Online**: Cada serviço pode ser distribuído
- **Análise Estatística**: Serviço de analytics separado
- **Cache e Persistência**: Serviços de dados independentes
- **Balanceamento de Carga**: Múltiplas instâncias por serviço

## 📚 Documentação dos Serviços

### DeckService
Microsserviço responsável pelo baralho. Inicialização automática das 50 cartas, embaralhamento, e métodos para compra com validação.

### PlayerService
Microsserviço de jogadores. Criação, configuração, distribuição de cartas e gerenciamento de dicas com isolamento completo.

### GameStateService
Microsserviço de estado. Controla turnos, pontuação, fichas e condições de fim de jogo de forma independente.

### GameEngine
Orquestrador principal que coordena todos os microsserviços. Fornece interface unificada mantendo separação de responsabilidades.

## 🤝 Contribuição

O código segue:
- **PEP 8**: Formatação de código Python
- **Type Hints**: Tipagem estática para melhor documentação
- **Docstrings**: Documentação completa de classes e métodos
- **Exception Handling**: Exceções customizadas para diferentes cenários

## 📄 Licença

Este projeto é fornecido como exemplo educacional. Sinta-se livre para usar e modificar conforme necessário.
