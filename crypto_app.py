import time
import json
import random
import requests
from datetime import datetime

LOKI_URL = "http://89.111.154.157:3100/loki/api/v1/push"

TRADING_PAIRS = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT", "XRP/USDT"]
ORDER_TYPES = ["market", "limit", "stop-loss"]
SIDES = ["buy", "sell"]
LEVELS = ["info", "warn", "error"]

def send_log_to_loki(level: str, message: str, extra_labels: dict = None):
    labels = {"app": "my_app", "level": level}
    if extra_labels:
        labels.update(extra_labels)

    timestamp = str(time.time_ns())
    payload = {
        "streams": [
            {
                "stream": labels,
                "values": [[timestamp, message]]
            }
        ]
    }
    try:
        resp = requests.post(LOKI_URL, json=payload, timeout=5)
        if resp.status_code != 204:
            print(f"[loki error] status={resp.status_code} body={resp.text}")
    except Exception as e:
        print(f"[loki error] {e}")


def simulate_price_feed():
    pair = random.choice(TRADING_PAIRS)
    price = round(random.uniform(0.5, 70000), 4)
    change = round(random.uniform(-5.0, 5.0), 2)
    msg = f"Price update: {pair} = ${price} ({change:+.2f}%)"
    send_log_to_loki("info", msg, {"event": "price_feed", "pair": pair})
    print(msg)


def simulate_order():
    pair = random.choice(TRADING_PAIRS)
    side = random.choice(SIDES)
    order_type = random.choice(ORDER_TYPES)
    amount = round(random.uniform(0.001, 5.0), 4)
    price = round(random.uniform(0.5, 70000), 2)
    order_id = random.randint(100000, 999999)

    if random.random() < 0.15:
        level = "error"
        msg = f"Order FAILED: #{order_id} {side} {amount} {pair} @ {price} type={order_type} reason=insufficient_balance"
    elif random.random() < 0.2:
        level = "warn"
        msg = f"Order DELAYED: #{order_id} {side} {amount} {pair} @ {price} type={order_type} latency=high"
    else:
        level = "info"
        msg = f"Order PLACED: #{order_id} {side} {amount} {pair} @ {price} type={order_type}"

    send_log_to_loki(level, msg, {"event": "order", "pair": pair, "side": side})
    print(msg)


def simulate_wallet():
    pair = random.choice(TRADING_PAIRS)
    balance = round(random.uniform(100, 50000), 2)
    action = random.choice(["deposit", "withdrawal", "transfer"])

    if action == "withdrawal" and random.random() < 0.1:
        level = "warn"
        msg = f"Wallet {action} flagged for review: ${balance} USDT — suspicious activity"
    else:
        level = "info"
        msg = f"Wallet {action} processed: ${balance} USDT"

    send_log_to_loki(level, msg, {"event": "wallet", "action": action})
    print(msg)


def simulate_auth():
    user_id = random.randint(1000, 9999)
    ip = f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"

    if random.random() < 0.12:
        level = "error"
        msg = f"Auth FAILED: user_id={user_id} ip={ip} reason=invalid_2fa"
    else:
        level = "info"
        msg = f"Auth OK: user_id={user_id} ip={ip} session_started"

    send_log_to_loki(level, msg, {"event": "auth", "user_id": str(user_id)})
    print(msg)


def main():
    print(f"[{datetime.now()}] Crypto app started, sending logs to Loki...")
    actions = [
        (simulate_price_feed, 0.4),
        (simulate_order, 0.3),
        (simulate_wallet, 0.2),
        (simulate_auth, 0.1),
    ]
    funcs, weights = zip(*actions)

    while True:
        fn = random.choices(funcs, weights=weights, k=1)[0]
        fn()
        time.sleep(random.uniform(0.3, 1.5))


if __name__ == "__main__":
    main()
