import os
import random
from cards import Deck
from base_game import BaseGame
from exceptions import InvalidMoveError, InvalidPlayerError
from players import confirm_quit

class GoFishGame(BaseGame):

   def __init__(self, players, deck_configuration=None):
      super().__init__(players)
      if len(players) < 2 or len(players) > 6:
         raise InvalidPlayerError("Go Fish requires 2 to 6 players.")

      self.deck_configuration = deck_configuration
      self.deck = Deck(deck_configuration)
      self.books = {}
      self.memory = {}
      self.progress_made = False
      self.game_log = []
      self.target_books = 13
      self.reset_game_state()

   def reset_game_state(self):
      self.current_player_index = 0
      self.books = {}
      self.memory = {}
      self.progress_made = False
      self.game_log = []
      for player in self.players:
         self.books[player] = 0
         self.memory[player] = {}
         for other_player in self.players:
            if other_player != player:
               self.memory[player][other_player] = set()

   def deal_cards(self):
      self.reset_game_state()
      self.deck = Deck(self.deck_configuration)
      self.deck.create_standard_deck()
      self.deck.shuffle()
      suit_count = len(self.deck.configuration.get('suits', ['Hearts', 'Diamonds', 'Clubs', 'Spades']))
      rank_count = len(self.deck.configuration.get('ranks', ['Ace', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'Jack', 'Queen', 'King']))
      deck_count = self.deck.configuration.get('number_of_decks', 1)
      self.target_books = (suit_count * rank_count * deck_count) // 4

      for player in self.players:
         player.hand = []

      if len(self.players) <= 3:
         cards_per_player = 7
      else:
         cards_per_player = 5
      if len(self.deck) < cards_per_player * len(self.players):
         raise InvalidMoveError("The configured deck is too small to deal the Go Fish starting hands.")

      for i in range(cards_per_player):
         for player in self.players:
            card = self.deck.deal(1)[0]
            player.add_card(card)

      for player in self.players:
         self.check_for_books(player)

     
   def ask_for_rank(self, asking_player, other_player, rank):

      if asking_player == other_player:
         raise InvalidMoveError("You cannot ask yourself for cards.")

      if asking_player not in self.players or other_player not in self.players:
         raise InvalidPlayerError("Both players must be part of this Go Fish game.")

      if rank not in [card.rank for card in asking_player.hand]:
         raise InvalidMoveError("You must have at least one card of that rank.")

      self.game_log.append(f"{asking_player.name} asked {other_player.name} for {rank}s.")

      matching_cards = []

      for card in other_player.hand:
         if card.rank == rank:
            matching_cards.append(card)

      if len(matching_cards) > 0:

         for card in matching_cards:
            other_player.remove_card(card)
            asking_player.add_card(card)

         self.memory[asking_player][other_player].discard(rank)
         self.progress_made = True

         print(f"{other_player.name} gives {len(matching_cards)} {rank}(s) to {asking_player.name}.")

         self.check_for_books(asking_player)

         return True

      
      else:
         print(f"{other_player.name} says Go Fish!")
         self.game_log.append(f"{other_player.name} said Go Fish!")

         if asking_player.strategy != "Human":
            print(f"{asking_player.name} must Go Fish and draw a card.")

         self.memory[asking_player][other_player].add(rank)

         drawn_card = self.draw_card(asking_player)

         if drawn_card is not None and drawn_card.rank == rank:
            print(f"{asking_player.name} drew the rank they asked for!")
            return True
         else:
            return False


   
   def check_for_books(self, player):

      ranks = []

      for card in player.hand:
         if card.rank not in ranks:
            ranks.append(card.rank)

      for rank in ranks:

         matching_cards = []

         for card in player.hand:
            if card.rank == rank:
               matching_cards.append(card)

         while len(matching_cards) >= 4:

            for card in matching_cards[:4]:
               player.remove_card(card)

            self.books[player] += 1
            self.game_log.append(f"{player.name} collected a book of {rank}s!")

            print(f"{player.name} collected a book of {rank}s!")
            matching_cards = matching_cards[4:]

   
   
   def draw_card(self, player):

      if len(self.deck) > 0:

         card = self.deck.deal(1)[0]
         player.add_card(card)

         self.game_log.append(f"{player.name} drew a card.")

         self.progress_made = True

         print(f"{player.name} draws a card.")

         self.check_for_books(player)

         return card

      else:
         print("The deck is empty.")
         return None


   def next_turn(self):

      self.current_player_index += 1

      if self.current_player_index >= len(self.players):
         self.current_player_index = 0

      return self.get_current_player()

   
   def get_player_choice(self, prompt, maximum):

      while True:

         choice = input(prompt).strip()

         if choice.lower() == "q":
            confirm_quit()
            continue

         if choice.isdigit():

            choice = int(choice)

            if choice >= 1 and choice <= maximum:
               return choice

         print("Invalid choice. Please try again.")


   def clear_screen(self):
      os.system("cls" if os.name == "nt" else "clear")
     
   
   
   def play_turn(self):

      asking_player = self.get_current_player()

      human_count = 0

      for player in self.players:
         if player.strategy == "Human":
            human_count += 1

      if asking_player.strategy == "Human" and human_count > 1:

         self.clear_screen()

         print("================================")
         print("          GO FISH")
         print("================================")

         print(f"\nPass the computer to {asking_player.name}.")
         input("Press Enter when ready...")

      self.clear_screen()
      self.display_scoreboard()
      print(f"\n{asking_player.name}'s turn")

      other_players = []

      for player in self.players:
         if player != asking_player and len(player.hand) > 0:
            other_players.append(player)

      if len(other_players) == 0:
         self.next_turn()
         return

      if asking_player.strategy == "Human":

         print("\nYour hand:", asking_player.hand)

         print("\nChoose a player to ask:")

         for i in range(len(other_players)):
            print(i + 1, other_players[i].name)

         choice = self.get_player_choice("Enter player number (or Q to quit): ", len(other_players))

         other_player = other_players[choice - 1]

         print("\nYour cards:")

         ranks = []

         for card in asking_player.hand:
            if card.rank not in ranks:
               ranks.append(card.rank)

         for i in range(len(ranks)):
            print(i + 1, ranks[i])

         rank_choice = self.get_player_choice("Enter rank to ask for (or Q to quit): ", len(ranks))

         rank = ranks[rank_choice - 1]

      else:

         print(f"{asking_player.name} (Computer - {asking_player.strategy}) is thinking...")

         other_player, rank = self.choose_computer_move(asking_player)

         if other_player is None:
            self.next_turn()
            return

         print(f"{asking_player.name} asks {other_player.name} for {rank}s.")

      received_cards = self.ask_for_rank(asking_player, other_player, rank)

      if received_cards == False:
         self.next_turn()
      elif asking_player.strategy != "Human":
         print(f"{asking_player.name} gets another turn.")

      if asking_player.strategy != "Human":
         input("Press ENTER to continue.")

   
   
   
   def choose_computer_move(self, player):

      other_players = []

      for other_player in self.players:
         if other_player != player and len(other_player.hand) > 0:
            other_players.append(other_player)

      ranks = []

      for card in player.hand:
         if card.rank not in ranks:
            ranks.append(card.rank)

      if len(other_players) == 0 or len(ranks) == 0:
         return None, None

      if player.strategy == "Random":

         other_player = random.choice(other_players)
         rank = random.choice(ranks)

      elif player.strategy == "Greedy":

         rank_counts = {}

         for card in player.hand:
            if card.rank not in rank_counts:
               rank_counts[card.rank] = 0

            rank_counts[card.rank] += 1

         rank = max(rank_counts, key=rank_counts.get)
         other_player = random.choice(other_players)

      elif player.strategy == "Tactical":

         other_player = None
         rank = None

         for possible_rank in ranks:
            for possible_player in other_players:

               if possible_rank not in self.memory[player][possible_player]:
                  other_player = possible_player
                  rank = possible_rank
                  break

            if other_player is not None:
               break

         if other_player is None:

            rank_counts = {}

            for card in player.hand:
               if card.rank not in rank_counts:
                  rank_counts[card.rank] = 0

               rank_counts[card.rank] += 1

            rank = max(rank_counts, key=rank_counts.get)
            other_player = random.choice(other_players)

      else:
         raise InvalidPlayerError(f"Unknown Go Fish strategy: {player.strategy}")

      return other_player, rank



      
   def play(self):

      self.deal_cards()
      turns_without_progress = 0

      print("\nWELCOME TO GO FISH!")

      while True:

         self.progress_made = False

         total_books = 0

         for player in self.players:
            total_books += self.books[player]

         if total_books == self.target_books:
            break

         current_player = self.get_current_player()

         self.check_empty_hand(current_player)

         if len(current_player.hand) > 0:
            self.play_turn()
         else:
            self.next_turn()

         if self.progress_made:
            turns_without_progress = 0
         else:
            turns_without_progress += 1

         if len(self.deck.cards) == 0 and turns_without_progress >= len(self.players):
            print("No more possible moves. The game has ended.")
            break

      self.display_results()


   
   def display_results(self):

      print("\n================================")
      print("          GAME RESULTS")
      print("================================")

      highest_score = 0
      winners = []

      for player in self.players:

         print(f"{player.name}: {self.books[player]} books")

         if self.books[player] > highest_score:
            highest_score = self.books[player]
            winners = [player]

         elif self.books[player] == highest_score:
            winners.append(player)

      if len(winners) == 1:
         print(f"\n{winners[0].name} wins!")

      else:
         print("\nIt's a draw!")

   
   def check_empty_hand(self, player):

      if len(player.hand) == 0:

         if len(self.deck.cards) > 0:
            print(f"\n{player.name} has no cards left.")
            print("They must draw a new card.")

            self.draw_card(player)

         else:
            print(f"\n{player.name} has no cards and the deck is empty.")

   
   def display_scoreboard(self):
      print("================================")
      print("             GO FISH")
      print("================================")

      print("\nBOOKS COLLECTED")
      print("--------------------")
      for player in self.players:
         print(f"{player.name}: {self.books[player]} books")

      print("\nPLAYERS")
      print("--------------------")
      for player in self.players:
         print(f"{player.name}: {len(player.hand)} cards")

      print("\nRECENT ACTIVITY")
      print("--------------------")
      if len(self.game_log) == 0:
         print("No activity yet.")
      else:
         for message in self.game_log[-5:]:
            print("-", message)
