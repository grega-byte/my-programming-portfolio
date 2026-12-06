# COMP20270 OOP Card Game Engine

## Project overview

This console-based Python project implements three card games: Switch, Go Fish and Trump. Classes represent cards, decks, players, teams and game behaviour. Computer players can use Random, Greedy or Tactical strategies. The program also offers a Trump simulation, a rules menu and a Jupyter report.

## Requirements

- Python 3.
- The game uses Python's standard library and modules included in this project folder. No third-party packages are required to run it.
- VS Code is optional and is used as an editor.

## Download and extract

1. Open the portfolio repository on GitHub and select **Code > Download ZIP**. This downloads the repository archive.
2. In Windows File Explorer, right-click the downloaded ZIP and choose **Extract All**.
3. In the extracted repository, navigate to `Python/OOP_Assignment/OOP_Assignment_Final`.

Do not run the program from inside the ZIP archive. The Python modules, configuration and `rules` folder need to remain together in the extracted project folder.

## Open in VS Code

In VS Code, select **File > Open Folder...** and choose the extracted `OOP_Assignment_Final` folder. Check that `PLAY_GAME.py`, `main.py`, `game_config.json` and `rules/` are visible at the top level. Select **Terminal > New Terminal**; the terminal should open in the project folder.

## Run

From the project folder, run:

```powershell
python PLAY_GAME.py
```

You can run this in the VS Code terminal or in PowerShell opened in the project folder. If `python` is not recognized, install Python 3 and reopen the terminal; `py PLAY_GAME.py` may also work on Windows.

`PLAY_GAME.py` imports `main()` from `main.py` and calls it when launched. The main menu offers Switch, Go Fish, Trump, Trump simulations, game rules and exit. During a game setup, you can enter player names and choose Human or Computer player types; computer players can be assigned a strategy. The Trump simulation uses four computer players and reports team wins, draws and average tricks. The rules menu displays the text files in `rules/`.

## Main files

| File or folder | Purpose |
| --- | --- |
| `PLAY_GAME.py` | Launcher that calls `main()` from `main.py`. |
| `main.py` | Loads settings and manages the menus, player setup, game selection, rules display and simulations. |
| `cards.py` | Defines cards and deck behaviour. |
| `players.py` | Defines players, teams and the player factory. |
| `base_game.py` | Shared base class for the game implementations. |
| `exceptions.py` | Defines game-specific exceptions. |
| `config_loader.py` | Loads the JSON configuration. |
| `switch_game.py`, `go_fish.py`, `trump_game.py` | Implement Switch, Go Fish and Trump. |
| `strategies.py` | Implements Random, Greedy and Tactical card-selection strategies. |
| `simulator.py` | Runs Trump simulations and reports results. |
| `game_config.json` | Configures enabled games, default player counts, deck details and default players/strategies. |
| `rules/` | Text rules for Switch, Go Fish and Trump, shown in the rules menu. |
| `Report.ipynb` | Jupyter report with project material and relative links to the included screenshots and graphs. |
| `*_human*.png`, `*_tactical*.png`, `switch_penalty.png`, `trump_*.png`, `Screenshot 2026-12-05 223545.png` | Game screenshots and a Trump simulation example. |
| `trump_strategy_*.png` | Trump strategy comparison graphs. |
| `AI_Usage.pdf` | AI usage record supplied with the project. |

The notebook links to PNG files by their names. Keep those images beside `Report.ipynb` so they display when the notebook is opened.

## Troubleshooting

- **The program will not start from the ZIP:** Extract the archive first, then open the extracted project folder.
- **The wrong folder is open:** Select the folder that directly contains `PLAY_GAME.py`, `main.py`, `game_config.json` and `rules/`.
- **A module cannot be found:** Keep all top-level Python modules together and run the command from the project folder. Do not move an individual module elsewhere.
- **`python` is not recognized:** Install Python 3, then reopen PowerShell or the VS Code terminal. Try `py PLAY_GAME.py` if the Python launcher is installed.
