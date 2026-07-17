games_played = 0
games_won = 0
games_even = 0
games_lost = 0
win_rate = 0

starting_money = 0
money_spent = 0
money_made = 0

def print_data():
    print("="*50)
    print(" "*22+"DATA")
    print("="*50)

    print(f"\nGames Played: {games_played}")
    print(f"    +    Won: {games_won}")
    print(f"    -   Lost: {games_lost}")
    print(f"    =   Even: {games_even}")

    win_rate = int(games_won / games_played * 100)
    print(f"\n!!! Win Rate: {win_rate}%")