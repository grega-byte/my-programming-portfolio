import json
from pathlib import Path


CONFIG_PATH = Path(__file__).with_name("game_config.json")
GAME_NAMES = ["Switch", "Go Fish", "Trump"]
TRUMP_STRATEGIES = ["Random", "Greedy", "Tactical"]
GO_FISH_STRATEGIES = ["Random", "Greedy", "Tactical"]


def load_configuration(path=CONFIG_PATH):
    try:
        with open(path, "r", encoding="utf-8") as configuration_file:
            configuration = json.load(configuration_file)
    except FileNotFoundError as error:
        raise ValueError(f"Configuration file was not found: {path}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Configuration file contains invalid JSON: {error}") from error

    if not isinstance(configuration, dict):
        raise ValueError("The configuration must contain a JSON object.")

    games = configuration.get("games")
    if not isinstance(games, list) or not games:
        raise ValueError("Configuration 'games' must be a non-empty list.")
    for game_name in games:
        if game_name not in GAME_NAMES:
            raise ValueError(f"Unsupported game name in configuration: {game_name}")
    if len(set(games)) != len(games):
        raise ValueError("Configuration 'games' must not contain duplicates.")

    deck = configuration.get("deck")
    if not isinstance(deck, dict):
        raise ValueError("Configuration 'deck' must be an object.")
    suits = deck.get("suits")
    ranks = deck.get("ranks")
    if not isinstance(suits, list) or not suits or not all(isinstance(item, str) and item.strip() for item in suits):
        raise ValueError("Deck suits must be a non-empty list of names.")
    if not isinstance(ranks, list) or not ranks or not all(isinstance(item, str) and item.strip() for item in ranks):
        raise ValueError("Deck ranks must be a non-empty list of names.")
    if len(set(suits)) != len(suits) or len(set(ranks)) != len(ranks):
        raise ValueError("Deck suits and ranks must not contain duplicates.")
    if not isinstance(deck.get("include_joker", False), bool):
        raise ValueError("Deck include_joker must be true or false.")
    number_of_decks = deck.get("number_of_decks", 1)
    if not isinstance(number_of_decks, int) or isinstance(number_of_decks, bool) or number_of_decks < 1:
        raise ValueError("Deck number_of_decks must be a positive whole number.")
    players = configuration.get("players")
    if not isinstance(players, list):
        raise ValueError("Configuration 'players' must be a list.")
    for player in players:
        if not isinstance(player, dict) or not isinstance(player.get("name"), str) or not player["name"].strip():
            raise ValueError("Each configured player needs a non-empty name.")
        if player.get("type") not in ["Human", "Computer"]:
            raise ValueError("Each configured player type must be Human or Computer.")
        strategy = player.get("strategy")
        if strategy not in GO_FISH_STRATEGIES + ["Human"]:
            raise ValueError(f"Unsupported configured player strategy: {strategy}")
        if player["type"] == "Human" and strategy != "Human":
            raise ValueError("Human players must use the Human strategy.")
        if player["type"] == "Computer" and strategy == "Human":
            raise ValueError("Computer players must use a computer strategy.")

    counts = configuration.get("default_player_counts")
    if not isinstance(counts, dict):
        raise ValueError("Configuration 'default_player_counts' must be an object.")
    for game_name in GAME_NAMES:
        count = counts.get(game_name)
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            raise ValueError(f"Default player count for {game_name} must be a positive whole number.")
        if game_name in games and game_name == "Go Fish" and not 2 <= count <= 6:
            raise ValueError("The default Go Fish player count must be between 2 and 6.")
        if game_name in games and game_name == "Trump" and count != 4:
            raise ValueError("Trump must have exactly four players.")
        if game_name in games and game_name == "Switch":
            deck_size = (len(suits) * len(ranks) + int(deck.get("include_joker", False))) * number_of_decks
            maximum_switch_players = (deck_size - 1) // 7
            if count < 2 or count > maximum_switch_players:
                raise ValueError("The default Switch player count is too large for the configured deck.")

    configured_deck_size = (len(suits) * len(ranks) + int(deck.get("include_joker", False))) * number_of_decks
    if "Go Fish" in games:
        go_fish_player_count = counts["Go Fish"]
        cards_per_player = 7
        if go_fish_player_count > 3:
            cards_per_player = 5
        if configured_deck_size < go_fish_player_count * cards_per_player:
            raise ValueError("The configured deck is too small for the default Go Fish starting hands.")

    if "Trump" in games and configured_deck_size - int(deck.get("include_joker", False)) * number_of_decks < 52:
        raise ValueError("Trump needs at least 52 non-joker cards to deal four hands of 13.")

    return configuration
