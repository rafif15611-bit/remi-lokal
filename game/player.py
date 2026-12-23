class Player:
    def __init__(self, sid, name, avatar="😎", is_host=False):
        self.sid = sid
        self.name = name
        self.avatar = avatar
        self.is_host = is_host
        self.ready = is_host
        self.hand = []
        self.score = 0

    def to_dict(self, include_hand=False):
        data = {
            'sid': self.sid,
            'name': self.name,
            'avatar': self.avatar,
            'is_host': self.is_host,
            'ready': self.ready,
            'card_count': len(self.hand),
            'score': self.score
        }
        if include_hand:
            data['hand'] = self.hand
        return data