// Ember Duel card definitions: suits, ranks, costs and effects.
'use strict';

const SUITS = {
  spades:   { glyph: '♠', verb: 'Strike', color: '#23233a' },
  hearts:   { glyph: '♥', verb: 'Mend',   color: '#b3232f' },
  diamonds: { glyph: '♦', verb: 'Surge',  color: '#c2571b' },
  clubs:    { glyph: '♣', verb: 'Guard',  color: '#1e5c3a' },
};
const RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A'];

function rankValue(rank) {
  if (rank === 'A') return 11;
  if (rank === 'K') return 10;
  if (rank === 'Q') return 9;
  if (rank === 'J') return 8;
  return Number(rank);
}

function cardCost(value) {
  if (value <= 5) return 1;
  if (value <= 8) return 2;
  return 3;
}

function makeCard(suit, rank) {
  const value = rankValue(rank);
  return {
    suit, rank, value,
    cost: cardCost(value),
    glyph: SUITS[suit].glyph,
    verb: SUITS[suit].verb,
    color: SUITS[suit].color,
    label: `${rank}${SUITS[suit].glyph}`,
  };
}

function buildDeck(rng) {
  const deck = [];
  for (const suit of Object.keys(SUITS)) {
    for (const rank of RANKS) deck.push(makeCard(suit, rank));
  }
  for (let i = deck.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [deck[i], deck[j]] = [deck[j], deck[i]];
  }
  return deck;
}

function effectText(card) {
  switch (card.suit) {
    case 'spades': return `Deal ${card.value} damage`;
    case 'clubs': return `Gain ${card.value} block`;
    case 'hearts': return `Heal ${card.value} life`;
    case 'diamonds': return `+${Math.ceil(card.value / 4)} energy, draw 1`;
    default: return '';
  }
}

// Deterministic RNG so a seeded duel always plays out the same way.
function mulberry32(seed) {
  let a = seed >>> 0;
  return function next() {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
