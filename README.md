# Loki + Grafana — Система логирования для крипто-приложения

Проект демонстрирует полный стек централизованного логирования: Loki принимает логи через HTTP POST, Grafana визуализирует их в реальном времени. В качестве источника логов — эмулятор крипто-бэкенда на Python.

![Grafana Dashboard](Screnshot%20Graphana%20Loki.png)

---

## Стек

- **Grafana Loki 2.9.4** — хранилище логов
- **Grafana 10.4.2** — визуализация
- **Docker + Docker Compose** — оркестрация
- **Python 3** — эмулятор приложения (push логов через HTTP)

---

## Структура проекта

```
.
├── LokiGrafana/
│   ├── docker-compose.yml        # Запуск Loki + Grafana
│   ├── loki-config.yaml          # Конфигурация Loki
│   └── grafana-datasource.json   # Автоподключение Loki в Grafana
├── crypto_app.py                 # Эмулятор крипто-бэкенда
├── grafana_dashboard.json        # JSON дашборд для импорта в Grafana
├── install_docker.sh             # Скрипт установки Docker
├── setup_loki_grafana.sh         # Скрипт полного развёртывания
└── docs/
    ├── 01-docker-install.md      # Установка Docker на Ubuntu 24
    ├── 02-loki-grafana-setup.md  # Развёртывание Loki + Grafana
    ├── 03-dashboard-import.md    # Импорт дашборда в Grafana
    └── 04-crypto-app.md          # Описание приложения-эмулятора
```

---

## Быстрый старт

### 1. Установить Docker

```bash
bash install_docker.sh
```

### 2. Запустить Loki + Grafana

```bash
cd LokiGrafana
docker compose up -d
```

### 3. Запустить эмулятор

```bash
pip install requests
python3 crypto_app.py
```

### 4. Открыть Grafana

```
http://<server-ip>:3000
Логин: admin
Пароль: admin123
```

Импортировать `grafana_dashboard.json` через Dashboards → New → Import.

---

## Документация

| Файл | Описание |
|------|----------|
| [Установка Docker](docs/01-docker-install.md) | Пошаговая установка Docker на Ubuntu 24 |
| [Loki + Grafana](docs/02-loki-grafana-setup.md) | Развёртывание и настройка стека |
| [Импорт дашборда](docs/03-dashboard-import.md) | Создание дашборда в Grafana |
| [Крипто-приложение](docs/04-crypto-app.md) | Описание эмулятора и формат логов |
