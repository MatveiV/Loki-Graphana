# Настройка докер композ для Локи и Графаны
_Exported on 10/21/2025 at 00:41:10 GMT+5 from Cursor (1.6.26)_

---

**User**

Заполни композ для запуска двух сервисов логирования, Локи и Графана. Не забудь про стандартные пароли, задавай их сразу в докер композе. Объедини сервисы так, чтобы один получал доступ к другому через его имя.

---

**Cursor**

Я создам docker-compose.yml для запуска Loki и Grafana с правильной конфигурацией. Сначала посмотрю на текущий файл, а затем заполню его.


Теперь создам полный docker-compose.yml файл с конфигурацией для Loki и Grafana:


```dockercompose
version: '3.8'

services:
  loki:
    image: grafana/loki:2.9.0
    container_name: loki
    ports:
      - "3100:3100"
    command: -config.file=/etc/loki/local-config.yaml
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml
    networks:
      - loki-grafana-network

  grafana:
    image: grafana/grafana:10.1.0
    container_name: grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    volumes:
      - grafana-storage:/var/lib/grafana
    networks:
      - loki-grafana-network
    depends_on:
      - loki

networks:
  loki-grafana-network:
    driver: bridge

volumes:
  grafana-storage:
```

Теперь создам конфигурационный файл для Loki:


```yaml
auth_enabled: false

server:
  http_listen_port: 3100
  grpc_listen_port: 9096

common:
  path_prefix: /loki
  storage:
    filesystem:
      chunks_directory: /loki/chunks
      rules_directory: /loki/rules
  replication_factor: 1
  ring:
    instance_addr: 127.0.0.1
    kvstore:
      store: inmemory

query_scheduler:
  max_outstanding_requests_per_tenant: 2048

schema_config:
  configs:
    - from: 2020-10-24
      store: boltdb-shipper
      object_store: filesystem
      schema: v11
      index:
        prefix: index_
        period: 24h

ruler:
  alertmanager_url: http://localhost:9093

# By default, Loki will send anonymous, but uniquely-identifiable usage and configuration
# analytics to Grafana Labs. These statistics are sent to https://stats.grafana.org/
#
# Statistics help us better understand how Loki is used, and they show us performance
# levels for most users. This helps us prioritize features and documentation.
# For more information on what's sent, look at
# https://github.com/grafana/loki/blob/main/pkg/usagestats/stats.go
# Refer to the buildReport method to see what goes into a report.
#
# If you would like to disable reporting, uncomment the following lines:
#analytics:
#  reporting_enabled: false
```

Теперь создам файл с инструкциями по настройке Grafana для работы с Loki:


```json
{
  "datasources": [
    {
      "name": "Loki",
      "type": "loki",
      "access": "proxy",
      "url": "http://loki:3100",
      "isDefault": true,
      "jsonData": {
        "maxLines": 1000
      }
    }
  ]
}
```

Теперь обновлю docker-compose.yml, чтобы автоматически настроить Loki как источник данных в Grafana:


```dockercompose
version: '3.8'

services:
  loki:
    image: grafana/loki:2.9.0
    container_name: loki
    ports:
      - "3100:3100"
    command: -config.file=/etc/loki/local-config.yaml
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml
    networks:
      - loki-grafana-network

  grafana:
    image: grafana/grafana:10.1.0
    container_name: grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    volumes:
      - grafana-storage:/var/lib/grafana
      - ./grafana-datasource.json:/etc/grafana/provisioning/datasources/datasources.json
    networks:
      - loki-grafana-network
    depends_on:
      - loki

networks:
  loki-grafana-network:
    driver: bridge

volumes:
  grafana-storage:

```

Отлично! Я создал полную конфигурацию для запуска Loki и Grafana. Вот что было настроено:

## Docker Compose конфигурация включает:

1. **Loki сервис**:
   - Порт: 3100
   - Конфигурация через `loki-config.yaml`
   - Подключен к общей сети

