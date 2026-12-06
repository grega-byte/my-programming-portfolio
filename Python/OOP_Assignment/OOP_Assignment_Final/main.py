from pathlib import Path
from cards import Deck
from config_loader import load_configuration
from exceptions import QuitGame
from go_fish import GoFishGame
from players import PlayerFactory, Team
from simulator import TrumpSimulator
from switch_game import SwitchGame
from trump_game import TrumpGame


def get_number(prompt, minimum, maximum=None, default_value=None):
    while True:
        if default_value is None:
            value = input(prompt).strip()
        else:
            value = input(f"{prompt} [{default_value}]: ").strip()
            if value == "":
                value = str(default_value)
        try:
            number = int(value)
        except ValueError:
            print("Please enter a whole number.")
            continue
        if number < minimum:
            print(f"Please enter a number of at least {minimum}.")
        elif maximum is not None and number > maximum:
            print(f"Please enter a number no greater than {maximum}.")
        else:
            return number


def get_player_name(number, configured_players):
    default_name = f"Player {number}"
    if number <= len(configured_players):
        default_name = configured_players[number - 1]["name"]
    name = input(f"Name for Player {number} [{default_name}]: ").strip()
    if name == "":
        return default_name
    return name


def get_player_type(game_name, configured_player):
    default_type = configured_player.get("type", "Human")
    if game_name == "Switch":
        default_type = "Human"
    default_choice = "H" if default_type == "Human" else "C"
    while True:
        player_type = input(f"Human or Computer (H/C) [{default_choice}]: ").strip().lower()
        if player_type == "":
            player_type = default_choice.lower()
        if player_type in ["h", "human"]:
            return "Human"
        if player_type in ["c", "computer"]:
            if game_name == "Switch":
                print("Switch currently supports human players only.")
                continue
            return "Computer"
        print("Please enter H for Human or C for Computer.")


def get_strategy(game_name, player_type, configured_player):
    if player_type == "Human":
        return "Human"

    if game_name == "Go Fish":
        available_strategies = ["Random", "Greedy", "Tactical"]
    else:
        available_strategies = ["Random", "Greedy", "Tactical"]

    default_strategy = configured_player.get("strategy", available_strategies[0])
    if default_strategy not in available_strategies:
        default_strategy = available_strategies[0]
    print("Choose a computer strategy:")
    for number in range(len(available_strategies)):
        print(f"{number + 1}. {available_strategies[number]}")
    prompt = f"Strategy number [{available_strategies.index(default_strategy) + 1}]: "
    while True:
        choice = input(prompt).strip()
        if choice == "":
            return default_strategy
        if choice.isdigit():
            choice_number = int(choice)
            if 1 <= choice_number <= len(available_strategies):
                return available_strategies[choice_number - 1]
        print("Please choose one of the listed strategy numbers.")


def create_players(game_name, configuration):
    if game_name == "Trump":
        player_count = 4
        print("Trump uses exactly four players.")
    elif game_name == "Go Fish":
        default_count = configuration["default_player_counts"][game_name]
        player_count = get_number("How many players (2-6)?", 2, 6, default_count)
    else:
        default_count = configuration["default_player_counts"][game_name]
        deck = configuration["deck"]
        include_joker = deck.get("include_joker", False)
        number_of_decks = deck.get("number_of_decks", 1)
        deck_size = (len(deck["suits"]) * len(deck["ranks"]) + int(include_joker)) * number_of_decks
        maximum_players = (deck_size - 1) // 7
        player_count = get_number(f"How many players (2-{maximum_players})?", 2, maximum_players, default_count)

    players = []
    player_factory = PlayerFactory()
    configured_players = configuration["players"]
    for number in range(1, player_count + 1):
        configured_player = {}
        if number <= len(configured_players):
            configured_player = configured_players[number - 1]
        name = get_player_name(number, configured_players)
        player_type = get_player_type(game_name, configured_player)
        strategy = get_strategy(game_name, player_type, configured_player)
        players.append(player_factory.create_player(name, player_type, strategy))
    return players


def play_game(game_name, configuration):
    players = create_players(game_name, configuration)
    deck_configuration = configuration["deck"]

    if game_name == "Switch":
        game = SwitchGame(players)
        game.play(Deck(deck_configuration))
    elif game_name == "Go Fish":
        game = GoFishGame(players, deck_configuration)
        game.play()
    else:
        team1 = Team("Team 1")
        team2 = Team("Team 2")
        team1.add_player(players[0])
        team2.add_player(players[1])
        team1.add_player(players[2])
        team2.add_player(players[3])
        game = TrumpGame(players, team1, team2, deck_configuration)
        game.play()


def run_simulation(configuration):
    number_of_games = get_number("Number of games to simulate: ", 1)
    strategies = []
    available_strategies = ["Random", "Greedy", "Tactical"]
    for player_number in range(1, 5):
        print(f"Strategy for Player {player_number}:")
        for number in range(len(available_strategies)):
            print(f"{number + 1}. {available_strategies[number]}")
        choice = get_number("Choose a strategy: ", 1, len(available_strategies))
        strategies.append(available_strategies[choice - 1])
    simulator = TrumpSimulator(number_of_games, strategies, configuration["deck"])
    simulator.run_simulation()


def read_game_rules():
    rules_files = {
        "1": ("Switch", "switch_rules.txt"),
        "2": ("Go Fish", "go_fish_rules.txt"),
        "3": ("Trump", "trump_rules.txt")
    }

    while True:
        print("\n===================================")
        print("             GAME RULES")
        print("===================================")
        print("1. Switch Rules")
        print("2. Go Fish Rules")
        print("3. Trump Rules")
        print("4. Return to Main Menu")
        choice = input("Choose an option: ").strip()

        if choice == "4":
            return
        if choice not in rules_files:
            print("Invalid rules menu choice. Please choose 1, 2, 3 or 4.")
            continue

        game_name, file_name = rules_files[choice]
        rules_path = Path(__file__).resolve().parent / "rules" / file_name
        try:
            with open(rules_path, "r", encoding="utf-8") as rules_file:
                print("\n" + rules_file.read())
        except OSError:
            print(f"Sorry, the {game_name} rules file could not be opened.")
        input("Press ENTER to return to the rules menu.")


def main():
    try:
        configuration = load_configuration()
    except ValueError as error:
        print(f"Could not load game configuration: {error}")
        return

    while True:
        print("\n===================================")
        print("          CARD GAME ENGINE")
        print("===================================")
        print("1. Play Switch")
        print("2. Play Go Fish")
        print("3. Play Trump")
        print("4. Run Trump Simulations")
        print("5. Read Game Rules")
        print("6. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "6":
            print("Goodbye.")
            return
        if choice == "5":
            read_game_rules()
        elif choice in ["1", "2", "3"]:
            game_name = {"1": "Switch", "2": "Go Fish", "3": "Trump"}[choice]
            if game_name not in configuration["games"]:
                print(f"{game_name} is not enabled in game_config.json.")
                continue
            try:
                play_game(game_name, configuration)
            except QuitGame:
                print("Returning to the main menu.")
                continue
            input("Press Enter to return to the main menu.")
        elif choice == "4":
            run_simulation(configuration)
            input("Press Enter to return to the main menu.")
        else:
            print("Invalid menu choice. Please choose 1, 2, 3, 4, 5 or 6.")


if __name__ == "__main__":
    main()
