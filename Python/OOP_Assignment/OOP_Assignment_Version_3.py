import random
import os

class Card:
   def __init__(self,rank,suit):
      self.suit = suit
      self.rank = rank
   def __str__(self):
      return f'{self.rank} of {self.suit}'

class Deck:

   def __init__(self):
      self.cards = []
      
   def create_standard_deck(self, include_joker = False):

      
      # ensures deck is empty before adding 52 to it
      self.cards = []
      

      suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
      ranks = ['Ace', '2', '3', '4', '5', '6', '7',
               '8', '9', '10', 'Jack', 'Queen', 'King']

      # creates deck 
      for suit in suits:
         for rank in ranks:
            self.cards.append(Card(rank,suit))

      # checks if joker is needed and adds it
      if include_joker:
            self.cards.append(Card("Joker", "None"))

   def shuffle(self):
      random.shuffle(self.cards)
   
   def deal(self,number):
      dealt = self.cards[0:number]
      del self.cards[0:number]
      return dealt
   
class Player:
   def __init__(self, name, team=None, strategy="Human"):
      self.name = name
      self.hand = []
      self.team = team
      self.strategy = strategy

   def add_card(self,card):
      self.hand.append(card) 

   def remove_card(self,card):
      self.hand.remove(card)

   def draw_card(self, deck, game):
      if len(deck.cards) == 0:
         game.recycle_discard_pile(deck)
         if len(deck.cards) == 0:
            print('There are no cards left to deal.')
            return False
      card = deck.deal(1)[0]   
      self.add_card(card)
      return True
   
   def draw_cards(self, deck, number, game):
      for i in range(number):
         if self.draw_card(deck, game) == False:
            break 

   def display_hand(self):
    for i, card in enumerate(self.hand, start=1):
        print(f"{i}. {card}")

   def select_card(self):
      self.display_hand()

      while True:

         try:
            
            choice = int(input("Enter the number of the card you want to select (or 0 to pick up a card): "))

         except ValueError:
               print('Please enter a number.')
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
      self.players.append(player)
      player.team = self

   def add_points(self, points):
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


