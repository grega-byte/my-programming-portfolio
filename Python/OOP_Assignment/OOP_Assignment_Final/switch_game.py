import os
import random
from cards import Deck
from players import Player, confirm_quit
from base_game import BaseGame
from exceptions import InvalidCardError, InvalidMoveError, InvalidPlayerError
from cards import Card

class SwitchGame(BaseGame):
   
   def __init__(self, players):
      super().__init__(players)
      self.direction = 1
      self.discard_pile = []
      self.pending_draw_cards = 0
      self.current_suit = None
      self.last_move = "The game has started!"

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
      if len(deck) == 0:
         raise InvalidMoveError("The deck is empty; Switch needs a starting card.")
      starting_card = deck.deal(1)[0]
      self.discard_pile.append(starting_card)
      self.current_suit = starting_card.suit

   def get_last_card_played(self):
      return self.discard_pile[-1]

   def can_put_down_card(self,card):
      if not isinstance(card, Card):
         raise InvalidCardError("A Switch move must use a Card object.")
      if len(self.discard_pile) == 0:
         raise InvalidMoveError("Switch has not started yet.")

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
      current_player = self.get_current_player()
      if card not in current_player.hand:
         raise InvalidCardError("The current player does not have that card.")
      if self.can_put_down_card(card):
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
            suits = deck.configuration.get('suits', ['Hearts', 'Diamonds', 'Clubs', 'Spades'])
            for i, suit in enumerate(suits, start=1):
               print(f"{i}. {suit}")
            while True:
               try:
                  choice = int(input(f"Choose a suit (1-{len(suits)}): "))
                  if 1 <= choice <= len(suits):
                     self.current_suit = suits[choice - 1]
                     self.last_move += f" The active suit has changed to {self.current_suit}."
                     break
                  else:
                     print(f"Please choose a number between 1 and {len(suits)}.")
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
         raise InvalidMoveError("You cannot play that card on the current card.")

   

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

      

      if self.has_draw_two():

         
        choice = 0
        
        while choice != 1 and choice != 2:
            raw_choice = input('Press 1 to play another 2 and pass the penalty on.\n'
                           'Press 2 to accept the penalty and draw your cards: ').strip()

            if raw_choice.lower() == "q":
               confirm_quit()
               continue

            try:
               choice = int(raw_choice)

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
                        self.last_move += f" {current_player.name} stacked another 2. The draw penalty is now {self.pending_draw_cards} cards."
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
               card_drawn = current_player.draw_card(deck, self)
               if card_drawn:
                  draw_messages = ['Better luck next time!', 'The suspense builds!', 'Maybe the next card will be the one!', 'A new card, a new hope!']
                  random.shuffle(draw_messages)
                  self.last_move = f"{current_player.name} picked up a card. {draw_messages[0]}"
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
      if len(deck) < len(self.players) * 7 + 1:
         raise InvalidMoveError("The configured deck does not contain enough cards to start Switch.")
      deck.shuffle()
      for player in self.players:
         player.hand = []
      self.current_player_index = 0
      self.direction = 1
      self.discard_pile = []
      self.pending_draw_cards = 0
      self.current_suit = None
      self.last_move = "The game has started!"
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


Game = SwitchGame
