"""Pump.fun 6h paper sprint bot: confirmed momentum, small tickets, fast exits.

Paper money only, on make.fun's replay harness. The bot watches every
bonding curve's virtual-reserve price, buys a small ticket only after a
fresh mint has already moved up on real trade flow (never at the first
tick, never after a blowoff), and exits on a take-profit, a stop-loss,
or a time stop. It keeps rotating into new mints so the round-trip
guardrail (20+ distinct coins) is met with room to spare.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot

LAMPORTS = makefun_bot.LAMPORTS_PER_SOL

TICKET = LAMPORTS // 40            # 0.025 SOL per entry
MIN_TICKET = LAMPORTS // 100       # guardrail round trip is 0.01 SOL
TAKE_PROFIT = 1.18                 # exit at +18% over cost
STOP_LOSS = 0.95                   # exit at -5% under cost
MAX_HOLD_SLOTS = 800               # time stop, ~5-6 minutes of slots
MIN_TRADES = 25                    # confirmed flow before entry
MIN_RISE = 1.25                    # price up at least 25% from first sight
MAX_RISE = 2.00                    # but not already a blowoff
MAX_AGE_SLOTS = 2400               # only relatively fresh mints
MIN_REAL_QUOTE = LAMPORTS          # curve must hold at least 1 real SOL
MAX_DISTINCT = 36                  # stop opening new mints after this
COOLDOWN_SLOTS = 900               # no re-entry into a mint we just left


class Tracker:
    """Per-mint memory the shim does not keep: first price and exits."""

    def __init__(self):
        self.first_price = {}
        self.entered_slot = {}
        self.left_slot = {}
        self.distinct = set()

    def price(self, curve):
        if curve.virtual_token_reserves <= 0:
            return None
        return curve.virtual_quote_reserves / curve.virtual_token_reserves

    def observe(self, state):
        for mint, curve in state.curves.items():
            if mint not in self.first_price:
                p = self.price(curve)
                if p:
                    self.first_price[mint] = p


TRACK = Tracker()


def exit_orders(state):
    orders = []
    for mint, holding in list(state.positions.items()):
        curve = state.curves.get(mint)
        if curve is None or holding.token_amount <= 0:
            continue
        entered = TRACK.entered_slot.get(mint, state.slot)
        p = TRACK.price(curve)
        value = holding.token_amount * p if p else 0
        ratio = value / holding.cost_lamports if holding.cost_lamports else 1.0
        aged = state.slot - entered >= MAX_HOLD_SLOTS
        if ratio >= TAKE_PROFIT or ratio <= STOP_LOSS or aged or curve.complete:
            orders.append({
                "side": "sell",
                "mint": mint,
                "token_amount": holding.token_amount,
                "max_slippage_bps": 900,
            })
            TRACK.left_slot[mint] = state.slot
            TRACK.entered_slot.pop(mint, None)
    return orders


def entry_orders(state, slots_free):
    orders = []
    if slots_free <= 0 or len(TRACK.distinct) >= MAX_DISTINCT:
        return orders
    pending_buys = {p.order["mint"] for p in state.pending.values()
                    if p.order["side"] == "buy"}
    candidates = []
    for mint, curve in state.curves.items():
        if curve.complete or mint in state.positions or mint in pending_buys:
            continue
        if mint in TRACK.distinct:
            continue
        if state.slot - TRACK.left_slot.get(mint, -10 ** 9) < COOLDOWN_SLOTS:
            continue
        if curve.created_slot is not None and state.slot - curve.created_slot > MAX_AGE_SLOTS:
            continue
        if curve.trades < MIN_TRADES or curve.real_quote_reserves < MIN_REAL_QUOTE:
            continue
        p = TRACK.price(curve)
        first = TRACK.first_price.get(mint)
        if not p or not first:
            continue
        rise = p / first
        if MIN_RISE <= rise <= MAX_RISE:
            candidates.append((rise, curve.trades, mint))
    # Strongest confirmed momentum first; deterministic tie-break by mint.
    candidates.sort(key=lambda c: (-c[0], -c[1], c[2]))
    free = state.free_cash_lamports()
    for rise, trades, mint in candidates:
        if len(orders) >= slots_free:
            break
        cap = state.max_buy_lamports(mint)
        ticket = min(TICKET, cap)
        if ticket < MIN_TICKET or ticket > free:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": ticket,
            "max_slippage_bps": 700,
        })
        TRACK.distinct.add(mint)
        TRACK.entered_slot[mint] = state.slot
        free -= ticket
    return orders


def on_batch(state, batch):
    TRACK.observe(state)
    orders = exit_orders(state)
    committed = state.committed_position_count() - len(orders)
    max_positions = state.hello["caps"]["max_open_positions"]
    orders.extend(entry_orders(state, max_positions - committed))
    return orders[: state.hello["caps"]["max_orders_per_batch"]]


if __name__ == "__main__":
    makefun_bot.run(on_batch)
