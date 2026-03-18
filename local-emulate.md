# Эмуляция работы приложения с криптовалютой
_Exported on 10/21/2025 at 00:43:06 GMT+5 from Cursor (1.6.26)_

---

**User**

Перепиши код приложения так, чтобы функция main эмулировала реальную работу реального бэкэнда или фронтэнда какого-нибудь приложения по работе с криптовалютой, выдавая абсолютно рандомные значения, но на постоянной основе с небольшими временными задержками

---

**Cursor**

Я перепишу код приложения, чтобы функция main эмулировала работу реального бэкэнда для криптовалютного приложения. Сначала посмотрю на текущий код, а затем создам план задач.


Теперь создам план задач для переписывания кода:


Теперь перепишу код приложения для эмуляции криптовалютного бэкэнда:


```python
#!/usr/bin/env python3
"""
Криптовалютный бэкэнд - эмуляция работы с криптовалютами
"""

import requests
import time
import json
import random
import threading
from datetime import datetime
from typing import Dict, List, Optional

LOKI_URL = "http://89.111.169.142:3100/loki/api/v1/push"

class CryptoBackend:
    """Эмуляция криптовалютного бэкэнда"""
    
    def __init__(self):
        self.cryptocurrencies = {
            'BTC': {'price': 45000, 'volume': 0},
            'ETH': {'price': 3200, 'volume': 0},
            'BNB': {'price': 320, 'volume': 0},
            'ADA': {'price': 0.45, 'volume': 0},
            'SOL': {'price': 95, 'volume': 0},
            'DOT': {'price': 6.5, 'volume': 0},
            'MATIC': {'price': 0.85, 'volume': 0},
            'AVAX': {'price': 25, 'volume': 0}
        }
        
        self.users = [
            {'id': 1, 'username': 'crypto_trader_1', 'balance': 10000},
            {'id': 2, 'username': 'hodler_2024', 'balance': 25000},
            {'id': 3, 'username': 'defi_master', 'balance': 5000},
            {'id': 4, 'username': 'nft_collector', 'balance': 15000},
            {'id': 5, 'username': 'mining_pool', 'balance': 50000}
        ]
        
        self.transactions = []
        self.is_running = False
    
    def update_crypto_prices(self):
        """Обновление цен криптовалют с случайными колебаниями"""
        for symbol, data in self.cryptocurrencies.items():
            # Случайное изменение цены от -5% до +5%
            change_percent = random.uniform(-0.05, 0.05)
            new_price = data['price'] * (1 + change_percent)
            data['price'] = round(new_price, 2)
            data['volume'] = random.randint(1000, 50000)
    
    def generate_transaction(self):
        """Генерация случайной транзакции"""
        user = random.choice(self.users)
        crypto = random.choice(list(self.cryptocurrencies.keys()))
        amount = round(random.uniform(0.001, 10), 6)
        transaction_type = random.choice(['buy', 'sell', 'transfer'])
        
        transaction = {
            'id': len(self.transactions) + 1,
            'user_id': user['id'],
            'username': user['username'],
            'crypto': crypto,
            'amount': amount,
            'price': self.cryptocurrencies[crypto]['price'],
            'type': transaction_type,
            'timestamp': datetime.now().isoformat(),
            'status': random.choice(['completed', 'pending', 'failed'])
        }
        
        self.transactions.append(transaction)
        return transaction
    
    def simulate_trading_activity(self):
        """Эмуляция торговой активности"""
        # Обновление цен
        self.update_crypto_prices()
        
        # Генерация транзакций
        num_transactions = random.randint(1, 5)
        for _ in range(num_transactions):
            transaction = self.generate_transaction()
            
            # Логирование транзакции
            if transaction['status'] == 'completed':
                self.send_log_to_loki(
                    f"Транзакция выполнена: {transaction['username']} {transaction['type']} {transaction['amount']} {transaction['crypto']} по цене ${transaction['price']}",
                    "trading",
                    "INFO"
                )
            elif transaction['status'] == 'failed':
                self.send_log_to_loki(
                    f"Ошибка транзакции: {transaction['username']} - {transaction['type']} {transaction['amount']} {transaction['crypto']}",
                    "trading",
                    "ERROR"
                )
    
    def simulate_user_activity(self):
        """Эмуляция активности пользователей"""
        user = random.choice(self.users)
        activities = [
            "Пользователь вошел в систему",
            "Пользователь проверил баланс",
            "Пользователь просмотрел портфель",
            "Пользователь настроил уведомления",
            "Пользователь обновил профиль",
            "Пользователь запросил историю транзакций"
        ]
        
        activity = random.choice(activities)
        self.send_log_to_loki(
            f"{activity}: {user['username']} (ID: {user['id']})",
            "user_activity",
            "INFO"
        )
    
    def simulate_system_events(self):
        """Эмуляция системных событий"""
        events = [
            "Проверка безопасности кошельков",
            "Синхронизация с блокчейном",
            "Обновление курсов валют",
            "Резервное копирование данных",
            "Проверка лимитов транзакций",
            "Мониторинг подозрительной активности"
        ]
        
        event = random.choice(events)
        level = random.choice(["INFO", "DEBUG", "WARNING"])
        self.send_log_to_loki(f"Система: {event}", "system", level)
    
    def send_log_to_loki(self, message, job="crypto-backend", level="INFO"):
        """Отправляет лог в Loki"""
        timestamp = str(int(time.time() * 1000000000))
        
        payload = {
            "streams": [
                {
                    "stream": {
                        "job": job,
                        "level": level,
                        "service": "crypto-backend"
                    },
                    "values": [
                        [timestamp, message]
                    ]
                }
            ]
        }
        
        try:
            response = requests.post(LOKI_URL, json=payload)
            if response.status_code == 204:
                print(f"✓ [{level}] {message}")
            else:
                print(f"✗ Ошибка отправки: {response.status_code}")
        except Exception as e:
            print(f"✗ Ошибка: {e}")
    
    def run_continuous_simulation(self):
        """Непрерывная эмуляция работы бэкэнда"""
        self.is_running = True
        self.send_log_to_loki("Криптовалютный бэкэнд запущен", "system", "INFO")
        
        while self.is_running:
            try:
                # Случайный выбор активности
                activity_type = random.choice([
                    'trading', 'user_activity', 'system_events'
                ])
                
                if activity_type == 'trading':
                    self.simulate_trading_activity()
                elif activity_type == 'user_activity':
                    self.simulate_user_activity()
                elif activity_type == 'system_events':
                    self.simulate_system_events()
                
                # Случайная задержка от 2 до 8 секунд
                delay = random.uniform(2, 8)
                time.sleep(delay)
                
            except KeyboardInterrupt:
                self.is_running = False
                self.send_log_to_loki("Криптовалютный бэкэнд остановлен", "system", "INFO")
                break
            except Exception as e:
                self.send_log_to_loki(f"Ошибка в симуляции: {str(e)}", "system", "ERROR")
                time.sleep(5)

def main():
    print("🚀 Запуск криптовалютного бэкэнда...")
    print("📊 Эмуляция торговой активности, пользовательских действий и системных событий")
    print("⏱️  Генерация событий каждые 2-8 секунд")
    print("🔄 Для остановки нажмите Ctrl+C\n")
    
    backend = CryptoBackend()
    
    try:
        backend.run_continuous_simulation()
    except KeyboardInterrupt:
        print("\n🛑 Остановка криптовалютного бэкэнда...")
        print("📈 Проверьте логи в Grafana: http://89.111.169.142:3000")
        print("🔑 Логин: admin, Пароль: admin")

if __name__ == "__main__":
    main()

```

