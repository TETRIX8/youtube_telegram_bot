# YouTube-бот для Telegram

Братья, сделал загрузку роликов прямо в Telegram. Можно искать через инлайн-режим и выбирать качество видео.

`#telegram` `#youtube` `#видео`

## Возможности

- Скачивание видео с YouTube в формате MP4
- Выбор качества видео
- Инлайн-поиск видео на YouTube
- Обработка ошибок и ограничений Telegram/YouTube

## Требования

- Python 3.8+
- python-telegram-bot
- yt-dlp
- python-dotenv

## Установка

1. Клонируйте репозиторий или распакуйте архив с кодом:
```bash
git clone https://github.com/yourusername/youtube-telegram-bot.git
cd youtube-telegram-bot
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Настройте токен бота:

Вы можете настроить токен бота одним из двух способов:
- Создайте файл `.env` в корневой директории проекта и добавьте в него строку:
  ```
  BOT_TOKEN=ваш_токен_бота
  ```
- Или оставьте токен в файле `config.py` (не рекомендуется для продакшена)

## Запуск

```bash
python main.py
```

## Использование

### Скачивание видео по ссылке

1. Отправьте боту ссылку на YouTube видео
2. Бот предложит выбрать качество видео
3. После выбора качества бот скачает и отправит вам видео

### Поиск видео (инлайн-режим)

1. В любом чате введите `@имя_вашего_бота запрос`
2. Выберите видео из результатов поиска
3. Бот предложит скачать видео в разных качествах

## Структура проекта

```
youtube_telegram_bot/
├── main.py                 # Основной файл запуска бота
├── config.py               # Конфигурация (токен, настройки)
├── requirements.txt        # Зависимости проекта
├── README.md               # Документация по использованию
├── utils/
│   ├── __init__.py
│   └── youtube.py          # Функции для работы с YouTube
└── handlers/
    ├── __init__.py
    ├── commands.py         # Обработчики команд
    └── inline.py           # Обработчики инлайн-запросов
```

## Ограничения

- Максимальный размер видео для отправки в Telegram: 50 МБ
- Некоторые видео могут быть недоступны для скачивания из-за ограничений YouTube

## Развертывание на сервере

Для долгосрочного запуска бота рекомендуется использовать systemd или screen/tmux:

### Использование systemd

1. Создайте файл службы:
```bash
sudo nano /etc/systemd/system/youtube-bot.service
```

2. Добавьте следующее содержимое (замените пути на ваши):
```
[Unit]
Description=YouTube Telegram Bot
After=network.target

[Service]
User=your_username
WorkingDirectory=/path/to/youtube_telegram_bot
ExecStart=/usr/bin/python3 /path/to/youtube_telegram_bot/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

3. Включите и запустите службу:
```bash
sudo systemctl enable youtube-bot
sudo systemctl start youtube-bot
```

### Использование screen

1. Установите screen:
```bash
sudo apt-get install screen
```

2. Создайте новую сессию:
```bash
screen -S youtube-bot
```

3. Перейдите в директорию с ботом и запустите его:
```bash
cd /path/to/youtube_telegram_bot
python main.py
```

4. Отключитесь от сессии, нажав `Ctrl+A`, а затем `D`
5. Чтобы вернуться к сессии, используйте:
```bash
screen -r youtube-bot
```
