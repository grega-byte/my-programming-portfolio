import os
import random
from cards import Deck
from base_game import BaseGame
from exceptions import InvalidMoveError, InvalidPlayerError
from players import Team, confirm_quit
from strategies import RandomStrategy, GreedyStrategy, TacticalStrategy

class TrumpRules:

   def __init__(self, trump_suit=None, ranks=None):
      self.trump_suit = trump_suit
      self.ranks = ranks or ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'Jack', 'Queen', 'King', 'Ace']

   def set_trump_suit(self, suit):
      self.trump_suit = suit

   def get_card_value(self, card):

      card_values = {
         '2': 2,
         '3': 3,
         '4': 4,
         '5': 5,
         '6': 6,
         '7': 7,
         '8': 8,
         '9': 9,
         '10': 10,
         'Jack': 11,
         'Queen': 12,
         'King': 13,
         'Ace': 14
      }

      if card.rank in card_values:
         return card_values[card.rank]
      if card.rank in self.ranks:
         return self.ranks.index(card.rank) + 2
      raise ValueError(f"Unsupported card rank for Trump: {card.rank}")

   def get_card_strength(self, card, led_suit):

      if card.suit == self.trump_suit:
         return (2, self.get_card_value(card))

      elif card.suit == led_suit:
         return (1, self.get_card_value(card))

      else:
         return (0, self.get_card_value(card))

   def compare_cards(self, card1, card2, led_suit):

      strength1 = self.get_card_strength(card1, led_suit)
      strength2 = self.get_card_strength(card2, led_suit)

      if strength1 > strength2:
         return card1
      elif strength2 > strength1:
         return card2
      return None

   def get_valid_cards(self, player, led_suit):

      if led_suit is None:
         return player.hand[:]

      valid_cards = []

      for card in player.hand:
         if card.suit == led_suit:
               valid_cards.append(card)

      if len(valid_cards) == 0:
         return player.hand[:]

      return valid_cards


