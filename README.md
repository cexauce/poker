# AI for 5-card poker

A Python poker agent for 5-card draw poker. The server it plays against was developed by Halmstad University AI instructors (see [AI_poker_project.pdf](AI_poker_project.pdf)).

The agent is utility-based:

1. It estimates its probability of winning from the strength of its hand. The strength is looked up in a distribution of hand strengths built from sampled hands.
2. It counts how often its opponents call, raise and fold.
3. It computes the expected utility (chips won or lost) of every action it is allowed to take, weighting each outcome by how the opponents tend to react.
4. It plays the action with the highest expected utility.

During the draw it keeps any hand of two pairs or better. With a pair it keeps the pair, and with nothing it keeps the three highest cards. It then throws the two weakest of the remaining cards.

## Project layout

| File | Role |
| --- | --- |
| `PokerGame.py` | Entry point. Connects to the server, reads its messages and sends the agent's answers. |
| `Client.py` | The agent's strategy: betting, discards, pot tracking and opponent statistics. |
| `ClientBase.py` | Protocol constants (`BettingAnswer`) and the agent's state (`infoAgent`). |
| `HandStrength.py` | Hand classification and strength evaluation. Run it directly to rebuild the strength tables used in `Client.py`. |
| `PokerServerGui.jar`, `lib/` | The Java poker server with a GUI, and its libraries. |
| `run.bat` | Starts the server on Windows. |

## Requirements

- Java (JRE or JDK 8 or later) to run the server
- Python 3.6 or later

The agent only uses the Python standard library. `matplotlib` is needed only to run `HandStrength.py` directly:

```bash
pip install -r requirements.txt
```

## Running a game

1. Start the server:

   ```bash
   java -jar PokerServerGui.jar
   ```

   On Windows you can also double-click `run.bat`.

2. In the server GUI, set up a game that listens on port `5000`.

3. Start the agent, one terminal per player:

   ```bash
   python PokerGame.py
   ```

The agent connects to `127.0.0.1:5000` as `MEMORY`. To change the address, port or player name, edit `TCP_IP`, `TCP_PORT` and `POKER_CLIENT_NAME` at the top of `Client.py`. If you run several agents against each other, give each one its own name.

## Rebuilding the hand-strength tables

`Client.py` holds two precomputed tables: `hand_strength_samples` and `hand_strength_cdf`. They come from the sampled distribution in `HandStrength.py`, scored with `hand_strength()`. If you change `hand_strength()`, rerun the script and copy the last lines it prints (sorted strengths, then CDF) back into `Client.py`:

```bash
python HandStrength.py
```
