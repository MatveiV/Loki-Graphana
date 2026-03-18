# Эмулятор крипто-приложения

## Описание

`crypto_app.py` — Python-скрипт, который эмулирует работу бэкенда криптовалютной биржи.
Генерирует случайные события и отправляет их в Loki через HTTP POST на `/loki/api/v1/push`.

## Зависимости

```bash
pip install requests
```

Или через apt:
```bash
apt install -y python3-requests
```

## Запуск

```bash
python3 crypto_app.py
```

Для запуска в фоне на сервере:
```bash
nohup python3 crypto_app.py >> /root/crypto_app.log 2>&1 &
```

## Конфигурация

В начале файла задаётся адрес Loki:

```python
LOKI_URL = "http://89.111.154.157:3100/loki/api/v1/push"
```

## Функция send_log_to_loki

Отправляет одно лог-сообщение в Loki:

```python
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
    requests.post(LOKI_URL, json=payload, timeout=5)
```

- `stream` — метки (labels) для фильтрации в Grafana
- `values` — массив пар `[timestamp_nanoseconds, message]`
- Успешный ответ Loki: HTTP 204

## Типы событий

| Функция | Метка event | Вес |
|---------|-------------|-----|
| `simulate_price_feed` | price_feed | 40% |
| `simulate_order` | order | 30% |
| `simulate_wallet` | wallet | 20% |
| `simulate_auth` | auth | 10% |

## Уровни логов

| Уровень | Когда |
|---------|-------|
| `info` | Штатная работа |
| `warn` | Задержки, подозрительная активность |
| `error` | Ошибки ордеров, неудачная авторизация |

## Пример лога

```
Price update: BTC/USDT = $59010.05 (+4.37%)
Order PLACED: #572362 sell 2.33 ETH/USDT @ 53318.54 type=limit
Order FAILED: #296239 buy 1.98 BNB/USDT @ 57654.62 reason=insufficient_balance
Wallet withdrawal processed: $16332.65 USDT
Auth OK: user_id=4877 ip=71.57.34.75 session_started
```

## Формат payload для Loki

```json
{
  "streams": [
    {
      "stream": {
        "app": "my_app",
        "level": "error",
        "event": "order",
        "pair": "ETH/USDT",
        "side": "sell"
      },
      "values": [
        ["1710000000000000000", "Order FAILED: #572362 sell 2.33 ETH/USDT @ 53318.54 type=limit reason=insufficient_balance"]
      ]
    }
  ]
}
```
