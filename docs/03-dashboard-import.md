# Импорт дашборда в Grafana

## Открыть Grafana

```
http://<server-ip>:3000
Логин:  admin
Пароль: admin123
```

## Проверить подключение Loki

1. Меню слева → Connections → Data sources
2. Нажать на "Loki"
3. Прокрутить вниз → кнопка "Save & test"
4. Должно появиться: `Data source successfully connected`

## Импортировать дашборд

1. Меню слева → Dashboards → New → Import
2. Нажать "Upload dashboard JSON file" и выбрать `grafana_dashboard.json`
   — или вставить содержимое файла в текстовое поле
3. В поле datasource выбрать "Loki"
4. Нажать Import

## Состав дашборда

### Панель 1 — Recent Logs (таблица логов)

- Тип: Logs
- Запрос: `{app="my_app"}`
- Показывает все входящие логи с метками, временем и уровнем
- Сортировка: новые сверху

### Панель 2 — Log Level Distribution (круговая диаграмма)

- Тип: Pie chart
- Запрос: `sum by (level) (count_over_time({app="my_app"}[$__range]))`
- Показывает соотношение info / warn / error за выбранный период

### Панель 3 — Events by Type (donut-диаграмма)

- Тип: Pie chart (donut)
- Запрос: `sum by (event) (count_over_time({app="my_app", event=~".+"}[$__range]))`
- Показывает распределение по типам событий: price_feed, order, wallet, auth

## Настройка временного диапазона

В правом верхнем углу дашборда выбрать диапазон, например `Last 1 hour`.
Дашборд обновляется автоматически каждые 10 секунд.

## LogQL — основные запросы

Посмотреть все логи приложения:
```logql
{app="my_app"}
```

Только ошибки:
```logql
{app="my_app", level="error"}
```

Только ордера:
```logql
{app="my_app", event="order"}
```

Поиск по тексту:
```logql
{app="my_app"} |= "FAILED"
```

Количество ошибок за последний час:
```logql
count_over_time({app="my_app", level="error"}[1h])
```