2. **Grafana сервис**:
   - Порт: 3000
   - Пароль администратора: `admin`
   - Автоматическая настройка Loki как источника данных
   - Зависит от Loki (запускается после него)

3. **Сетевая конфигурация**:
   - Общая сеть `loki-grafana-network` для связи между сервисами
   - Grafana может обращаться к Loki по имени `loki:3100`

## Файлы конфигурации:

- `docker-compose.yml` - основная конфигурация
- `loki-config.yaml` - конфигурация Loki
- `grafana-datasource.json` - автоматическая настройка источника данных в Grafana

## Запуск:

```bash
docker-compose up -d
```

После запуска:
- Grafana будет доступна по адресу: http://localhost:3000
- Логин: `admin`, пароль: `admin`
- Loki будет автоматически настроен как источник данных

Сервисы смогут общаться друг с другом через имена контейнеров в общей сети.

```shellscript
docker-compose up -d
```

---

**User**

Data source connected, but no labels were received. Verify that Loki and Promtail are correctly configured.

---

**Cursor**

Я вижу, что вы удалили сетевую конфигурацию из docker-compose.yml, что может быть причиной проблемы. Также нужно добавить Promtail для отправки логов в Loki. Давайте исправим конфигурацию:


Теперь восстановлю сетевую конфигурацию и добавлю Promtail для отправки логов:


```dockercompose
version: '3.8'

services:
  loki:
    image: grafana/loki:2.9.0
    container_name: loki
    ports:
      - "3100:3100"
    command: -config.file=/etc/loki/local-config.yaml
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml
    networks:
      - loki-grafana-network

  promtail:
    image: grafana/promtail:2.9.0
    container_name: promtail
    volumes:
      - ./promtail-config.yaml:/etc/promtail/config.yml
      - /var/log:/var/log:ro
    command: -config.file=/etc/promtail/config.yml
    networks:
      - loki-grafana-network
    depends_on:
      - loki

  grafana:
    image: grafana/grafana:10.1.0
    container_name: grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    volumes:
      - grafana-storage:/var/lib/grafana
      - ./grafana-datasource.json:/etc/grafana/provisioning/datasources/datasources.json
    networks:
      - loki-grafana-network
    depends_on:
      - loki

volumes:
  grafana-storage:

```

Теперь добавлю сетевую конфигурацию:


```dockercompose
version: '3.8'

services:
  loki:
    image: grafana/loki:2.9.0
    container_name: loki
    ports:
      - "3100:3100"
    command: -config.file=/etc/loki/local-config.yaml
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml
    networks:
      - loki-grafana-network

  promtail:
    image: grafana/promtail:2.9.0
    container_name: promtail
    volumes:
      - ./promtail-config.yaml:/etc/promtail/config.yml
      - /var/log:/var/log:ro
    command: -config.file=/etc/promtail/config.yml
    networks:
      - loki-grafana-network
    depends_on:
      - loki

  grafana:
    image: grafana/grafana:10.1.0
    container_name: grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    volumes:
      - grafana-storage:/var/lib/grafana
      - ./grafana-datasource.json:/etc/grafana/provisioning/datasources/datasources.json
    networks:
      - loki-grafana-network
    depends_on:
      - loki

networks:
  loki-grafana-network:
    driver: bridge

volumes:
  grafana-storage:

```

Теперь создам конфигурацию для Promtail:


```yaml
server:
  http_listen_port: 9080
  grpc_listen_port: 0

positions:
  filename: /tmp/positions.yaml

clients:
  - url: http://loki:3100/loki/api/v1/push

scrape_configs:
  - job_name: system
    static_configs:
      - targets:
          - localhost
        labels:
          job: varlogs
          __path__: /var/log/*log

  - job_name: containers
    static_configs:
      - targets:
          - localhost
        labels:
          job: containerlogs
          __path__: /var/log/containers/*.log

  - job_name: docker
    static_configs:
      - targets:
          - localhost
        labels:
          job: dockerlogs
          __path__: /var/log/docker/*.log
```

