# Развёртывание Loki + Grafana

## Структура файлов

```
LokiGrafana/
├── docker-compose.yml
├── loki-config.yaml
└── grafana-datasource.json
```

## docker-compose.yml

```yaml
version: "3.8"

networks:
  loki_net:

services:
  loki:
    image: grafana/loki:2.9.4
    container_name: loki
    ports:
      - "3100:3100"
    volumes:
      - ./loki-config.yaml:/etc/loki/local-config.yaml
      - loki_data:/loki
    command: -config.file=/etc/loki/local-config.yaml
    networks:
      - loki_net
    restart: unless-stopped

  grafana:
    image: grafana/grafana:10.4.2
    container_name: grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_USER=admin
      - GF_SECURITY_ADMIN_PASSWORD=admin123
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana-datasource.json:/etc/grafana/provisioning/datasources/loki.json
    depends_on:
      - loki
    networks:
      - loki_net
    restart: unless-stopped

volumes:
  loki_data:
  grafana_data:
```

## loki-config.yaml

Ключевые моменты конфигурации:

- `auth_enabled: false` — без аутентификации (для dev/test)
- `common.path_prefix: /loki` — все данные в одной директории внутри volume
- `store: tsdb` — современный движок индексов (вместо устаревшего boltdb-shipper)
- `schema: v12` — актуальная версия схемы

```yaml
auth_enabled: false

server:
  http_listen_port: 3100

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

schema_config:
  configs:
    - from: 2020-10-24
      store: tsdb
      object_store: filesystem
      schema: v12
      index:
        prefix: index_
        period: 24h

limits_config:
  reject_old_samples: true
  reject_old_samples_max_age: 168h
```

## grafana-datasource.json

Файл автоматически подключает Loki как datasource при старте Grafana.
Grafana обращается к Loki по имени сервиса `loki` внутри Docker-сети.

```json
{
  "apiVersion": 1,
  "datasources": [
    {
      "name": "Loki",
      "type": "loki",
      "access": "proxy",
      "url": "http://loki:3100",
      "isDefault": true,
      "editable": true
    }
  ]
}
```

## Запуск

```bash
cd LokiGrafana
docker compose up -d
```

## Проверка статуса

```bash
docker compose ps
```

```
NAME      IMAGE                    STATUS    PORTS
grafana   grafana/grafana:10.4.2   Up        0.0.0.0:3000->3000/tcp
loki      grafana/loki:2.9.4       Up        0.0.0.0:3100->3100/tcp
```

## Проверка логов Loki

```bash
docker logs loki --tail 20
```

Признак успешного запуска: `msg="Loki started"` без строк `level=error`.

## Частые проблемы

### permission denied при создании /wal

Возникает при использовании старого конфига с `boltdb-shipper`. Решение — использовать `tsdb` и `common.path_prefix` как в конфиге выше.

### Data source connected, but no labels

Loki запустился, но логи ещё не поступали. Запустите `crypto_app.py` и подождите несколько секунд.

## Отправка тестового лога вручную

```bash
curl -X POST http://localhost:3100/loki/api/v1/push \
  -H "Content-Type: application/json" \
  -d '{
    "streams": [{
      "stream": {"app": "test"},
      "values": [["'$(date +%s%N)'", "hello loki"]]
    }]
  }'
```

Успешный ответ — HTTP 204 (пустое тело).
