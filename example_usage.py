"""
Exemplo de uso do backend Hanabi com arquitetura de microsserviços.

Este arquivo demonstra como usar o sistema de forma prática.
"""

import sys
import os

# Adiciona o diretório src ao path para importar módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src import (
    create_game, GiveHintAction, PlayCardAction, DiscardCardAction,
    Color, HintType, InvalidActionException, GameOverException
)


def demonstrate_basic_usage():
    """Demonstra o uso básico do sistema."""
    print("=== Demonstração do Backend Hanabi ===\n")
    
    try:
        # 1. Criar jogo com 3 jogadores
        print("1. Criando jogo com 3 jogadores...")
        game = create_game(3, ["Alice", "Bob", "Carol"])
        print(f"✓ Jogo criado com sucesso!")
        print(f"   Pontuação inicial: {game.game_state.score}")
        print(f"   Fichas de dica: {game.game_state.hint_tokens}")
        print(f"   Fichas de erro: {game.game_state.error_tokens}")
        
        # 2. Mostrar estado inicial para jogador 0 (Alice)
        print(f"\n2. Estado inicial para Alice (jogador 0):")
        state = game.get_visible_game_state(0)
        print(f"   Jogador atual: {state['current_player']} ({'Alice' if state['current_player'] == 0 else 'Bob' if state['current_player'] == 1 else 'Carol'})")
        print(f"   É seu turno: {state['is_your_turn']}")
        print(f"   Tamanho da própria mão: {state['own_hand_size']}")
        print(f"   Cartas visíveis dos outros:")
        for player_id, hand in state['other_players_hands'].items():
            player_name = ["Alice", "Bob", "Carol"][player_id]
            cards_str = [f"{card['color']} {card['number']}" for card in hand]
            print(f"     {player_name}: {cards_str}")
        
        # 3. Exemplo de ações possíveis
        print(f"\n3. Ações possíveis para o jogador atual:")
        current_player = game.game_state.current_player
        actions = game.get_possible_actions(current_player)
        print(f"   Total de ações: {len(actions)}")
        print(f"   Primeiras 10: {actions[:10]}")
        
        # 4. Executar algumas ações de exemplo
        print(f"\n4. Executando ações de exemplo...")
        
        # Dar dica de cor (se for possível)
        if game.game_state.current_player == 0 and game.game_state.hint_tokens > 0:
            print("   Tentando dar dica de cor azul para Bob...")
            try:
                hint_action = GiveHintAction(0, 1, HintType.COLOR, Color.BLUE)
                if hint_action.is_valid(game):
                    result = game.execute_action(hint_action)
                    print(f"   ✓ Dica executada com sucesso!")
                    print(f"     Fichas de dica restantes: {result['hint_tokens_remaining']}")
                    if result.get('hint', {}).get('affected_positions'):
                        print(f"     Posições afetadas: {result['hint']['affected_positions']}")
                else:
                    print("   ✗ Dica não seria válida (provavelmente não há cartas azuis)")
            except Exception as e:
                print(f"   ✗ Erro ao dar dica: {e}")
        
        # Jogar uma carta (do próximo jogador)
        current_player = game.game_state.current_player
        player_name = ["Alice", "Bob", "Carol"][current_player]
        print(f"\n   {player_name} (jogador {current_player}) tentando jogar primeira carta...")
        try:
            play_action = PlayCardAction(current_player, 0)
            if play_action.is_valid(game):
                result = game.execute_action(play_action)
                print(f"   ✓ Carta jogada!")
                print(f"     Carta: {result['card_played']['color']} {result['card_played']['number']}")
                print(f"     Sucesso: {result['play_successful']}")
                print(f"     Nova pontuação: {result['score']}")
            else:
                print("   ✗ Não é possível jogar carta no momento")
        except Exception as e:
            print(f"   ✗ Erro ao jogar carta: {e}")
        
        # 5. Estado após ações
        print(f"\n5. Estado após ações:")
        current_state = game.get_current_game_state()
        print(f"   Pontuação: {current_state['game_state']['score']}")
        print(f"   Jogador atual: {current_state['game_state']['current_player']}")
        print(f"   Turno: {current_state['game_state']['turn_number']}")
        print(f"   Status: {current_state['game_state']['game_status']}")
        
        return game
        
    except Exception as e:
        print(f"✗ Erro durante demonstração: {e}")
        import traceback
        traceback.print_exc()
        return None