class TrumpGame(BaseGame):

   def __init__(self, players, team1, team2, deck_configuration=None):
      super().__init__(players)
      if not isinstance(team1, Team) or not isinstance(team2, Team) or team1 is team2:
         raise InvalidPlayerError("Trump needs two different Team objects.")
      self.team1 = team1
      self.team2 = team2
      self.deck_configuration = deck_configuration
      self.deck = Deck(deck_configuration)
      self.trump_suit = None
      self.tricks_played = 0
      self.trick_history = []
      ranks = None
      if deck_configuration is not None:
         ranks = deck_configuration.get('ranks')
      self.rules = TrumpRules(ranks=ranks)
      self.simulation_mode = False
      self.strategies = {
         "Random": RandomStrategy(),
         "Greedy": GreedyStrategy(),
         "Tactical": TacticalStrategy()
      }

   def deal_cards(self):

      self.deck = Deck(self.deck_configuration)
      self.deck.create_standard_deck(include_joker=False)
      if len(self.deck) < 52:
         raise InvalidMoveError("Trump needs at least 52 non-joker cards to deal a game.")
      self.deck.shuffle()

      self.team1._score = 0
      self.team2._score = 0

      for player in self.players:
         player.hand = []

      for i in range(13):
         for player in self.players:
            player.add_card(self.deck.deal(1)[0])

   def choose_trump_suit(self):

      suits = self.deck.configuration.get('suits', ['Hearts', 'Diamonds', 'Clubs', 'Spades'])

      self.trump_suit = random.choice(suits)
      self.rules.set_trump_suit(self.trump_suit)

      if not self.simulation_mode:
         print(f"\nThe trump suit is {self.trump_suit}!")

   def clear_screen(self):
      os.system("cls" if os.name == "nt" else "clear")

   def get_lowest_card(self, cards, led_suit):

      if not cards:
         raise InvalidMoveError("There are no cards available to compare.")

      lowest_card = cards[0]
      lowest_strength = self.rules.get_card_strength(lowest_card, led_suit)

      for card in cards[1:]:
         strength = self.rules.get_card_strength(card, led_suit)

         if strength < lowest_strength:
            lowest_card = card
            lowest_strength = strength

      return lowest_card

   def get_highest_card(self, cards, led_suit):

      if not cards:
         raise InvalidMoveError("There are no cards available to compare.")

      highest_card = cards[0]
      highest_strength = self.rules.get_card_strength(highest_card, led_suit)

      for card in cards[1:]:
         strength = self.rules.get_card_strength(card, led_suit)

         if strength > highest_strength:
            highest_card = card
            highest_strength = strength

      return highest_card

   def choose_strategy_card(self, player, valid_cards, trick, led_suit):
      if player.strategy not in self.strategies:
         raise InvalidPlayerError(f"Unknown Trump strategy: {player.strategy}")
      allowed_cards = self.rules.get_valid_cards(player, led_suit)
      for card in valid_cards:
         if card not in allowed_cards:
            raise InvalidMoveError("The strategy was given a card that does not follow suit.")
      selected_card = self.strategies[player.strategy].choose_card(
         player, valid_cards, trick, led_suit, self.rules
      )
      if selected_card not in valid_cards:
         raise InvalidMoveError("The strategy selected a card that is not valid.")
      return selected_card

   def simulate_game(self):

      self.simulation_mode = True

      self.play()

      return self.team1.score, self.team2.score

   def play_card(self, player, valid_cards, trick, led_suit):

      if not self.simulation_mode:
         self.display_trick_information(trick, led_suit)

      if player.strategy != "Human" or self.simulation_mode:

         if player.strategy != "Human" and not self.simulation_mode:
            print(f"{player.name} (Computer - {player.strategy}) is thinking...")

         selected_card = self.choose_strategy_card(player, valid_cards, trick, led_suit)

         player.remove_card(selected_card)

         if not self.simulation_mode:
            print(f"{player.name} ({player.strategy}) played {selected_card}.")
            if player.strategy != "Human":
               input("Press ENTER to continue.")
         
         return selected_card

      print(f"\n{player.name}'s turn")
      print("--------------------")
      player.display_hand()

      while True:

         raw_choice = input("Choose a card number (or Q to quit): ").strip()

         if raw_choice.lower() == "q":
            confirm_quit()
            continue

         try:
            choice = int(raw_choice)

         except ValueError:
            print("Please enter a number.")
            continue

         if choice >= 1 and choice <= len(player.hand):

            selected_card = player.hand[choice - 1]

            if selected_card in valid_cards:
               player.remove_card(selected_card)
               return selected_card

            else:
               print("You must follow suit if you have that suit.")

         else:
            print("Invalid card number.")

   def play_trick(self, leader_index):
      if not self.simulation_mode:
         self.clear_screen()

      trick = []
      led_suit = None
      if not self.simulation_mode:
         print(f"\nTRICK {self.tricks_played + 1}")
         print("====================")

      for i in range(len(self.players)):

         self.current_player_index = (
            leader_index + i
         ) % len(self.players)

         current_player = self.players[self.current_player_index]

         if not self.simulation_mode:
            if current_player.strategy == "Human":
               self.wait_for_player(current_player)
            else:
               self.clear_screen()
               self.display_scoreboard()

         valid_cards = self.rules.get_valid_cards(current_player, led_suit)

         selected_card = self.play_card(
            current_player, valid_cards, trick, led_suit
         )

         if led_suit is None:
            led_suit = selected_card.suit
            if not self.simulation_mode:
               print(f"\nThe led suit is {led_suit}.")

         trick.append((current_player, selected_card))

         
      self.trick_history.append(trick)

      return self.find_trick_winner(trick, led_suit)

   def find_trick_winner(self, trick, led_suit):

      winning_player = trick[0][0]
      winning_card = trick[0][1]

      for player, card in trick[1:]:

         stronger_card = self.rules.compare_cards(
            card, winning_card, led_suit
         )

         if stronger_card is card:
            winning_card = card
            winning_player = player

      winning_player.team.add_points(1)

      self.tricks_played += 1

      if not self.simulation_mode:
         print(f"\n{winning_player.name} wins the trick!")
         print(f"Team 1: {self.team1.score}")
         print(f"Team 2: {self.team2.score}")

         print("\nTRICK RESULT")
         print("--------------------")
         print(f"Winning card: {winning_card}")
         print(f"Winner: {winning_player.name}")
         print(f"Winning team: {winning_player.team.name}")

         print(f"\n{self.team1.name}: {self.team1.score}")
         print(f"{self.team2.name}: {self.team2.score}")

      return winning_player

   def display_trick_information(self, trick, led_suit):
      if self.trump_suit is None:
         print("\nCURRENT TRUMP: Not chosen yet")
      else:
         print(f"\nCURRENT TRUMP: {self.trump_suit.upper()}")
      if len(trick) == 0:
         print("LEADING CARD: Not played yet")
         print("LEADING SUIT: Not set")
      else:
         print(f"LEADING CARD: {trick[0][1]}")
         print(f"LEADING SUIT: {led_suit}")
      print(f"CARDS PLAYED: {len(trick)} of {len(self.players)}")

   def play(self):

      if len(self.players) != 4:
         raise InvalidPlayerError("Trump requires exactly four players.")

      for player in self.players:
         if player.team not in [self.team1, self.team2]:
            raise InvalidPlayerError("Every player must belong to one of the two teams.")
      if len(self.team1.players) != 2 or len(self.team2.players) != 2:
         raise InvalidPlayerError("Trump requires two players on each team.")

      self.current_player_index = 0
      self.tricks_played = 0
      self.trick_history = []

      self.deal_cards()
      self.choose_trump_suit()

      leader_index = self.current_player_index

      while self.tricks_played < 13:

         winning_player = self.play_trick(leader_index)

         leader_index = self.players.index(winning_player)

      self.display_results()

   def display_scoreboard(self):

      print("================================")
      print("           TRUMP GAME")
      print("================================")

      print(f"\nTrick: {self.tricks_played + 1} of 13")
      if self.trump_suit is None:
         print("CURRENT TRUMP: Not chosen yet")
      else:
         print(f"CURRENT TRUMP: {self.trump_suit.upper()}")

      print("\nTEAM SCORES")
      print("--------------------")
      print(f"{self.team1.name}: {self.team1.score}")
      print(f"{self.team2.name}: {self.team2.score}")

      print("\nPLAYERS")
      print("--------------------")

      for player in self.players:
         print(f"{player.name}: {len(player.hand)} cards")

   def wait_for_player(self, player):

      if self.simulation_mode:
         return

      os.system('cls' if os.name == 'nt' else 'clear')

      self.display_scoreboard()

      input(f"\nPass the laptop to {player.name} and press Enter.")

      os.system('cls' if os.name == 'nt' else 'clear')

   def display_results(self):

      if self.simulation_mode:
         return

      print("\n================================")
      print("          FINAL RESULTS")
      print("================================")

      print(f"{self.team1.name}: {self.team1.score} tricks")
      print(f"{self.team2.name}: {self.team2.score} tricks")

      if self.team1.score > self.team2.score:
         print("\nTEAM 1 WINS!")

      elif self.team2.score > self.team1.score:
         print("\nTEAM 2 WINS!")

      else:
         print("\nTHE GAME IS A DRAW!")
