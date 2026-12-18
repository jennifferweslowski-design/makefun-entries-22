// Ember Duel: game state, turn flow, the Warden's AI and rendering.
'use strict';

const START_HP = 30;
const HAND_SIZE = 5;
const TURN_ENERGY = 3;

const state = {
  rng: Math.random,
  deck: [], discard: [],
  player: null, warden: null,
  round: 0, busy: false, over: false,
  played: 0, dealt: 0,
};

function newDuelist(name) {
  return { name, hp: START_HP, maxHp: START_HP, block: 0, energy: 0, hand: [] };
}

function drawCards(who, count) {
  for (let i = 0; i < count; i++) {
    if (state.deck.length === 0) {
      state.deck = state.discard;
      state.discard = [];
      for (let k = state.deck.length - 1; k > 0; k--) {
        const j = Math.floor(state.rng() * (k + 1));
        [state.deck[k], state.deck[j]] = [state.deck[j], state.deck[k]];
      }
      if (state.deck.length === 0) return;
    }
    who.hand.push(state.deck.pop());
  }
}

function dealDamage(target, amount) {
  const blocked = Math.min(target.block, amount);
  target.block -= blocked;
  const through = amount - blocked;
  target.hp = Math.max(0, target.hp - through);
  return { blocked, through };
}

function applyCard(who, foe, card) {
  const notes = [];
  if (card.suit === 'spades') {
    const hit = dealDamage(foe, card.value);
    if (who === state.player) state.dealt += hit.through;
    notes.push(`${who.name} strikes for ${card.value}` +
      (hit.blocked ? ` (${hit.blocked} blocked)` : ''));
  } else if (card.suit === 'clubs') {
    who.block += card.value;
    notes.push(`${who.name} guards (+${card.value} block)`);
  } else if (card.suit === 'hearts') {
    const healed = Math.min(card.value, who.maxHp - who.hp);
    who.hp += healed;
    notes.push(`${who.name} mends ${healed} life`);
  } else if (card.suit === 'diamonds') {
    const gain = Math.ceil(card.value / 4);
    who.energy += gain;
    drawCards(who, 1);
    notes.push(`${who.name} surges (+${gain} energy, draws)`);
  }
  return notes.join(' · ');
}

function checkEnd() {
  if (state.warden.hp <= 0) return endGame(true);
  if (state.player.hp <= 0) return endGame(false);
  return false;
}

function playFromHand(who, foe, index) {
  const card = who.hand[index];
  if (!card || card.cost > who.energy) return false;
  who.energy -= card.cost;
  who.hand.splice(index, 1);
  state.discard.push(card);
  if (who === state.player) state.played += 1;
  showPlayed(card, who);
  log(applyCard(who, foe, card));
  render();
  return true;
}

function startTurn(who) {
  who.block = 0;
  who.energy = TURN_ENERGY;
  drawCards(who, Math.max(0, HAND_SIZE - who.hand.length));
}

function playerEndTurn() {
  if (state.busy || state.over) return;
  state.busy = true;
  render();
  setTimeout(wardenTurn, 550);
}

function wardenTurn() {
  const w = state.warden;
  startTurn(w);
  render();
  const step = () => {
    if (checkEnd()) return;
    const pick = chooseWardenCard();
    if (pick < 0) {
      state.round += 1;
      startTurn(state.player);
      state.busy = false;
      log(`— Round ${state.round}: your move —`);
      render();
      return;
    }
    playFromHand(w, state.player, pick);
    if (checkEnd()) return;
    setTimeout(step, 620);
  };
  setTimeout(step, 420);
}

// The Warden plays greedily: lethal first, then biggest strike it can
// afford, guard when hurt, mend when low, surge to keep the turn going.
function chooseWardenCard() {
  const w = state.warden;
  const affordable = w.hand
    .map((card, index) => ({ card, index }))
    .filter(({ card }) => card.cost <= w.energy);
  if (affordable.length === 0) return -1;
  const bySuit = (suit) => affordable
    .filter(({ card }) => card.suit === suit)
    .sort((a, b) => b.card.value - a.card.value);
  const strikes = bySuit('spades');
  const lethal = strikes.find(({ card }) =>
    card.value - state.player.block >= state.player.hp);
  if (lethal) return lethal.index;
  const surges = bySuit('diamonds');
  if (surges.length && w.energy <= 2) return surges[0].index;
  if (w.hp <= 12) {
    const mends = bySuit('hearts');
    if (mends.length) return mends[0].index;
  }
  if (strikes.length) return strikes[0].index;
  const guards = bySuit('clubs');
  if (guards.length && w.block < 8) return guards[0].index;
  if (surges.length) return surges[0].index;
  return affordable.sort((a, b) => b.card.value - a.card.value)[0].index;
}

function newGame(seed) {
  state.rng = seed == null ? Math.random : mulberry32(seed);
  state.deck = buildDeck(state.rng);
  state.discard = [];
  state.player = newDuelist('You');
  state.warden = newDuelist('The Warden');
  state.round = 1;
  state.busy = false;
  state.over = false;
  state.played = 0;
  state.dealt = 0;
  drawCards(state.player, HAND_SIZE);
  drawCards(state.warden, HAND_SIZE);
  startTurn(state.player);
  document.getElementById('log').innerHTML = '';
  document.getElementById('last-played').innerHTML =
    '<div class="arena-hint">Play a card, or end your turn.</div>';
  log('— Round 1: your move —');
  showScreen('game-screen');
  render();
}