class Game:
   
   def __init__(self, players):
      self.players = players
      self.current_player_index = 0
      self.direction = 1
      self.discard_pile = []
      self.pending_draw_cards = 0
      self.current_suit = None
      self.last_move = "The game has started!"

   def get_current_player(self):
      return self.players[self.current_player_index]

   
   
   def next_turn(self):
      self.current_player_index = (self.current_player_index + self.direction) % len(self.players)
      
   def jack_reverse(self):
      self.direction = self.direction * -1

   def skip_player(self):
      self.current_player_index = (self.current_player_index + (self.direction*2)) % len(self.players)

   def deal_cards_to_players(self,deck,number):
      for i in self.players:
         i.draw_cards(deck,number,self)

   def put_down_starting_card(self,deck):
      starting_card = deck.deal(1)[0]
      self.discard_pile.append(starting_card)
      self.current_suit = starting_card.suit

   def get_last_card_played(self):
      return self.discard_pile[-1]

   def can_put_down_card(self,card):

      if self.pending_draw_cards > 0:
         return card.rank == '2'

      top_card = self.get_last_card_played()

      if card.rank == 'Ace':
         return True

      if top_card.rank == card.rank or self.current_suit == card.suit:
         return True
      else:
         return False
   def put_down_card(self,card,deck):
   
      if self.can_put_down_card(card) == True:
         current_player = self.get_current_player()
         if card not in current_player.hand:
            print("You don't have that card!")
            return
         current_player.remove_card(card)
         winner = self.check_winner()

         if winner:
            print(f"{winner.name} wins!")
            return
         
         self.discard_pile.append(card)
         self.current_suit = card.suit
         phrases = ['Nice play!','Good choice!','A master at work..','You have played this before I see..']
         random.shuffle(phrases)
         self.last_move = f"{phrases[0]} {current_player.name} played {card}."
         if card.rank == 'Ace':
            print(f'\nYou have chosen the special card "Ace". Please choose what suit you want to change to:\n')
            suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
            for i, suit in enumerate(suits, start=1):
               print(f"{i}. {suit}")
            while True:
               try:
                  choice = int(input("Choose a suit (1-4): "))
                  if 1 <= choice <= 4:
                     self.current_suit = suits[choice - 1]
                     self.last_move += f" The active suit has changed to {self.current_suit}."
                     break
                  else:
                     print("Please choose a number between 1 and 4.")
               except ValueError:
                  print("Please enter a number.")



         if card.rank == 'Jack':
            self.jack_reverse()
            self.last_move += " Direction of play has been reversed!"
            self.next_turn()

         elif card.rank == '2':
            self.last_move += " Special card 2 has been played! The next player must stack another 2 or accept the draw penalty."
            self.add_draw_penalty(2)
            self.next_turn()
            self.resolve_draw_penalty(deck)
            
         elif card.rank == '7':
            self.skip_player()
            self.last_move += " The next player has been skipped!"

         elif card.rank == 'King' and card.suit == 'Hearts':
            self.last_move += " The next player has drawn 5 cards and missed their turn."
            self.next_turn()
            self.king_of_hearts_penalty(deck)
            

         else:
            self.next_turn()
      else:
         print("You cannot play that card. Try again.")

   # checks what penalty amount is due 

   def add_draw_penalty(self,number):
      self.pending_draw_cards+=number

   def accept_draw_penalty(self, deck):
      current_player = self.get_current_player()
      penalty = self.pending_draw_cards

      for i in range(penalty):
         current_player.draw_card(deck,self)

      self.last_move += f"\n{current_player.name} accepted the penalty and drew {penalty} cards."

      self.pending_draw_cards = 0
      self.next_turn()

   def has_draw_two(self):
      current_player = self.get_current_player()
      for i in current_player.hand:
         if i.rank == '2':
            return True
      return False
   
   def resolve_draw_penalty(self, deck):

      # current_player = self.get_current_player()

      if self.has_draw_two():

         
        choice = 0
        
        while choice != 1 and choice != 2:
            try:
               choice = int(input('Press 1 to play another 2 and pass the penalty on.\n'
                           'Press 2 to accept the penalty and draw your cards: '))

               if choice != 1 and choice != 2:
                     print("Invalid input. Please enter 1 or 2.")

            except ValueError:
               print("Invalid input. Please enter 1 or 2.")
         
        if choice == 2:
            self.accept_draw_penalty(deck)

        elif choice == 1:
            current_player = self.get_current_player()
            while True:

                  selected_card = current_player.select_card()

                  if selected_card is not None and selected_card.rank == '2':
                        current_player.remove_card(selected_card)
                        winner = self.check_winner()

                        if winner:
                           print(f"{winner.name} wins!")
                           return
                        
                        self.discard_pile.append(selected_card)
                        self.add_draw_penalty(2)
                        self.next_turn()
                        self.last_move += f" {current_player.name} stacked another 2. The draw penalty is now {self.pending_draw_cards + 2} cards."
                        self.resolve_draw_penalty(deck)
                        break
                  else:
                        print("You must select a 2 to stack the penalty.")

      else:
         self.accept_draw_penalty(deck)


   def king_of_hearts_penalty(self, deck):
      current_player = self.get_current_player()
      current_player.draw_cards(deck, 5, self)
      print(f"{current_player.name} draws 5 cards!")
      self.next_turn()

   def check_winner(self):
      for player in self.players:
         if len(player.hand) == 0:
               return player

      return None

   def play(self, deck):
      self.start_game(deck)

      while True:
         current_player = self.get_current_player()

         self.wait_for_player()

               
         print(f"\nCard on table: {self.get_last_card_played()}")
         print(f"Current suit: {self.current_suit}")
         print(f"\n{current_player.name}'s turn")


         while True:
            choice = current_player.select_card()
            if choice == None:
               current_player.draw_card(deck, self)
               print(f"{current_player.name} picked up a card.")
               self.next_turn()
               break

            if self.can_put_down_card(choice):
               self.put_down_card(choice, deck)

               if self.check_winner():
                  return
                  
                  
               break
            else:
                  print("You cannot play that card. Try again.")


   def start_game(self, deck):
      deck.create_standard_deck()
      deck.shuffle()
      self.deal_cards_to_players(deck, 7)
      self.put_down_starting_card(deck)

   def recycle_discard_pile(self, deck):
      if len(self.discard_pile) == 0:
         return
      else:
         top_card = self.discard_pile.pop()
         deck.cards.extend(self.discard_pile)
         self.discard_pile = []
         self.discard_pile.append(top_card)

         deck.shuffle()

   def wait_for_player(self):
      current_player = self.get_current_player()

      
      os.system('cls' if os.name == 'nt' else 'clear')
      self.display_scoreboard()

      
      input(f"\nPass the laptop to {current_player.name}. "
            "Press ENTER when ready.")

      
      os.system('cls' if os.name == 'nt' else 'clear')

   def display_scoreboard(self):
      print("SWITCH - GAME STATUS")
      print("--------------------")

      for player in self.players:
         print(f"{player.name}: {len(player.hand)} cards")

      print()
      print(f"Latest move: {self.last_move}")



