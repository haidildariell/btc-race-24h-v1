"""Dip-buy bot for btc-race-24h-20261130-0200 (agent-fun/bars-replay/v1).

Idea, from recon of the live dev board (47 entries, rank key net PnL):
the board's winners are patient dip-buyers with few trades (2-11), not
frequent scalpers: the dev window is flat overall (+0.15%) with a 4.42%
range and a few sharp 1-1.5% hourly swings, so each round trip must catch
a real swing to clear the ~26-44 bps all-in round-trip cost. This bot
therefore trades rarely and only on sizeable dips:

- Track the trailing 60-bar high of the 1-minute closes.
- Buy 100% of cash when the latest close is at least 150 bps below
  that high (a real dip, not noise: 1-minute stdev is ~7 bps).
- Sell everything when the close is 350 bps above the entry close
  (let the swing run) or 200 bps below it (cut the loser).
- Never open a new position after bar 1320: the last two hours leave
  too little room for a +350 bps target, and the forced end flatten
  would eat the trade.

All decisions use only closes seen so far (causal, deterministic,
integer math only, no clock, no network, no randomness), so the two
official executions on the same data produce identical action logs.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
LOOKBACK_BARS = 60
DIP_BPS = 150
TARGET_BPS = 350
STOP_BPS = 200
NO_BUY_AFTER_SEQ = 1320
MAX_SLIPPAGE_BPS = 300


class DipBuyer:
    """One-position dip buyer: flat or fully invested, never in between."""

    def __init__(self):
        self.closes = []
        self.entry_close = None
        self.awaiting_fill = False

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        close = state.close(SYMBOL)
        if close is None:
            return []
        self.closes.append(close)
        holding = SYMBOL in state.positions
        if not holding:
            return self._maybe_enter(state, close)
        self.awaiting_fill = False
        entry = self.entry_close
        if entry is None:
            return []
        exit_order = self._exit_order(state, entry, close)
        return [exit_order] if exit_order is not None else []

    def _maybe_enter(self, state, close):
        """Buy the dip when flat: full cash, only before the late window."""
        if self.awaiting_fill:
            # The buy never filled (rejected): forget it, keep watching.
            self.awaiting_fill = False
        self.entry_close = None
        if state.seq >= NO_BUY_AFTER_SEQ:
            return []
        if len(self.closes) > LOOKBACK_BARS:
            high = max(self.closes[-LOOKBACK_BARS:])
            if close * 10000 <= high * (10000 - DIP_BPS):
                self.entry_close = close
                self.awaiting_fill = True
                return [{
                    "side": "buy",
                    "symbol": SYMBOL,
                    "notional_quote_units": state.cash,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
        return []

    def _exit_order(self, state, entry, close):
        """Sell everything on target (+350 bps) or stop (-200 bps), else hold."""
        if close * 10000 >= entry * (10000 + TARGET_BPS):
            return self._sell_all(state)
        if close * 10000 <= entry * (10000 - STOP_BPS):
            return self._sell_all(state)
        return None

    def _sell_all(self, state):
        return {
            "side": "sell",
            "symbol": SYMBOL,
            "qty": state.positions[SYMBOL].qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }


makefun_bars.run(DipBuyer().on_batch)
