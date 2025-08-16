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
├── tests/               # Testes unitários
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
- **Strategy Pattern**: Classes de ação intercambiáveis
- **Service Layer Pattern**: Lógica de negócio isolada
- **Repository Pattern**: Gerenciamento de dados
- **Command Pattern**: Ações executáveis com validação

## 🚀 Como Usar

### Exemplo Básico

```python
from src import create_game, GiveHintAction, PlayCardAction, Color, HintType

# Criar jogo com 3 jogadores
game = create_game(3, ["Alice", "Bob", "Carol"])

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
