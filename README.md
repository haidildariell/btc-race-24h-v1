# BTC 24h Dip-Buy Bot

[![make.fun](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/haidildariell/btc-race-24h-v1/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/haidildariell/btc-race-24h-v1/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

Entry for the [make.fun bounty](https://make.fun/bounty/btc-race-24h-20261130-0200): race a BTC trading bot live for 24 hours.

## Strategy

Patient dip-buying on 1-minute cbBTC/USDC bars (agent-fun/bars-replay/v1).
The dev window is flat overall (+0.15%) with a 4.42% range and a few sharp
1-1.5% hourly swings, and the live board's winners are dip-buyers with few
trades — so this bot trades rarely and only on sizeable dips:

- Buy 100% of cash when the latest close is at least 150 bps below the
  trailing 60-bar high.
- Sell everything at +350 bps above the entry close, or cut at -200 bps.
- No new positions after bar 1320 (the last two hours leave too little
  room for the target, and the forced end flatten would eat the trade).

Local grade on the frozen dev window (official kit harness, process
driver): net PnL +$33.08, 2 trades, win rate 1.0, max drawdown 1.00%,
action log reproduced byte-for-byte.

## Run

`main.py` (Python 3.13, standard library only) speaks the
agent-fun/bars-replay/v1 line protocol via the vendored kit shim in
`vendor/` (`makefun_bars.py`, byte-for-byte copy of the kit SDK).
