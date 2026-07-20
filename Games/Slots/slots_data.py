starting_balance = 0    # Amount of money player starts with
ending_balance = 0      # Amount of money player ends with
money_spent = 0         # Total money the player has bet away
money_made = 0          # Sum of all winnings - starting balance

games_played = 0        # Total amount of games played
games_won = 0           # Total amount of games gained money
games_even = 0          # Total amount of games bet was returned
games_lost = 0          # Total amount of games player lost money
win_rate = 0            # Games Won / Games Played

def print_game_data():
    print("\n"+("="*55))
    print(" "*20+"PER GAME DATA")
    print("="*55)

    print(f"\nGames played: {games_played}")
    if games_played > 0:
        win_rate = int(games_won / games_played * 100)
    else:
        win_rate = 0
    print(f"    Win Rate: {win_rate}%")

def print_ending_data():
    print("\n"+("="*55))
    print(" "*20+"END GAME DATA")
    print("="*55)

    print(f"\nStarting Balance: {starting_balance}")
    print(f"  Ending Balance: {ending_balance}")

    print(f"\n Total Money Spent: {money_spent}")
    money_made = ending_balance - starting_balance
    print(f"Money Made or Lost: {money_made}")

    print(f"\nGames Played: {games_played}")
    print(f"    +    Won: {games_won}")
    print(f"    -   Lost: {games_lost}")
    print(f"    =   Even: {games_even}")

    if games_played > 0:
        win_rate = int(games_won / games_played * 100)
    else:
        win_rate = 0
    print(f"\n    Win Rate: {win_rate}%")