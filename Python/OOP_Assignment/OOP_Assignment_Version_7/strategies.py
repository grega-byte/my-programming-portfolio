import random
from exceptions import InvalidMoveError


def check_valid_cards(player, valid_cards):
   if not valid_cards:
      raise InvalidMoveError("There are no valid cards to choose from.")
   for card in valid_cards:
      if card not in player.hand:
         raise InvalidMoveError("A strategy was given a card outside the player's hand.")


class RandomStrategy:
   def choose_card(self, player, valid_cards, trick, led_suit, rules):
      check_valid_cards(player, valid_cards)
      return random.choice(valid_cards)


class GreedyStrategy:
   def choose_card(self, player, valid_cards, trick, led_suit, rules):
      check_valid_cards(player, valid_cards)
      highest_card = valid_cards[0]
      highest_strength = rules.get_card_strength(highest_card, led_suit)
      for card in valid_cards[1:]:
         strength = rules.get_card_strength(card, led_suit)
         if strength > highest_strength:
            highest_card = card
            highest_strength = strength
      return highest_card


class TacticalStrategy:
   def choose_card(self, player, valid_cards, trick, led_suit, rules):
      check_valid_cards(player, valid_cards)

      if len(trick) == 0:
         return choose_lowest_card(valid_cards, led_suit, rules)

      winning_player = trick[0][0]
      winning_card = trick[0][1]
      for other_player, card in trick[1:]:
         if rules.get_card_strength(card, led_suit) > rules.get_card_strength(winning_card, led_suit):
            winning_player = other_player
            winning_card = card

      if winning_player.team == player.team:
         return choose_lowest_card(valid_cards, led_suit, rules)

      cards_that_can_win = []
      for card in valid_cards:
         if rules.get_card_strength(card, led_suit) > rules.get_card_strength(winning_card, led_suit):
            cards_that_can_win.append(card)

      if cards_that_can_win:
         return choose_lowest_card(cards_that_can_win, led_suit, rules)
      return choose_lowest_card(valid_cards, led_suit, rules)


def choose_lowest_card(cards, led_suit, rules):
   if not cards:
      raise InvalidMoveError("There are no valid cards to choose from.")
   lowest_card = cards[0]
   lowest_strength = rules.get_card_strength(lowest_card, led_suit)
   for card in cards[1:]:
      strength = rules.get_card_strength(card, led_suit)
      if strength < lowest_strength:
         lowest_card = card
         lowest_strength = strength
   return lowest_card
