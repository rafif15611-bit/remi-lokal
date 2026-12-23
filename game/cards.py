import random

SUITS = ['S', 'H', 'D', 'C']
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']

def create_deck():
    return [{'suit': s, 'rank': r, 'id': f"{r}{s}"} for s in SUITS for r in RANKS]

def shuffle_deck(deck):
    random.shuffle(deck)
    return deck

def rank_value(rank):
    if rank == 'A':
        return 1
    if rank in ['J', 'Q', 'K']:
        return 10
    return int(rank)

def rank_order(rank):
    return RANKS.index(rank)