Теперь обновлю конфигурацию Grafana для правильного URL Loki:


```json
      "url": "http://loki:3100",
```

URL уже правильный. Теперь давайте проверим, что все файлы созданы правильно:


---

**User**

Мы не будем использовать promptail, а будем использовать push через пост запросы. Конфигурация сети не влияет на работу. Можем ее оставить, а можем убрать.

---

**Cursor**

Понял! Уберу Promtail и оставлю только Loki и Grafana. Сеть можно оставить для лучшей изоляции, но она не критична для работы через HTTP.


```dockercompose
  grafana:
```

Давайте сначала посмотрим на текущее состояние файла:


Отлично! Файл уже в правильном состоянии - только Loki и Grafana без Promtail. Теперь удалю файл конфигурации Promtail, так как он не нужен:


Теперь создам простой пример скрипта для отправки логов в Loki через POST запросы:


```shellscript
#!/bin/bash

# Пример отправки логов в Loki через POST запросы
# Замените localhost:3100 на ваш адрес Loki

LOKI_URL="http://localhost:3100/loki/api/v1/push"

# Функция для отправки лога
send_log() {
    local timestamp=$(date +%s)000000000  # наносекунды
    local log_message="$1"
    local job_name="$2"
    
    curl -X POST "$LOKI_URL" \
        -H "Content-Type: application/json" \
        -d "{
            \"streams\": [
                {
                    \"stream\": {
                        \"job\": \"$job_name\"
                    },
                    \"values\": [
                        [\"$timestamp\", \"$log_message\"]
                    ]
                }
            ]
        }"
}

# Примеры использования:
echo "Отправка тестовых логов в Loki..."

# Отправка простого лога
send_log "Тестовое сообщение из скрипта" "test-job"

# Отправка лога с уровнем
send_log "2024-01-01 12:00:00 INFO: Приложение запущено успешно" "app-logs"

# Отправка ошибки
send_log "2024-01-01 12:01:00 ERROR: Ошибка подключения к базе данных" "app-logs"

echo "Логи отправлены в Loki!"
echo "Проверьте в Grafana: http://localhost:3000"
echo "Логин: admin, Пароль: admin"
```

Сделаю скрипт исполняемым:


Теперь создам Python скрипт для более удобной отправки логов:


```python
#!/usr/bin/env python3
"""
Скрипт для отправки логов в Loki через POST запросы
"""

import requests
import time
import json
from datetime import datetime

LOKI_URL = "http://localhost:3100/loki/api/v1/push"

def send_log_to_loki(message, job="python-app", level="INFO"):
    """Отправляет лог в Loki"""
    timestamp = str(int(time.time() * 1000000000))  # наносекунды
    
    payload = {
        "streams": [
            {
                "stream": {
                    "job": job,
                    "level": level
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
            print(f"✓ Лог отправлен: {message}")
        else:
            print(f"✗ Ошибка отправки: {response.status_code}")
    except Exception as e:
        print(f"✗ Ошибка: {e}")

def main():
    print("Отправка тестовых логов в Loki...")
    
    # Отправка различных типов логов
    send_log_to_loki("Приложение запущено", "app", "INFO")
    send_log_to_loki("Пользователь авторизован", "auth", "INFO")
    send_log_to_loki("Ошибка валидации данных", "validation", "ERROR")
    send_log_to_loki("Запрос к API выполнен", "api", "DEBUG")
    send_log_to_loki("Критическая ошибка системы", "system", "CRITICAL")
    
    print("\nЛоги отправлены!")
    print("Проверьте в Grafana: http://localhost:3000")
    print("Логин: admin, Пароль: admin")

if __name__ == "__main__":
    main()
```

