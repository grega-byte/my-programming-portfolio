from exceptions import InvalidPlayerError


class BaseGame:
   def __init__(self, players):
      if not isinstance(players, list) or len(players) < 2:
         raise InvalidPlayerError("A game needs a list of at least two players.")
      self.players = players
      self.current_player_index = 0

   def get_current_player(self):
      return self.players[self.current_player_index]