Теперь обновлю статус задач:


Проверим, есть ли ошибки в коде:


Отлично! Я успешно переписал код приложения для эмуляции криптовалютного бэкэнда. Вот что было реализовано:

## 🚀 Основные возможности нового криптовалютного бэкэнда:

### 📊 **Эмуляция криптовалютных данных:**
- **8 популярных криптовалют** (BTC, ETH, BNB, ADA, SOL, DOT, MATIC, AVAX)
- **Динамическое обновление цен** с колебаниями от -5% до +5%
- **Случайные объемы торгов** для каждой валюты

### 👥 **Пользовательская система:**
- **5 виртуальных пользователей** с разными балансами
- **Эмуляция активности пользователей** (вход в систему, проверка баланса, просмотр портфеля и т.д.)

### 💰 **Торговая активность:**
- **Случайные транзакции** (покупка, продажа, переводы)
- **Реалистичные суммы** от 0.001 до 10 единиц криптовалюты
- **Статусы транзакций** (выполнено, ожидание, ошибка)

### 🔧 **Системные события:**
- **Проверка безопасности кошельков**
- **Синхронизация с блокчейном**
- **Обновление курсов валют**
- **Резервное копирование данных**
- **Мониторинг подозрительной активности**

### ⏱️ **Непрерывная работа:**
- **Случайные задержки** от 2 до 8 секунд между событиями
- **Три типа активности**: торговля, пользовательские действия, системные события
- **Автоматическое логирование** всех событий в Loki

### 📝 **Улучшенное логирование:**
- **Контекстные метки** для разных типов событий
- **Уровни логирования** (INFO, DEBUG, WARNING, ERROR)
- **Детальная информация** о транзакциях и пользователях

Теперь приложение будет непрерывно генерировать реалистичные события криптовалютного бэкэнда с небольшими временными задержками, создавая впечатление работы настоящего приложения для работы с криптовалютами!

