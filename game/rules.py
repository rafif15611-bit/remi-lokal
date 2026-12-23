from itertools import combinations
from game.cards import rank_order, rank_value

def is_valid_set(cards):
    if len(cards) < 3:
        return False
    ranks = {c['rank'] for c in cards}
    suits = {c['suit'] for c in cards}
    return len(ranks) == 1 and len(suits) == len(cards)

def is_valid_run(cards):
    if len(cards) < 3:
        return False
    suits = {c['suit'] for c in cards}
    if len(suits) != 1:
        return False
    orders = sorted(rank_order(c['rank']) for c in cards)
    for i in range(len(orders) - 1):
        if orders[i + 1] - orders[i] != 1:
            return False
    return True

def calculate_hand_score(cards):
    return sum(rank_value(c['rank']) for c in cards)

def can_declare_remi(hand):
    if len(hand) == 0:
        return True
    return check_all_melded(hand)

def check_all_melded(cards):
    if not cards:
        return True
    if len(cards) < 3:
        return False

    for size in [3, 4]:
        if len(cards) >= size:
            for combo in combinations(cards, size):
                if is_valid_set(combo) or is_valid_run(combo):
                    remaining = [c for c in cards if c not in combo]
                    if check_all_melded(remaining):
                        return True
    return False