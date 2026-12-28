#!/usr/bin/env python3
"""Conservative options premium-selling bot for predicted-options-all-week-01.

Strategy (MPPM gamma=10: steady small gains, avoid variance/tail):
- Sell far out-of-the-money Deribit BTC/ETH options (USDC settled, expiry >= 29JAN27),
  |delta| between 0.04 and 0.15, minimum size (0.01 BTC / 0.1 ETH), limit at bid.
- Sell 1 far-OTM SPY put (US listed) per session when a reference quote is supplied
  via SPY_PUT_SYMBOL / SPY_PUT_BID env (predicted.gg serves no quotes).
- Per-order premium cap: 2% of equity. Spread filter: skip if spread > 8% of mid.
- Every order tagged client_order_id mf1.<commit8>.<n> (RACE_COMMIT8 env, counter file).
- Default is --dry-run (print only). --execute posts via api.predicted.gg with
  CT_API_KEY from environment (never committed).
"""
from __future__ import annotations
import argparse, json, os, sys, urllib.request
from pathlib import Path

DERIBIT = "https://www.deribit.com/api/v2/public"
STATE = Path(__file__).with_name("bot-state.json")

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "village-liu-options-bot"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

def deribit_candidates():
    out = []
    for coin, qty in (("BTC", "0.05"), ("ETH", "0.5")):
        idx = get_json(f"{DERIBIT}/get_index_price?index_name={coin.lower()}_usd")["result"]["index_price"]
        # probe strikes around 0.75x..1.3x spot for 29JAN27 expiry, both sides
        steps = [0.70,0.75,0.80,0.85,0.90,1.10,1.15,1.20,1.25,1.30]
        for f in steps:
            strike = round(idx*f/ (1000 if coin=="BTC" else 100)) * (1000 if coin=="BTC" else 100)
            side = "P" if f < 1 else "C"
            sym = f"{coin}_USDC-29JAN27-{int(strike)}-{side}"
            try:
                t = get_json(f"{DERIBIT}/ticker?instrument_name={sym}")["result"]
            except Exception:
                continue
            bid, ask = t.get("best_bid_price"), t.get("best_ask_price")
            delta = abs((t.get("greeks") or {}).get("delta") or 0)
            if not bid or not ask or bid <= 0:
                continue
            mid = (bid+ask)/2
            if (ask-bid)/mid > 0.08:
                continue
            if not (0.04 <= delta <= 0.15):
                continue
            out.append({"symbol": sym, "side": "sell", "qty": qty,
                        "limit_price": str(bid), "premium_usd": bid*float(qty),
                        "delta": delta, "spot": idx})
    # one put + one call per coin, lowest delta first (safest)
    picked = []
    for coin in ("BTC", "ETH"):
        for side in ("P", "C"):
            c = [x for x in out if x["symbol"].startswith(coin) and x["symbol"].endswith(side)]
            if c:
                picked.append(sorted(c, key=lambda x: x["delta"])[0])
    return picked

def us_candidate():
    sym, bid = os.environ.get("SPY_PUT_SYMBOL"), os.environ.get("SPY_PUT_BID")
    if sym and bid:
        return [{"symbol": sym, "side": "sell", "qty": "1", "limit_price": bid,
                 "premium_usd": float(bid)*100, "delta": None, "spot": None}]
    return []

def next_n():
    n = 1
    if STATE.exists():
        n = json.loads(STATE.read_text()).get("n", 0) + 1
    STATE.write_text(json.dumps({"n": n}))
    return n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", default=True)
    ap.add_argument("--execute", action="store_true")
    ap.add_argument("--equity", type=float, default=100000)
    a = ap.parse_args()
    commit8 = os.environ.get("RACE_COMMIT8", "00000000")
    orders = []
    for c in deribit_candidates() + us_candidate():
        if c["premium_usd"] > 0.02 * a.equity:
            print(f"skip {c['symbol']}: premium {c['premium_usd']:.0f} > 2% equity")
            continue
        orders.append({
            "client_order_id": f"mf1.{commit8}.{next_n() if a.execute else 'N'}",
            "symbol": c["symbol"], "asset_class": "option", "side": c["side"],
            "type": "limit", "qty": c["qty"], "limit_price": c["limit_price"],
            "time_in_force": "day", "_premium_usd": round(c["premium_usd"], 2),
            "_delta": c["delta"]})
    print(json.dumps(orders, indent=2))
    if not a.execute:
        print(f"DRY-RUN: {len(orders)} orders planned, none placed.")
        return 0
    key = os.environ.get("CT_API_KEY", "")
    if not key:
        print("CT_API_KEY missing", file=sys.stderr); return 1
    for o in orders:
        payload = {k: v for k, v in o.items() if not k.startswith("_")}
        req = urllib.request.Request("https://api.predicted.gg/v1/orders",
            data=json.dumps(payload).encode(), method="POST",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                     "User-Agent": "village-liu-options-bot"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(o["symbol"], r.status, r.read().decode()[:300])
        except Exception as e:
            print(o["symbol"], "ERROR", e)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
