import random
import string
from game.cards import create_deck, shuffle_deck
from game.rules import can_declare_remi, calculate_hand_score

def generate_room_code(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

class Room:
    def __init__(self, code, max_players=4, cards_per_player=7):
        self.code = code
        self.max_players = max_players
        self.cards_per_player = cards_per_player
        self.players = []
        self.deck = []
        self.discard_pile = []
        self.current_turn_index = 0
        self.status = "waiting"
        self.has_drawn = False
        self.winner = None
        self.history = []

    def add_player(self, player):
        if len(self.players) >= self.max_players:
            return False, "Room sudah penuh!"
        if self.status != "waiting":
            return False, "Permainan sudah dimulai!"
        self.players.append(player)
        return True, "Berhasil bergabung."

    def remove_player(self, sid):
        self.players = [p for p in self.players if p.sid != sid]
        if self.players and not any(p.is_host for p in self.players):
            self.players[0].is_host = True
            self.players[0].ready = True

    def get_player(self, sid):
        for p in self.players:
            if p.sid == sid:
                return p
        return None

    def start_game(self):
        if len(self.players) < 2:
            return False, "Minimal 2 pemain untuk memulai!"
        self.deck = shuffle_deck(create_deck())
        self.discard_pile = []
        self.winner = None
        self.status = "playing"
        self.current_turn_index = 0
        self.has_drawn = False

        for p in self.players:
            p.hand = [self.deck.pop() for _ in range(self.cards_per_player)]

        if self.deck:
            self.discard_pile.append(self.deck.pop())

        return True, "Permainan dimulai!"

    def current_player(self):
        if not self.players:
            return None
        return self.players[self.current_turn_index % len(self.players)]

    def draw_card(self, sid, source="deck"):
        player = self.current_player()
        if not player or player.sid != sid:
            return False, "Bukan giliran kamu!"
        if self.has_drawn:
            return False, "Kamu sudah mengambil kartu!"

        if source == "discard" and self.discard_pile:
            card = self.discard_pile.pop()
        else:
            if not self.deck:
                if len(self.discard_pile) > 1:
                    top = self.discard_pile.pop()
                    self.deck = shuffle_deck(self.discard_pile)
                    self.discard_pile = [top]
                else:
                    return False, "Deck kosong!"
            card = self.deck.pop()

        player.hand.append(card)
        self.has_drawn = True
        return True, card

    def discard_card(self, sid, card_id):
        player = self.current_player()
        if not player or player.sid != sid:
            return False, "Bukan giliran kamu!"
        if not self.has_drawn:
            return False, "Ambil kartu terlebih dahulu!"

        card = next((c for c in player.hand if c['id'] == card_id), None)
        if not card:
            return False, "Kartu tidak ditemukan!"

        player.hand.remove(card)
        self.discard_pile.append(card)
        self.has_drawn = False
        self.current_turn_index = (self.current_turn_index + 1) % len(self.players)
        return True, card

    def declare_remi(self, sid):
        player = self.get_player(sid)
        if not player:
            return False, "Pemain tidak ditemukan."
        if can_declare_remi(player.hand):
            self.status = "finished"
            self.winner = player.name
            for p in self.players:
                if p.sid != sid:
                    p.score += calculate_hand_score(p.hand)
            self.history.append({
                'winner': player.name,
                'scores': {p.name: p.score for p in self.players}
            })
            return True, f"{player.name} menang REMI!"
        return False, "Kombinasi kartu belum valid untuk REMI!"

    def get_public_state(self):
        return {
            'code': self.code,
            'status': self.status,
            'max_players': self.max_players,
            'deck_count': len(self.deck),
            'top_discard': self.discard_pile[-1] if self.discard_pile else None,
            'current_turn_sid': self.current_player().sid if self.players else None,
            'has_drawn': self.has_drawn,
            'winner': self.winner,
            'players': [p.to_dict(include_hand=False) for p in self.players],
            'history': self.history[-5:]
        }