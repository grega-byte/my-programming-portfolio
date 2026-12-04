

from cards import Card
from exceptions import InvalidCardError, InvalidMoveError, InvalidPlayerError, QuitGame


def confirm_quit():
   while True:
      confirmation = input("Are you sure you want to quit? (Y/N): ").strip().lower()
      if confirmation == "y":
         raise QuitGame()
      elif confirmation == "n":
         return
      else:
         print("Please enter Y or N.")


class Player:
   def __init__(self, name, team=None, strategy="Human", player_type=None):
      if not isinstance(name, str) or not name.strip():
         raise InvalidPlayerError("A player needs a non-empty name.")
      if strategy not in ["Human", "Random", "Greedy", "Tactical"]:
         raise InvalidPlayerError(f"Unknown player strategy: {strategy}")
      if player_type is None:
         if strategy == "Human":
            player_type = "Human"
         else:
            player_type = "Computer"
      if player_type not in ["Human", "Computer"]:
         raise InvalidPlayerError("Player type must be Human or Computer.")
      if player_type == "Human" and strategy != "Human":
         raise InvalidPlayerError("Human players must use the Human strategy.")
      if player_type == "Computer" and strategy == "Human":
         raise InvalidPlayerError("Computer players need a computer strategy.")
      self.name = name
      self.hand = []
      self.team = team
      self.strategy = strategy
      self.player_type = player_type

   def add_card(self,card):
      if not isinstance(card, Card):
         raise InvalidCardError("Only Card objects can be added to a player's hand.")
      self.hand.append(card) 

   def remove_card(self,card):
      if card not in self.hand:
         raise InvalidCardError("The player does not have that card.")
      self.hand.remove(card)

   def draw_card(self, deck, game):
      if len(deck) == 0:
         game.recycle_discard_pile(deck)
         if len(deck) == 0:
            print('There are no cards left to deal.')
            return False
      card = deck.deal(1)[0]   
      self.add_card(card)
      return True
   
   def draw_cards(self, deck, number, game):
      if not isinstance(number, int) or isinstance(number, bool) or number < 0:
         raise InvalidMoveError("The number of cards to draw must be zero or a positive whole number.")
      for i in range(number):
         if self.draw_card(deck, game) == False:
            break 

   def display_hand(self):
    for i, card in enumerate(self.hand, start=1):
        print(f"{i}. {card}")

   def select_card(self):
      self.display_hand()

      while True:
         choice = input("Enter the number of the card you want to select (or 0 to pick up a card, Q to quit): ").strip()

         if choice.lower() == "q":
            confirm_quit()
            continue

         try:
            choice = int(choice)
         except ValueError:
            print('Please enter a number, 0, or Q.')
            continue
         if choice == 0:
            return None
         
         elif choice >= 1 and choice <= len(self.hand):
               selected_card = self.hand[choice - 1]
               break
         else:
            print("Wrong card number. Please try again.")
               
      return selected_card


class Team:

   def __init__(self, name):
      self.name = name
      self.players = []
      self._score = 0

   def add_player(self, player):
      if not isinstance(player, Player):
         raise InvalidPlayerError("Only Player objects can join a team.")
      if player in self.players:
         raise InvalidPlayerError("That player is already on this team.")
      if player.team is not None and player.team is not self:
         raise InvalidPlayerError("A player cannot belong to two teams.")
      self.players.append(player)
      player.team = self

   def add_points(self, points):
      if not isinstance(points, int) or isinstance(points, bool) or points < 0:
         raise InvalidMoveError("Team points must be a non-negative whole number.")
      self._score += points

   @property
   def score(self):
      return self._score

   def get_player_names(self):
      player_names = []

      for player in self.players:
         player_names.append(player.name)

      return player_names
   def __str__(self):
      return self.name


class PlayerFactory:
   def create_player(self, name, player_type, strategy=None):
      if player_type == "Human":
         if strategy not in [None, "Human"]:
            raise InvalidPlayerError("Human players must use the Human strategy.")
         return Player(name, strategy="Human", player_type="Human")

      if player_type == "Computer":
         if strategy not in ["Random", "Greedy", "Tactical"]:
            raise InvalidPlayerError("Computer players need Random, Greedy or Tactical strategy.")
         return Player(name, strategy=strategy, player_type="Computer")

      raise InvalidPlayerError("Player type must be Human or Computer.")
