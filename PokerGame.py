import socket

from Client import *
from ClientBase import *

SIGNAL_ALIVE = ''#'==================ALIVE======================'
SIGNAL_START = '\n================== Round Start =============='
SIGNAL_END = '******************* Round End ****************\n'


# yield the whitespace separated words sent by the server, whatever the way they are split into TCP packets
def read_tokens(sock):
    pending = b''
    while True:
        data = sock.recv(BUFFER_SIZE)
        if not data:  # connection closed by the server
            if pending.strip():
                yield pending.decode('ascii')
            return
        pending += data
        words = pending.split()
        # keep the last word for later if it may be cut in the middle
        pending = b'' if pending[-1:].isspace() or not words else words.pop()
        for word in words:
            yield word.decode('ascii')


s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((TCP_IP, TCP_PORT))
tokens = read_tokens(s)
next_token = lambda: next(tokens)

try:
    while True:
        # Get Request type.
        RequestType = next_token()

        # "Name?"
        # /** Sent from server to clients before the game starts. */
        if RequestType == 'Name?':  # if Server request for name
            s.send(('Name ' + queryPlayerName(POKER_CLIENT_NAME) + "\n").encode())

        # "Chips"
        # /** Sent from server to clients when the server informs the players how many chips a player has.
        # * Append space, the players name, space and the amount of chips after this string. Separate the words by space. */
        elif RequestType == 'Chips':  # if Server remind player chips cumber
            name = next_token()
            if name == POKER_CLIENT_NAME:
                chips = next_token()
                infoAgent.Chips = int(chips)
                # SMART start
                infoPlayerChips(name, chips)
                # SMART end
            else:
                infoPlayerChips(name, next_token())

        # "Ante_Changed"
        # /** Sent from server to clients when the server informs the players that the ante has changed.
        # * Append space and the value of the ante after this string. */
        elif RequestType == 'Ante_Changed':  # if ante is changed
            ante = next_token()
            infoAgent.Ante = int(ante)
            infoAnteChanged(ante)

        # "Forced_Bet"
        # /** Sent from server to clients when the server informs the players that a player has made a forced bet (the ante).
        # * Append the players name and the bet value after this string. Separate the words by space. */
        elif RequestType == 'Forced_Bet':  # Notice force bet
            name = next_token()
            forcedBet = next_token()
            if name == POKER_CLIENT_NAME:
                print(SIGNAL_START)
                infoAgent.playersCurrentBet = int(forcedBet)
            infoForcedBet(name, forcedBet)

        # "Open?"
        # /** Sent from server to clients as information when a player opens.
        # * Append the players name and the total amount of chips the player has put into into the pot after this string.
        # * Separate the words by space. */
        elif RequestType == 'Open?':
            minimumPotAfterOpen = int(next_token())
            playersCurrentBet = int(next_token())
            playerRemainingChips = int(next_token())
            tmp = queryOpenAction(minimumPotAfterOpen, playersCurrentBet, playerRemainingChips)
            if isinstance(tmp, str):  # For check and All-in
                s.send((tmp + "\n").encode())
            elif len(tmp) == 2:  # For open
                s.send((tmp[0] + ' ' + str(tmp[1]) + " \n").encode())
            print(SIGNAL_ALIVE)
            print(POKER_CLIENT_NAME + 'Action>', tmp)

        elif RequestType == 'Call/Raise?':
            maximumBet = int(next_token())
            minimumAmountToRaiseTo = int(next_token())
            playersCurrentBet = int(next_token())
            playersRemainingChips = int(next_token())
            tmp = queryCallRaiseAction(maximumBet, minimumAmountToRaiseTo, playersCurrentBet, playersRemainingChips)
            if isinstance(tmp, str):  # For fold, all-in, call
                s.send((tmp + "\n").encode())
            elif len(tmp) == 2:  # For raise
                s.send((tmp[0] + ' ' + str(tmp[1]) + " \n").encode())
            print(SIGNAL_ALIVE)
            print(POKER_CLIENT_NAME + 'Action>', tmp)
        elif RequestType == 'Cards':  # Get Cards
            # infoCardsInHand(MsgFractions) # show info for hands
            infoAgent.CurrentHand = []
            for ielem in range(1, 6):  # 1 based indexing is required...
                infoAgent.CurrentHand.append(next_token())
            infoPlayerHand(POKER_CLIENT_NAME, infoAgent.CurrentHand)
            # print('CurrentHand>', infoAgent.CurrentHand)
        elif RequestType == 'Draw?':
            discardCards = queryCardsToThrow(infoAgent.CurrentHand)
            s.send(('Throws ' + discardCards + "\n").encode())
            print(POKER_CLIENT_NAME + ' Action>' + 'Throws ' + discardCards)

        # "Round"
        # /** Sent from server to clients when a new round begins.
        # * Append space and the round number after this string. */
        elif RequestType == 'Round':
            infoNewRound(next_token())

        # "Game_Over"
        # /** Sent from server to clients when the game is completed. */
        elif RequestType == 'Game_Over':
            infoGameOver()
            break


        # "Player_Open"
        # /** Sent from server to clients as information when a player opens.
        # * Append the players name and the total amount of chips the player has put into into the pot after this string.
        # * Separate the words by space. */
        elif RequestType == 'Player_Open':
            infoPlayerOpen(next_token(), next_token())

        # "Player_Check"
        # /** Sent from server to clients as information when a player checks.
        # * Append the players name after this string. Separate the words by space. */
        elif RequestType == 'Player_Check':
            infoPlayerCheck(next_token())

        # "Player_Raise"
        # /** Sent from server to clients when a player raises the bet.
        # * Append the name and the raised amount of chips after this string. Separate the words by space. */
        elif RequestType == 'Player_Raise':
            infoPlayerRise(next_token(), next_token())

        # "Player_Call"
        # /** Sent from server to clients as information when a player calls.
        # * Append the players name after this string. Separate the words by space. */
        elif RequestType == 'Player_Call':
            infoPlayerCall(next_token())

        # "Player_Fold"
        # /** Sent from server to clients as information when a player folds.
        # * Append the players name after this string. Separate the words by space. */
        elif RequestType == 'Player_Fold':
            infoPlayerFold(next_token())

        # "Player_All-in"
        # /** Sent from server to clients as information when a player goes all-in.
        # * Append the players name after this string. Separate the words by space. */
        elif RequestType == 'Player_All-in':
            infoPlayerAllIn(next_token(), next_token())

        # "Player_Draw"
        # /** Sent from server to client as information when a player throws away old and draws new cards.
        # * Append the players name and the number of cards exchanged after this string. Separate the words by space. */
        elif RequestType == 'Player_Draw':
            infoPlayerDraw(next_token(), next_token())

        # "Round_Win_Undisputed"
        # /** Sent from server to clients when the server informs the players that a player won a round undisputed.
        # * Append the players name and the amount of chips the player won after the string. Separate the words by space. */
        elif RequestType == 'Round_Win_Undisputed':
            print(SIGNAL_END)
            infoRoundUndisputedWin(next_token(), next_token())

        # "Round_result"
        # /** Sent from server to clients when the server informs the players the result of a round for a player.
        # * Append the players name and the amount of chips the player won after the string. Separate the words by space. */
        elif RequestType == 'Round_result':
            print(SIGNAL_END)
            infoRoundResult(next_token(), next_token())

        # "Player_Hand"
        # /** Sent from server to clients when the server informs the players what hand a player holds.
        # * Append the players name and the cards of the players hand after this string. Separate the words by space.*/
        elif RequestType == 'Player_Hand':
            infoPlayerHand(next_token(),
                           [next_token(), next_token(), next_token(), next_token(),
                            next_token()])
except StopIteration:
    print('Connection closed by the server.')
finally:
    s.close()
