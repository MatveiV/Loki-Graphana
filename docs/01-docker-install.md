# Установка Docker на Ubuntu 24

## Требования

- Ubuntu 24.04 LTS
- Доступ по SSH с правами root

## Шаги установки

### 1. Обновить систему и установить зависимости

```bash
apt update && apt upgrade -y
apt install -y ca-certificates curl gnupg lsb-release
```

### 2. Добавить GPG ключ Docker

```bash
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
```

### 3. Добавить репозиторий Docker

```bash
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
  https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  tee /etc/apt/sources.list.d/docker.list > /dev/null

apt update
```

### 4. Установить Docker Engine и Docker Compose

```bash
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

### 5. Проверить установку

```bash
docker --version
docker compose version
```

Ожидаемый вывод:
```
Docker version 29.3.0, build 5927d80
Docker Compose version v5.1.0
```

## Автоматическая установка

Все шаги выше автоматизированы в скрипте `install_docker.sh`:

```bash
bash install_docker.sh
```

## Управление без sudo (опционально)

```bash
usermod -aG docker $USER
```

После этого нужно перелогиниться.
