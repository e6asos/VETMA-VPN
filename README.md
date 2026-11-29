# VETMA VPN

Автоматически обновляемые подписки для Happ: обычные серверы и отдельный пул серверов-кандидатов для сетей с ограничениями.

## Подписки

- `subscriptions/regular.txt` — ручной список обычных серверов.
- `subscriptions/regular-auto.json` — единый профиль Happ с авто выбором по задержке.
- `subscriptions/whitelist.txt` — ручной список серверов белого списка.
- `subscriptions/whitelist-auto.json` — отдельный профиль авто выбора белого списка.

## Важно

Публичные серверы принадлежат третьим лицам. Их доступность может меняться; проект регулярно проверяет узлы и не публикует обновление, если проверка не прошла. Проверка из GitHub Actions не гарантирует обход ограничений у каждого оператора и в каждой стране.

## Автоматизация

GitHub Actions собирает, проверяет и публикует подписки. Ручные и AUTO-пулы независимы.

## Прямые ссылки для Happ

- Обычная подписка: https://raw.githubusercontent.com/e6asos/VETMA-VPN/main/subscriptions/regular.txt
- Обычный AUTO: https://raw.githubusercontent.com/e6asos/VETMA-VPN/main/subscriptions/regular-auto.json
- Белый список: https://raw.githubusercontent.com/e6asos/VETMA-VPN/main/subscriptions/whitelist.txt
- AUTO белого списка: https://raw.githubusercontent.com/e6asos/VETMA-VPN/main/subscriptions/whitelist-auto.json

Названия узлов намеренно короткие и последовательные. Happ может показывать географические флаги отдельно от названия, если определяет геолокацию сервера.
