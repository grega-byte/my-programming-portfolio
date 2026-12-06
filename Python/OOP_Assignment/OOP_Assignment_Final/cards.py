import random
from exceptions import InvalidCardError, InvalidMoveError

class Card:
   __slots__ = ("_rank", "_suit")

   def __init__(self, rank, suit):
      if not isinstance(rank, str) or not rank.strip():
         raise InvalidCardError("A card rank must be a non-empty string.")
      if not isinstance(suit, str) or not suit.strip():
         raise InvalidCardError("A card suit must be a non-empty string.")
      self._rank = rank
      self._suit = suit

   def __setattr__(self, name, value):
      if name in ["_rank", "_suit"] and hasattr(self, name):
         raise AttributeError("Card rank and suit cannot be changed.")
      object.__setattr__(self, name, value)

   @property
   def rank(self):
      return self._rank

   @property
   def suit(self):
      return self._suit

   def __str__(self):
      return f'{self.rank} of {self.suit}'
   def __repr__(self):
      return self.__str__()


class Deck:

   def __init__(self, configuration=None):
      self.cards = []
      if configuration is None:
         configuration = {}
      if not isinstance(configuration, dict):
         raise InvalidMoveError("Deck configuration must be a dictionary.")
      self.configuration = configuration.copy()
      
   def create_standard_deck(self, include_joker=None):

      
      
      self.cards = []

      combined_configurations = self.configuration.get("combined_configurations")
      if combined_configurations is not None:
         if not isinstance(combined_configurations, list) or not combined_configurations:
            raise InvalidMoveError("Combined deck configuration must contain source configurations.")
         for source_configuration in combined_configurations:
            if not isinstance(source_configuration, dict):
               raise InvalidMoveError("Each combined deck configuration must be a dictionary.")
            source_deck = Deck(source_configuration)
            source_deck.create_standard_deck()
            self.cards.extend(source_deck.cards)
         return
      

      suits = self.configuration.get('suits', ['Hearts', 'Diamonds', 'Clubs', 'Spades'])
      ranks = self.configuration.get('ranks', ['Ace', '2', '3', '4', '5', '6', '7',
                                                '8', '9', '10', 'Jack', 'Queen', 'King'])
      number_of_decks = self.configuration.get('number_of_decks', 1)
      if include_joker is None:
         include_joker = self.configuration.get('include_joker', False)

      if not isinstance(suits, list) or not suits:
         raise InvalidMoveError("A deck needs at least one suit.")
      if not isinstance(ranks, list) or not ranks:
         raise InvalidMoveError("A deck needs at least one rank.")
      if not all(isinstance(suit, str) and suit.strip() for suit in suits):
         raise InvalidMoveError("Every deck suit must be a non-empty string.")
      if not all(isinstance(rank, str) and rank.strip() for rank in ranks):
         raise InvalidMoveError("Every deck rank must be a non-empty string.")
      if len(set(suits)) != len(suits) or len(set(ranks)) != len(ranks):
         raise InvalidMoveError("Deck suits and ranks must not contain duplicates.")
      if not isinstance(number_of_decks, int) or isinstance(number_of_decks, bool) or number_of_decks < 1:
         raise InvalidMoveError("The number of decks must be a positive whole number.")
      if not isinstance(include_joker, bool):
         raise InvalidMoveError("Joker inclusion must be true or false.")

      
      for deck_number in range(number_of_decks):
         for suit in suits:
            for rank in ranks:
               self.cards.append(Card(rank,suit))

      
         if include_joker:
            self.cards.append(Card("Joker", "None"))

   def shuffle(self):
      random.shuffle(self.cards)
   
   def deal(self,number):
      if not isinstance(number, int) or isinstance(number, bool) or number < 0:
         raise InvalidMoveError("The number of cards to deal must be zero or a positive whole number.")
      if number > len(self.cards):
         raise InvalidMoveError("There are not enough cards in the deck to deal that many.")
      dealt = self.cards[0:number]
      del self.cards[0:number]
      return dealt

   def __len__(self):
      return len(self.cards)

   def __getitem__(self, index):
      return self.cards[index]

   def __add__(self, other):
      if not isinstance(other, Deck):
         raise InvalidMoveError("A deck can only be combined with another deck.")
      combined_deck = Deck()
      combined_deck.cards = self.cards[:] + other.cards[:]
      if self.configuration == other.configuration:
         combined_deck.configuration = self.configuration.copy()
      else:
         source_configurations = []
         for deck in [self, other]:
            existing_configurations = deck.configuration.get("combined_configurations")
            if existing_configurations is None:
               source_configurations.append(deck.configuration.copy())
            else:
               source_configurations.extend(existing_configurations)
         combined_deck.configuration = {"combined_configurations": source_configurations}
      return combined_deck