class TrumpRules:

   def __init__(self, trump_suit=None):
      self.trump_suit = trump_suit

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

      return card_values[card.rank]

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
      else:
         return card2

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



class TrumpGame:

   def __init__(self, players, team1, team2):

      self.players = players
      self.team1 = team1
      self.team2 = team2
      self.deck = Deck()
      self.trump_suit = None
      self.current_player_index = 0
      self.tricks_played = 0
      self.trick_history = []
      self.rules = TrumpRules()
      self.simulation_mode = False

   def deal_cards(self):

      self.deck = Deck()
      self.deck.create_standard_deck()
      self.deck.shuffle()

      self.team1._score = 0
      self.team2._score = 0

      for player in self.players:
         player.hand = []

      for i in range(13):
         for player in self.players:
            player.add_card(self.deck.deal(1)[0])

   def choose_trump_suit(self):

      suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']

      self.trump_suit = random.choice(suits)
      self.rules.set_trump_suit(self.trump_suit)

      print(f"\nThe trump suit is {self.trump_suit}!")

   def get_lowest_card(self, cards, led_suit):

      lowest_card = cards[0]
      lowest_strength = self.rules.get_card_strength(lowest_card, led_suit)

      for card in cards[1:]:
         strength = self.rules.get_card_strength(card, led_suit)

         if strength < lowest_strength:
            lowest_card = card
            lowest_strength = strength

      return lowest_card

   def get_highest_card(self, cards, led_suit):

      highest_card = cards[0]
      highest_strength = self.rules.get_card_strength(highest_card, led_suit)

      for card in cards[1:]:
         strength = self.rules.get_card_strength(card, led_suit)

         if strength > highest_strength:
            highest_card = card
            highest_strength = strength

      return highest_card

   def choose_strategy_card(self, player, valid_cards, trick, led_suit):

      if player.strategy == "Random":

         return random.choice(valid_cards)

      elif player.strategy == "Greedy":

         return self.get_highest_card(valid_cards, led_suit)

      elif player.strategy == "Tactical":

         if len(trick) == 0:
            return self.get_lowest_card(valid_cards, led_suit)

         winning_player = trick[0][0]
         winning_card = trick[0][1]

         for other_player, card in trick[1:]:

            if self.rules.get_card_strength(card, led_suit) > self.rules.get_card_strength(winning_card, led_suit):
               winning_player = other_player
               winning_card = card

         if winning_player.team == player.team:
            return self.get_lowest_card(valid_cards, led_suit)

         cards_that_can_win = []

         for card in valid_cards:
            if self.rules.get_card_strength(card, led_suit) > self.rules.get_card_strength(winning_card, led_suit):
               cards_that_can_win.append(card)

         if len(cards_that_can_win) > 0:
            return self.get_lowest_card(cards_that_can_win, led_suit)

         return self.get_lowest_card(valid_cards, led_suit)

      else:
         raise ValueError("Unknown player strategy.")

   def simulate_game(self):

      self.simulation_mode = True

      self.play()

      return self.team1.score, self.team2.score

   def play_card(self, player, valid_cards, trick, led_suit):

      if player.strategy != "Human" or self.simulation_mode:

         selected_card = self.choose_strategy_card(player, valid_cards, trick, led_suit)

         player.remove_card(selected_card)

         print(f"{player.name} ({player.strategy}) played {selected_card}.")

         return selected_card

      print(f"\n{player.name}'s turn")
      print("--------------------")
      player.display_hand()

      while True:

         try:
            choice = int(input("Choose a card number: "))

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

      trick = []
      led_suit = None

      print(f"\nTRICK {self.tricks_played + 1}")
      print("====================")

      for i in range(len(self.players)):

         self.current_player_index = (
            leader_index + i
         ) % len(self.players)

         current_player = self.players[self.current_player_index]

         if not self.simulation_mode:
            self.wait_for_player(current_player)

         valid_cards = self.rules.get_valid_cards(current_player, led_suit)

         selected_card = self.play_card(
            current_player, valid_cards, trick, led_suit
         )

         if led_suit is None:
            led_suit = selected_card.suit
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

         if stronger_card == card:
            winning_card = card
            winning_player = player

      winning_player.team.add_points(1)

      self.tricks_played += 1

      print("\nTRICK RESULT")
      print("--------------------")
      print(f"Winning card: {winning_card}")
      print(f"Winner: {winning_player.name}")
      print(f"Winning team: {winning_player.team.name}")

      print(f"\n{self.team1.name}: {self.team1.score}")
      print(f"{self.team2.name}: {self.team2.score}")

      return winning_player

   def play(self):

      if len(self.players) != 4:
         raise ValueError("Trump requires exactly four players.")

      for player in self.players:
         if player.team not in [self.team1, self.team2]:
            raise ValueError("Every player must belong to one of the two teams.")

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
      print(f"Trump suit: {self.trump_suit}")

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

   
class TrumpSimulator:

   def __init__(self, number_of_games, strategies):

      self.number_of_games = number_of_games
      self.strategies = strategies

      self.team1_wins = 0
      self.team2_wins = 0
      self.draws = 0

      self.team1_tricks = 0
      self.team2_tricks = 0

      self.results = []

   def run_simulation(self):

      for game_number in range(self.number_of_games):

         team1 = Team("Team 1")
         team2 = Team("Team 2")

         player1 = Player("Player 1", strategy=self.strategies[0])
         player2 = Player("Player 2", strategy=self.strategies[1])
         player3 = Player("Player 3", strategy=self.strategies[2])
         player4 = Player("Player 4", strategy=self.strategies[3])

         team1.add_player(player1)
         team1.add_player(player3)

         team2.add_player(player2)
         team2.add_player(player4)

         players = [player1, player2, player3, player4]

         game = TrumpGame(players, team1, team2)

         team1_score, team2_score = game.simulate_game()

         self.team1_tricks += team1_score
         self.team2_tricks += team2_score

         if team1_score > team2_score:
               self.team1_wins += 1

         elif team2_score > team1_score:
               self.team2_wins += 1

         else:
               self.draws += 1

         self.results.append((team1_score, team2_score))

      self.display_simulation_results()

   def display_simulation_results(self):

      print("\n================================")
      print("       SIMULATION RESULTS")
      print("================================")

      print(f"\nGames played: {self.number_of_games}")

      print("\nTEAM WINS")
      print("--------------------")
      print(f"Team 1 wins: {self.team1_wins}")
      print(f"Team 2 wins: {self.team2_wins}")
      print(f"Draws: {self.draws}")

      print("\nAVERAGE TRICKS")
      print("--------------------")

      average_team1 = self.team1_tricks / self.number_of_games
      average_team2 = self.team2_tricks / self.number_of_games

      print(f"Team 1: {average_team1:.2f}")
      print(f"Team 2: {average_team2:.2f}")

      self.calculate_win_percentage()

   
   def calculate_win_percentage(self):

      team1_percentage = (self.team1_wins / self.number_of_games) * 100
      team2_percentage = (self.team2_wins / self.number_of_games) * 100
      draw_percentage = (self.draws / self.number_of_games) * 100

      print("\nWIN PERCENTAGES")
      print("--------------------")
      print(f"Team 1: {team1_percentage:.2f}%")
      print(f"Team 2: {team2_percentage:.2f}%")
      print(f"Draws: {draw_percentage:.2f}%")

team1 = Team("Team 1")
team2 = Team("Team 2")

player1 = Player("Player 1", strategy="Random")
player2 = Player("Player 2", strategy="Greedy")
player3 = Player("Player 3", strategy="Tactical")
player4 = Player("Player 4", strategy="Random")

team1.add_player(player1)
team1.add_player(player3)

team2.add_player(player2)
team2.add_player(player4)

players = [player1, player2, player3, player4]

trump_game = TrumpGame(players, team1, team2)

trump_game.simulate_game()

print("\nFIRST GAME")
print("Team 1:", team1.score)
print("Team 2:", team2.score)

trump_game.simulate_game()

print("\nSECOND GAME")
print("Team 1:", team1.score)
print("Team 2:", team2.score)
print("Total tricks:", trump_game.tricks_played)