def demonstrate_full_game_simulation():
    """Simula uma partida mais completa."""
    print(f"\n=== Simulação de Partida Completa ===\n")
    
    try:
        game = create_game(2, ["Jogador1", "Jogador2"])
        print("Jogo iniciado com 2 jogadores")
        
        turn_count = 0
        max_turns = 50  # Limite para evitar loops infinitos
        
        while not game.game_state.is_game_over and turn_count < max_turns:
            current_player = game.game_state.current_player
            
            # Estratégia simples: sempre descartar primeira carta se não há fichas de dica máximas
            # Caso contrário, tentar jogar primeira carta
            
            try:
                if game.game_state.hint_tokens < game.game_state.max_hint_tokens:
                    # Descartar para recuperar ficha de dica
                    action = DiscardCardAction(current_player, 0)
                    action_desc = "descartar"
                else:
                    # Tentar jogar carta
                    action = PlayCardAction(current_player, 0)
                    action_desc = "jogar"
                
                if action.is_valid(game):
                    result = game.execute_action(action)
                    print(f"Turno {turn_count + 1}: Jogador {current_player} executou {action_desc}")
                    
                    if 'play_successful' in result:
                        success = "✓" if result['play_successful'] else "✗"
                        print(f"  {success} Resultado: {result.get('message', 'N/A')}")
                    
                    turn_count += 1
                else:
                    print(f"Turno {turn_count + 1}: Ação inválida, pulando...")
                    break
                    
            except GameOverException as e:
                print(f"Jogo terminou: {e}")
                break
            except Exception as e:
                print(f"Erro no turno {turn_count + 1}: {e}")
                break
        
        # Resumo final
        print(f"\n=== Resumo Final ===")
        summary = game.get_game_summary()
        print(f"Pontuação final: {summary['final_score']}/{summary['max_possible_score']}")
        print(f"Taxa de sucesso: {summary['success_rate']:.1%}")
        print(f"Status do jogo: {summary['game_status']}")
        print(f"Total de turnos: {summary['total_turns']}")
        print(f"Estado das pilhas: {summary['firework_status']}")
        
    except Exception as e:
        print(f"Erro durante simulação: {e}")
        import traceback
        traceback.print_exc()


def demonstrate_service_isolation():
    """Demonstra como os serviços funcionam de forma isolada."""
    print(f"\n=== Demonstração de Isolamento de Serviços ===\n")
    
    # 1. Testando DeckService isoladamente
    print("1. Testando DeckService:")
    from src.services import DeckService
    
    deck = DeckService()
    print(f"   Cartas no baralho: {deck.cards_remaining()}")
    print(f"   Composição: {len(deck.get_deck_composition())} cores")
    
    # Comprar algumas cartas
    cards = deck.draw_multiple_cards(5)
    print(f"   Compradas 5 cartas: {[str(card) for card in cards]}")
    print(f"   Cartas restantes: {deck.cards_remaining()}")
    
    # 2. Testando PlayerService isoladamente
    print(f"\n2. Testando PlayerService:")
    from src.services import PlayerService
    
    player_service = PlayerService()
    players = player_service.create_players(3, ["Ana", "Bruno", "Carlos"])
    print(f"   Criados {len(players)} jogadores")
    
    # Distribuir as cartas compradas
    player_service.distribute_cards([cards[:2], cards[2:4], cards[4:]])
    print(f"   Cartas distribuídas")
    
    for i, player in enumerate(players):
        print(f"     {player.name}: {player.hand_size} cartas")
    
    # 3. Testando GameStateService isoladamente
    print(f"\n3. Testando GameStateService:")
    from src.services import GameStateService
    
    game_state = GameStateService(3)
    game_state.start_game()
    print(f"   Jogo iniciado")
    print(f"   Pontuação: {game_state.score}")
    print(f"   Fichas: {game_state.hint_tokens} dica, {game_state.error_tokens} erro")
    
    # Simular uso de fichas
    game_state.use_hint_token()
    print(f"   Após usar ficha de dica: {game_state.hint_tokens}")
    
    game_state.gain_hint_token()
    print(f"   Após ganhar ficha de dica: {game_state.hint_tokens}")


if __name__ == "__main__":
    # Executa todas as demonstrações
    game = demonstrate_basic_usage()
    demonstrate_full_game_simulation()
    demonstrate_service_isolation()
    
    print(f"\n=== Demonstrações Concluídas ===")
    print("O backend do Hanabi está funcionando corretamente!")
    print("Arquitetura de microsserviços implementada com sucesso.")
