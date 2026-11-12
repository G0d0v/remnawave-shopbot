<div align="center">

<img src="docs/media/cover.svg" width="100%" alt="Remnawave SHOP — админка и Telegram WebApp с визуальным конструктором" />

<br />

[![Релиз](https://img.shields.io/github/v/release/G0d0v/remnawave-shopbot?style=flat-square&label=release&color=b7bdcf)](https://github.com/G0d0v/remnawave-shopbot/releases/latest)
[![Загрузки](https://img.shields.io/github/downloads/G0d0v/remnawave-shopbot/total?style=flat-square&label=downloads&color=9ca3af)](https://github.com/G0d0v/remnawave-shopbot/releases)
[![Python](https://img.shields.io/badge/Python-3.11%2B-9ca3af?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Лицензия](https://img.shields.io/github/license/G0d0v/remnawave-shopbot?style=flat-square&color=9ca3af)](LICENSE)
[![Stars](https://img.shields.io/github/stars/G0d0v/remnawave-shopbot?style=flat-square&color=b7bdcf)](https://github.com/G0d0v/remnawave-shopbot/stargazers)

### Ваш VPN-сервис — с собственным интерфейсом

Новая админка, Telegram WebApp и конструктор оформления.<br />
Меняйте темы, тексты, приложения и анимированные иконки прямо из панели.

**[Установить обновление](#-обновление-одной-командой)** · **[Посмотреть интерфейс](#-интерфейс)** · **[Возможности](#-что-внутри)** · **[Описание релиза](src/shop_bot/RELEASE-2.0.6.md)**

</div>

---

## ✨ Что внутри

<table>
<tr>
<td width="50%" valign="top">

### Панель управления

Графитовый интерфейс, светлая и тёмная темы, новая сводка, удобная навигация.
Пользователи, ключи, тарифы и платежи остаются под рукой.

</td>
<td width="50%" valign="top">

### Telegram WebApp

Главная, ключи, тарифы, поддержка и профиль. Автоматический вход по Telegram-сессии,
покупка и продление, подключение устройств и сохранение входа после обновления страницы.

</td>
</tr>
<tr>
<td valign="top">

### Конструктор без кода

14 тем, 15 вариантов шрифта, свои цвета, фон, тексты, логотип, кнопки,
приложения и анимации. Живое превью, черновики и история публикаций.

</td>
<td valign="top">

### RollyPay и прежние оплаты

Новый шлюз RollyPay, настройка названий кнопок, тестовый режим и журнал заказов.
Существующие способы оплаты исходного проекта сохранены.

</td>
</tr>
</table>

## 🖼️ Интерфейс

Сохранённые снимки демонстрационной сборки редизайна. Отдельные детали меню
в релизе 2.0.6 изменились. Показанные значения — демоданные; название, логотип
и оформление можно настроить под свой сервис.

### Конструктор WebApp

<a href="docs/media/webapp-editor.jpg"><img src="docs/media/webapp-editor.jpg" width="100%" alt="Демосборка: конструктор WebApp, выбор темы и живой предпросмотр в админке" /></a>

### WebApp на телефоне

<table>
<tr>
<td width="33%" align="center"><a href="docs/media/webapp-keys.jpg"><img src="docs/media/webapp-keys.jpg" width="280" alt="WebApp: ключи пользователя в демонстрационном оформлении" /></a></td>
<td width="33%" align="center"><a href="docs/media/webapp-plans.jpg"><img src="docs/media/webapp-plans.jpg" width="280" alt="WebApp: выбор тарифа в демонстрационном оформлении" /></a></td>
<td width="33%" align="center"><a href="docs/media/webapp-help.jpg"><img src="docs/media/webapp-help.jpg" width="280" alt="WebApp: обращения в поддержку в демонстрационном оформлении" /></a></td>
</tr>
<tr><td align="center">Ключи</td><td align="center">Тарифы</td><td align="center">Поддержка</td></tr>
</table>

## 🚀 Обновление одной командой

Уже пользуетесь **[CyberERROR/remnawave-shopbot](https://github.com/CyberERROR/remnawave-shopbot)**?
Запустите на своём Linux-сервере:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/G0d0v/remnawave-shopbot/v2.0.6/src/shop_bot/updater/install.sh)
```

Установщик найдёт работающий контейнер `remnawave-shopbot`, проверит архив и тесты,
сохранит исходники и SQLite, обновит `shop_bot` и перезапустит только бота.
При ошибке запуска вернёт прежний код. База, `.env`, Dockerfile, compose и nginx
сохраняются. Путь к резервной копии появится в терминале.

<details>
<summary><b>Другое имя контейнера или проверка без установки</b></summary>

Для нестандартного имени контейнера:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/G0d0v/remnawave-shopbot/v2.0.6/src/shop_bot/updater/install.sh) --container ИМЯ_КОНТЕЙНЕРА
```

Проверить совместимость, ничего не изменяя:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/G0d0v/remnawave-shopbot/v2.0.6/src/shop_bot/updater/install.sh) --check
```

</details>

| Требование | Значение |
| :--- | :--- |
| Сервер | Linux, bash, curl, доступ к Docker |
| Python на хосте | 3.8+ |
| Python в контейнере | 3.11+, зависимости исходного проекта |
| Исходники | Writable bind mount, как в стандартном compose CyberERROR |
| Новые зависимости | Не требуются |

Это обновление существующего бота. Для первого запуска сначала используйте
[исходную инструкцию установки](README-upstream.md), затем выполните команду выше.
Образ без подключённых исходников автоматически не изменяется.

> [!IMPORTANT]
> После установки не запускайте штатное обновление из репозитория CyberERROR поверх
> этого кода — оно может заменить наши доработки. Установщик не меняет Git remote.
> Индивидуальные изменения внутри `shop_bot` сохраняются в резервной копии;
> объединять их с новой версией нужно вручную.

## 🎨 Настройте сервис под себя

В админке откройте **WebApp → Конструктор** (`/webapp-design`).

| Что менять | Что доступно |
| :--- | :--- |
| Бренд | Название сервиса, логотип, тексты и ссылки |
| Оформление | 14 тем, цвета, фон, прозрачность, скругления и отступы |
| Типографика | 15 вариантов шрифта, локальные гарнитуры, размер текста |
| Экраны | Блоки, кнопки, навигация и предложения |
| Подключение | Приложения по ОС, ссылки импорта и инструкции |
| Иконки | Набор SVG, собственные SVG path и анимации |
| Публикация | Превью, черновик, 20 версий истории, импорт и экспорт |

Изменения сразу видны в превью. Пользователи увидят их после публикации.
По умолчанию админка называется **Remnawave SHOP**, WebApp — **Remnawave Control**.

## 💳 RollyPay

В **Настройки → Оплата** укажите API-ключ и `signing_secret`, выберите метод оплаты
и настройте название кнопки. В кассе задайте адрес уведомлений:

```text
https://ДОМЕН_АДМИНКИ/rollypay-webhook
```

RollyPay выключен по умолчанию. Перед включением проверьте тестовый режим.
Тестовые платежи не пополняют реальный баланс и не выдают подписку.
Возвраты, чарджбеки и неоднозначная выдача требуют ручной проверки.

[Настройка, обработка событий и ограничения →](src/shop_bot/UPDATE-2.0.2.md)

## 📚 Документация

| Материал | Содержание |
| :--- | :--- |
| [Все изменения 2.0.6 (godovwwq)](src/shop_bot/RELEASE-2.0.6.md) | Накопительное описание обновления и совместимость |
| [Скачать релиз](https://github.com/G0d0v/remnawave-shopbot/releases/tag/v2.0.6) | ZIP, manifest и SHA-256 |
| [Первоначальный редизайн](src/shop_bot/UPDATE-2.0.md) | Визуальная система и перенос папкой |
| [Сессии и производительность](src/shop_bot/UPDATE-2.0.1.md) | Вход, сохранение настроек и загрузка |
| [RollyPay и оформление](src/shop_bot/UPDATE-2.0.2.md) | Подключение кассы, журнал и темы |
| [Документация исходного проекта](README-upstream.md) | Первая установка и существующие функции |

Обновление проверено **58 Python-тестами**, DOM-сценариями и установкой поверх
актуального upstream с сохранением пользователя, баланса и названия сервиса.
Реальные платежи в ходе этих проверок не выполнялись.

---

<div align="center">

**Remnawave SHOP · godovwwq edition**

Доработки: [G0d0v / godovwwq](https://github.com/G0d0v).<br />
Основано на [CyberERROR/remnawave-shopbot](https://github.com/CyberERROR/remnawave-shopbot).<br />
Лицензия [MIT](LICENSE). Авторство исходного проекта сохранено.

</div>
