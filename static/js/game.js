const socket = io();
let mySid = null;
const SUIT_ICON = { S: '♠', H: '♥', D: '♦', C: '♣' };

function playBeep(freq = 440, dur = 0.08) {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator();
    osc.frequency.value = freq;
    osc.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + dur);
  } catch (e) {}
}

socket.on('connect', () => {
  mySid = socket.id;
  socket.emit('join_room_event', {
    code: ROOM_CODE,
    name: sessionStorage.getItem('player_name') || 'Player',
    avatar: sessionStorage.getItem('player_avatar') || '😎'
  });
});

socket.on('room_state', (state) => {
  document.getElementById('deck-count').innerText = state.deck_count;

  const isMyTurn = state.current_turn_sid === socket.id;
  document.getElementById('turn-indicator').innerText =
    state.status === 'finished'
      ? `Pemenang: ${state.winner}!`
      : isMyTurn
        ? (state.has_drawn ? 'Giliranmu: Buang 1 kartu' : 'Giliranmu: Ambil 1 kartu')
        : 'Menunggu giliran lawan...';

  const oppBar = document.getElementById('opponents-bar');
  oppBar.innerHTML = state.players.map(p => `
    <div class="player-badge ${p.sid === state.current_turn_sid ? 'active-turn' : ''}">
      ${p.avatar} ${p.name} (${p.card_count} kartu)
    </div>
  `).join('');

  const discardSlot = document.getElementById('discard-slot');
  if (state.top_discard) {
    const c = state.top_discard;
    const isRed = c.suit === 'H' || c.suit === 'D';
    discardSlot.innerHTML = `
      <div class="playing-card ${isRed ? 'red' : ''}" onclick="drawCard('discard')">
        <div>${c.rank}${SUIT_ICON[c.suit]}</div>
        <div style="align-self:flex-end;">${c.rank}${SUIT_ICON[c.suit]}</div>
      </div>
    `;
  } else {
    discardSlot.innerHTML = `<div class="playing-card back">KOSONG</div>`;
  }

  document.getElementById('scoreboard').innerHTML = state.players
    .map(p => `<div style="margin:6px 0;">${p.avatar} ${p.name}: <strong>${p.score} pts</strong></div>`)
    .join('');

  if (state.status === 'finished' && state.winner) {
    playBeep(660, 0.25);
  }
});

socket.on('hand_update', (data) => {
  const handEl = document.getElementById('my-hand');
  handEl.innerHTML = data.hand.map(c => {
    const isRed = c.suit === 'H' || c.suit === 'D';
    return `
      <div class="playing-card ${isRed ? 'red' : ''}" onclick="discardCard('${c.id}')">
        <div>${c.rank}${SUIT_ICON[c.suit]}</div>
        <div style="align-self:flex-end;">${c.rank}${SUIT_ICON[c.suit]}</div>
      </div>
    `;
  }).join('');
});

socket.on('chat_message', (data) => {
  const box = document.getElementById('chat-box');
  box.innerHTML += `<div><strong>${data.sender}:</strong> ${data.message}</div>`;
  box.scrollTop = box.scrollHeight;
});

socket.on('error_msg', (data) => alert(data.message));

function drawCard(source) {
  playBeep(520, 0.06);
  socket.emit('draw_card', { code: ROOM_CODE, source });
}

function discardCard(cardId) {
  playBeep(360, 0.06);
  socket.emit('discard_card', { code: ROOM_CODE, card_id: cardId });
}

function declareRemi() {
  socket.emit('declare_remi', { code: ROOM_CODE });
}

function sendChat() {
  const input = document.getElementById('chat-input');
  const message = input.value.trim();
  if (!message) return;
  socket.emit('send_chat', { code: ROOM_CODE, message });
  input.value = '';
}