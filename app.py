from flask import Flask, render_template, request, redirect, url_for
from flask_socketio import SocketIO, emit, join_room
from game.room import Room, generate_room_code
from game.player import Player

app = Flask(__name__)
app.config['SECRET_KEY'] = 'remi-room-secret-key-2026'
socketio = SocketIO(app, cors_allowed_origins="*")

rooms = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/lobby/<code>')
def lobby(code):
    code = code.upper()
    if code not in rooms:
        return redirect(url_for('index'))
    return render_template('lobby.html', room_code=code)

@app.route('/game/<code>')
def game(code):
    code = code.upper()
    if code not in rooms:
        return redirect(url_for('index'))
    return render_template('game.html', room_code=code)

def broadcast_room_state(code):
    if code not in rooms:
        return
    room = rooms[code]
    public_state = room.get_public_state()
    socketio.emit('room_state', public_state, room=code)
    for p in room.players:
        socketio.emit('hand_update', {'hand': p.hand}, to=p.sid)

@socketio.on('create_room')
def handle_create_room(data):
    name = data.get('name', 'Player').strip() or 'Host'
    avatar = data.get('avatar', '👑')
    max_players = int(data.get('max_players', 4))
    cards_per_player = int(data.get('cards_per_player', 7))

    code = generate_room_code()
    while code in rooms:
        code = generate_room_code()

    room = Room(code, max_players=max_players, cards_per_player=cards_per_player)
    player = Player(request.sid, name, avatar=avatar, is_host=True)
    room.add_player(player)
    rooms[code] = room

    join_room(code)
    emit('room_created', {'code': code, 'sid': request.sid})
    broadcast_room_state(code)

@socketio.on('join_room_event')
def handle_join_room(data):
    code = data.get('code', '').upper().strip()
    name = data.get('name', 'Player').strip() or 'Guest'
    avatar = data.get('avatar', '😎')

    if code not in rooms:
        emit('error_msg', {'message': 'Kode room tidak ditemukan!'})
        return

    room = rooms[code]
    existing = room.get_player(request.sid)
    if not existing:
        player = Player(request.sid, name, avatar=avatar, is_host=False)
        ok, msg = room.add_player(player)
        if not ok:
            emit('error_msg', {'message': msg})
            return

    join_room(code)
    emit('room_joined', {'code': code, 'sid': request.sid})
    broadcast_room_state(code)

@socketio.on('toggle_ready')
def handle_toggle_ready(data):
    code = data.get('code', '').upper()
    if code not in rooms:
        return
    p = rooms[code].get_player(request.sid)
    if p and not p.is_host:
        p.ready = not p.ready
        broadcast_room_state(code)

@socketio.on('start_game')
def handle_start_game(data):
    code = data.get('code', '').upper()
    if code not in rooms:
        return
    room = rooms[code]
    p = room.get_player(request.sid)
    if not p or not p.is_host:
        emit('error_msg', {'message': 'Hanya host yang bisa memulai!'})
        return
    ok, msg = room.start_game()
    if not ok:
        emit('error_msg', {'message': msg})
        return
    socketio.emit('game_started', {'code': code}, room=code)
    broadcast_room_state(code)

@socketio.on('draw_card')
def handle_draw_card(data):
    code = data.get('code', '').upper()
    source = data.get('source', 'deck')
    if code not in rooms:
        return
    ok, res = rooms[code].draw_card(request.sid, source)
    if not ok:
        emit('error_msg', {'message': res})
        return
    broadcast_room_state(code)

@socketio.on('discard_card')
def handle_discard_card(data):
    code = data.get('code', '').upper()
    card_id = data.get('card_id')
    if code not in rooms:
        return
    ok, res = rooms[code].discard_card(request.sid, card_id)
    if not ok:
        emit('error_msg', {'message': res})
        return
    broadcast_room_state(code)

@socketio.on('declare_remi')
def handle_declare_remi(data):
    code = data.get('code', '').upper()
    if code not in rooms:
        return
    ok, msg = rooms[code].declare_remi(request.sid)
    if not ok:
        emit('error_msg', {'message': msg})
        return
    broadcast_room_state(code)

@socketio.on('send_chat')
def handle_chat(data):
    code = data.get('code', '').upper()
    message = data.get('message', '').strip()
    if code not in rooms or not message:
        return
    p = rooms[code].get_player(request.sid)
    sender = p.name if p else "Unknown"
    socketio.emit('chat_message', {'sender': sender, 'message': message}, room=code)

@socketio.on('disconnect')
def handle_disconnect():
    empty_codes = []
    for code, room in rooms.items():
        if room.get_player(request.sid):
            room.remove_player(request.sid)
            broadcast_room_state(code)
            if not room.players:
                empty_codes.append(code)
    for c in empty_codes:
        del rooms[c]

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    socketio.run(app, host="0.0.0.0", port=port)
