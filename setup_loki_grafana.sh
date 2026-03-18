#!/bin/bash
set -e

# Шаг 1-2: Обновление системы и пакеты для Docker
apt update && apt upgrade -y
apt install -y ca-certificates curl gnupg lsb-release

# Шаг 3: GPG ключ Docker
mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Шаг 4: Репозиторий Docker
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | \
  tee /etc/apt/sources.list.d/docker.list > /dev/null
apt update

# Шаг 5: Docker Engine (если не установлен)
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Шаг 6: Создаём директорию и файлы
mkdir -p /root/LokiGrafana

# loki-config.yaml
cat > /root/LokiGrafana/loki-config.yaml << 'EOF'
auth_enabled: false

server:
  http_listen_port: 3100

ingester:
  lifecycler:
    address: 127.0.0.1
    ring:
      kvstore:
        store: inmemory
      replication_factor: 1
    final_sleep: 0s
  chunk_idle_period: 5m
  chunk_retain_period: 30s

schema_config:
  configs:
    - from: 2020-10-24
      store: boltdb-shipper
      object_store: filesystem
      schema: v11
      index:
        prefix: index_
        period: 24h

storage_config:
  boltdb_shipper:
    active_index_directory: /loki/index
    cache_location: /loki/index_cache
    shared_store: filesystem
  filesystem:
    directory: /loki/chunks

limits_config:
  reject_old_samples: true
  reject_old_samples_max_age: 168h

compactor:
  working_directory: /loki/compactor
  shared_store: filesystem
EOF

# grafana-datasource.json
cat > /root/LokiGrafana/grafana-datasource.json << 'EOF'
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
EOF

# docker-compose.yml
cat > /root/LokiGrafana/docker-compose.yml << 'EOF'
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
EOF

echo "=== Файлы созданы ==="
ls -la /root/LokiGrafana/

# Шаг 8: Запуск Docker Compose
cd /root/LokiGrafana
docker compose up -d

echo ""
echo "=== Статус контейнеров ==="
docker compose ps
