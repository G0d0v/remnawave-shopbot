# Remnawave SHOP — 2.0.6 (godovwwq)

Наше обновление [CyberERROR/remnawave-shopbot](https://github.com/CyberERROR/remnawave-shopbot):
новая админка и WebApp, визуальный конструктор, исправления сессий и скорости, RollyPay.

Обновить уже работающую стандартную установку одной командой на сервере:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/G0d0v/remnawave-shopbot/v2.0.6/src/shop_bot/updater/install.sh)
```

Для другого имени контейнера добавьте `--container ИМЯ`, для проверки без установки — `--check`.
Установщик сохраняет код и SQLite, проверяет SHA-256 и тесты, обновляет только `shop_bot`
и перезапускает только контейнер бота. При ошибке запуска возвращает старый код.
Рабочие `.env`, данные, Dockerfile, compose и nginx не заменяются.

Требования: Linux, bash, curl, Python 3.8+ на хосте, доступ к Docker;
работающий контейнер Python 3.11+ с зависимостями upstream и writable bind mount исходников.
Это обновление существующей установки; для первого запуска сначала установите upstream.
Обновление не меняет Git remote. Не запускайте поверх него штатное обновление upstream,
иначе наши изменения могут быть заменены.

Все рабочие изменения размещены внутри `src/shop_bot` и переносятся этой папкой.
Локальные `.dev`, БД, логи и секреты не входят в выпуск. RollyPay по умолчанию выключен.

- [Полное описание всех изменений и установки](src/shop_bot/RELEASE-2.0.6.md)
- [Релиз и проверяемый ZIP обновления](https://github.com/G0d0v/remnawave-shopbot/releases/tag/v2.0.6)
- [Исходная инструкция CyberERROR](README-upstream.md)
- [Настройка RollyPay и ограничения обработки возвратов](src/shop_bot/UPDATE-2.0.2.md)

Автор доработок: **godovwwq**. Исходный проект: **CyberERROR**, лицензия MIT сохранена.