function endGame(won) {
  state.over = true;
  state.busy = false;
  render();
  setTimeout(() => {
    document.getElementById('end-title').textContent =
      won ? '🏆 Victory!' : '💀 Defeat';
    document.getElementById('end-text').textContent = won
      ? 'The Ember Warden crumbles to ash. The table is yours.'
      : 'The Warden\'s embers outlast you this time. Shuffle up and try again.';
    document.getElementById('end-stats').textContent =
      `Rounds: ${state.round} · Cards played: ${state.played} · ` +
      `Damage dealt: ${state.dealt} · Your life: ${state.player.hp}/${START_HP} · ` +
      `Warden life: ${state.warden.hp}/${START_HP}`;
    showScreen('end-screen');
  }, 900);
  return true;
}

function showScreen(id) {
  for (const el of document.querySelectorAll('.screen')) {
    el.classList.toggle('hidden', el.id !== id);
  }
}

function log(text) {
  const box = document.getElementById('log');
  const line = document.createElement('div');
  line.textContent = text;
  box.prepend(line);
  while (box.children.length > 5) box.lastChild.remove();
}

function showPlayed(card, who) {
  const arena = document.getElementById('last-played');
  arena.innerHTML = '';
  const el = cardElement(card, false);
  el.classList.add('played-card');
  const caption = document.createElement('div');
  caption.className = 'played-caption';
  caption.textContent = `${who.name} played ${card.label} — ${effectText(card)}`;
  arena.append(el, caption);
}

function cardElement(card, faceDown) {
  const el = document.createElement('div');
  el.className = 'card' + (faceDown ? ' face-down' : '');
  if (faceDown) {
    el.innerHTML = '<div class="card-back">♠♥<br>♦♣</div>';
    return el;
  }
  el.style.setProperty('--suit', card.color);
  el.innerHTML =
    `<div class="card-cost">${card.cost}</div>` +
    `<div class="card-rank">${card.rank}</div>` +
    `<div class="card-suit">${card.glyph}</div>` +
    `<div class="card-verb">${card.verb} ${card.value}</div>` +
    `<div class="card-effect">${effectText(card)}</div>`;
  return el;
}

function renderHand(el, who, clickable) {
  el.innerHTML = '';
  who.hand.forEach((card, index) => {
    const node = cardElement(card, !clickable && who === state.warden);
    if (clickable) {
      const afford = card.cost <= who.energy && !state.busy && !state.over;
      node.classList.toggle('playable', afford);
      node.classList.toggle('unaffordable', !afford);
      node.title = `${card.label} ${card.verb}: ${effectText(card)} (cost ${card.cost})`;
      node.addEventListener('click', () => {
        if (state.busy || state.over) return;
        if (playFromHand(state.player, state.warden, index)) checkEnd();
      });
    }
    el.appendChild(node);
  });
}

function renderBar(prefix, who) {
  const fill = document.getElementById(`${prefix}-hp-fill`);
  fill.style.width = `${(who.hp / who.maxHp) * 100}%`;
  fill.classList.toggle('low', who.hp <= 10);
  document.getElementById(`${prefix}-hp-text`).textContent =
    `${who.hp} / ${who.maxHp} life`;
  document.getElementById(`${prefix}-block`).textContent =
    who.block > 0 ? `🛡 ${who.block} block` : '';
}

function render() {
  if (!state.player) return;
  renderBar('warden', state.warden);
  renderBar('player', state.player);
  renderHand(document.getElementById('warden-hand'), state.warden, false);
  renderHand(document.getElementById('player-hand'), state.player, true);
  document.getElementById('round-label').textContent =
    `Round ${state.round} · Deck ${state.deck.length}`;
  const pips = '●'.repeat(Math.min(state.player.energy, 8)) +
    '○'.repeat(Math.max(0, TURN_ENERGY - state.player.energy));
  document.getElementById('energy').textContent =
    `Energy ${pips} (${state.player.energy})`;
  document.getElementById('end-turn-btn').disabled = state.busy || state.over;
}

document.getElementById('start-btn').addEventListener('click', () => newGame());
document.getElementById('again-btn').addEventListener('click', () => newGame());
document.getElementById('end-turn-btn').addEventListener('click', playerEndTurn);
document.addEventListener('keydown', (event) => {
  if (document.getElementById('game-screen').classList.contains('hidden')) {
    if (event.key === 'Enter') newGame();
    return;
  }
  if (state.busy || state.over) return;
  if (event.key === 'Enter') { playerEndTurn(); return; }
  const index = Number(event.key) - 1;
  if (index >= 0 && index < state.player.hand.length) {
    if (playFromHand(state.player, state.warden, index)) checkEnd();
  }
});

// Demo presets (?demo=final / ?demo=peril) start a seeded duel one move
// from the end, handy for screenshots and for trying the end screens.
const demo = new URLSearchParams(location.search).get('demo');
if (demo === 'final' || demo === 'peril') {
  newGame(20261218);
  if (demo === 'final') {
    state.warden.hp = 9;
    state.player.hand = [
      makeCard('spades', 'K'), makeCard('clubs', '7'), makeCard('hearts', '5'),
      makeCard('diamonds', '8'), makeCard('spades', '4'),
    ];
    log('The Warden is reeling — one good strike ends it.');
  } else {
    state.player.hp = 6;
    state.warden.hand = [
      makeCard('spades', 'Q'), makeCard('spades', '9'),
      makeCard('clubs', '6'), makeCard('hearts', '4'),
    ];
    log('You are barely standing. The Warden smells ash.');
  }
  render();
}
