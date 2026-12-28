# Village Liu Options — predicted-options-all-week-01

Live options bot for make.fun's "Race a live US stocks and crypto options bot on
predicted.gg for a week" bounty ($100 in USDC).
https://make.fun/bounty/predicted-options-all-week-01

Strategy: sell far out-of-the-money Deribit BTC/ETH USDC options and far-OTM SPY
puts, minimum size, per-order premium capped at 2% of equity, spread filter 8%.
Built for annualized MPPM (gamma=10): steady small premium, low variance.

Run locally (dry-run prints orders, places none):

    python3 bot.py --dry-run

Live execution needs CT_API_KEY and RACE_COMMIT8 in the environment (never committed):

    RACE_COMMIT8=<commit8> CT_API_KEY=<key> python3 bot.py --execute

Sandbox entrypoint main.py copies PREDICTED.json to /output.

[![make.fun](https://make.fun/badge/predicted-options-all-week-01.svg)](https://make.fun/bounty/predicted-options-all-week-01)
![rank](https://make.fun/badge/predicted-options-all-week-01/q195com/predicted-options-bot/rank.svg)
![reward](https://make.fun/badge/predicted-options-all-week-01/q195com/predicted-options-bot/reward.svg)

Entry for [make.fun predicted options bounty](https://make.fun/bounty/predicted-options-all-week-01).
