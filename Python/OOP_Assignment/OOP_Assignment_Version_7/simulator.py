from exceptions import InvalidPlayerError
from players import PlayerFactory
from players import Team
from trump_game import TrumpGame

class TrumpSimulator:

   def __init__(self, number_of_games, strategies, deck_configuration=None):

      if not isinstance(number_of_games, int) or isinstance(number_of_games, bool) or number_of_games <= 0:
         raise ValueError("Number of games must be greater than zero.")

      if not isinstance(strategies, (list, tuple)) or len(strategies) != 4:
         raise InvalidPlayerError("Exactly four player strategies are required.")

      for strategy in strategies:
         if strategy not in ["Random", "Greedy", "Tactical"]:
            raise InvalidPlayerError(f"Invalid simulation strategy: {strategy}")

      self.number_of_games = number_of_games
      self.strategies = list(strategies)
      self.deck_configuration = deck_configuration

      self.reset_results()

   def reset_results(self):

      self.team1_wins = 0
      self.team2_wins = 0
      self.draws = 0

      self.team1_tricks = 0
      self.team2_tricks = 0

      self.results = []

   def run_simulation(self):

      self.reset_results()
      player_factory = PlayerFactory()

      for game_number in range(self.number_of_games):

         team1 = Team("Team 1")
         team2 = Team("Team 2")

         player1 = player_factory.create_player("Player 1", "Computer", self.strategies[0])
         player2 = player_factory.create_player("Player 2", "Computer", self.strategies[1])
         player3 = player_factory.create_player("Player 3", "Computer", self.strategies[2])
         player4 = player_factory.create_player("Player 4", "Computer", self.strategies[3])

         team1.add_player(player1)
         team1.add_player(player3)

         team2.add_player(player2)
         team2.add_player(player4)

         players = [player1, player2, player3, player4]

         game = TrumpGame(players, team1, team2, self.deck_configuration)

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

      print("\nPLAYER STRATEGIES")
      print("--------------------")

      for i in range(len(self.strategies)):
         print(f"Player {i + 1}: {self.strategies[i]}")

      print("\nTEAM STRATEGIES")
      print("--------------------")
      print(f"Team 1: {self.strategies[0]} + {self.strategies[2]}")
      print(f"Team 2: {self.strategies[1]} + {self.strategies[3]}")

      print("\nTEAM WINS")
      print("--------------------")
      team1_percentage = (self.team1_wins / self.number_of_games) * 100
      team2_percentage = (self.team2_wins / self.number_of_games) * 100

      print(f"Team 1 wins: {self.team1_wins} ({team1_percentage:.2f}%)")
      print(f"Team 2 wins: {self.team2_wins} ({team2_percentage:.2f}%)")
      draw_percentage = (self.draws / self.number_of_games) * 100
      print(f"Draws: {self.draws} ({draw_percentage:.2f}%)")

      print("\nAVERAGE TRICKS")
      print("--------------------")

      average_team1 = self.team1_tricks / self.number_of_games
      average_team2 = self.team2_tricks / self.number_of_games

      print(f"Team 1: {average_team1:.2f}")
      print(f"Team 2: {average_team2:.2f}")
      print(f"Combined average: {average_team1 + average_team2:.2f}")
