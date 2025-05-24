import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CallbackContext

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Обработчик команды /start
async def start_command(update: Update, context: CallbackContext):
    """Обработчик команды /start."""
    await update.message.reply_text(
        "👋 Привет! Я бот для скачивания видео с YouTube.\n\n"
        "🎬 Отправь мне ссылку на видео, и я помогу тебе скачать его в формате MP4.\n"
        "🔍 Также ты можешь использовать инлайн-режим для поиска видео: просто напиши @имя_бота и свой запрос.\n\n"
        "Для получения дополнительной информации используй команду /help."
    )

# Обработчик команды /help
async def help_command(update: Update, context: CallbackContext):
    """Обработчик команды /help."""
    await update.message.reply_text(
        "📖 Инструкция по использованию бота:\n\n"
        "1️⃣ Скачивание видео по ссылке:\n"
        "   - Просто отправь мне ссылку на YouTube видео\n"
        "   - Я предложу тебе выбрать качество видео\n"
        "   - После выбора качества я скачаю и отправлю тебе видео\n\n"
        "2️⃣ Поиск видео (инлайн-режим):\n"
        "   - Напиши @имя_бота и свой поисковый запрос в любом чате\n"
        "   - Выбери видео из результатов поиска\n"
        "   - Я предложу тебе скачать видео в разных качествах\n\n"
        "❗ Обрати внимание:\n"
        "   - Максимальный размер видео для отправки в Telegram: 50 МБ\n"
        "   - Поддерживается только формат MP4\n"
        "   - Некоторые видео могут быть недоступны для скачивания из-за ограничений YouTube\n\n"
        "Если у тебя возникли проблемы или вопросы, свяжись с разработчиком."
    )

# Обработчик для URL видео
async def url_handler(update: Update, context: CallbackContext):
    """Обработчик для URL видео."""
    from utils.youtube import is_youtube_url, get_video_info, filter_video_formats
    
    url = update.message.text
    
    # Проверяем, является ли сообщение ссылкой на YouTube
    if not is_youtube_url(url):
        await update.message.reply_text("Это не похоже на ссылку YouTube. Пожалуйста, отправь корректную ссылку на видео.")
        return
    
    # Отправляем сообщение о начале обработки
    processing_message = await update.message.reply_text("🔍 Получаю информацию о видео...")
    
    # Получаем информацию о видео
    video_info = await get_video_info(url)
    
    if not video_info:
        await processing_message.edit_text("❌ Не удалось получить информацию о видео. Возможно, видео недоступно или защищено.")
        return
    
    # Фильтруем форматы видео
    formats = filter_video_formats(video_info.get('formats', []))
    
    if not formats:
        await processing_message.edit_text("❌ Не найдены подходящие форматы для скачивания. Попробуйте другое видео.")
        return
    
    # Создаем клавиатуру с выбором качества
    keyboard = []
    for fmt in formats:
        display_name = fmt.get('display_name', 'Unknown')
        format_id = fmt.get('format_id', '')
        callback_data = f"download_{video_info['id']}_{format_id}"
        keyboard.append([InlineKeyboardButton(display_name, callback_data=callback_data)])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Сохраняем информацию о видео в контексте для использования в callback
    if 'video_info' not in context.bot_data:
        context.bot_data['video_info'] = {}
    context.bot_data['video_info'][video_info['id']] = {
        'url': url,
        'title': video_info['title'],
        'formats': {fmt['format_id']: fmt for fmt in formats}
    }
    
    # Отправляем сообщение с выбором качества
    await processing_message.edit_text(
        f"📹 <b>{video_info['title']}</b>\n\n"
        f"⏱ Длительность: {video_info['duration'] // 60}:{video_info['duration'] % 60:02d}\n\n"
        "Выберите качество видео для скачивания:",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )

# Обработчик callback-запросов для скачивания видео
async def download_callback(update: Update, context: CallbackContext):
    """Обработчик callback-запросов для скачивания видео."""
    from utils.youtube import download_video, cleanup_temp_files
    from config import TEMP_DIR, MAX_FILE_SIZE
    
    query = update.callback_query
    await query.answer()
    
    # Парсим callback_data
    _, video_id, format_id = query.data.split('_', 2)
    
    # Получаем информацию о видео из контекста
    if 'video_info' not in context.bot_data or video_id not in context.bot_data['video_info']:
        await query.edit_message_text("❌ Информация о видео устарела. Пожалуйста, отправьте ссылку снова.")
        return
    
    video_info = context.bot_data['video_info'][video_id]
    url = video_info['url']
    title = video_info['title']
    
    # Проверяем, есть ли выбранный формат
    if format_id not in video_info['formats']:
        await query.edit_message_text("❌ Выбранный формат недоступен. Пожалуйста, отправьте ссылку снова.")
        return
    
    # Создаем директорию для временных файлов, если она не существует
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    # Формируем путь для сохранения видео
    safe_title = "".join([c if c.isalnum() else "_" for c in title])
    output_path = os.path.join(TEMP_DIR, f"{safe_title}_{format_id}.mp4")
    
    # Отправляем сообщение о начале скачивания
    await query.edit_message_text(f"⏳ Скачиваю видео в качестве {video_info['formats'][format_id]['display_name']}...\n\nЭто может занять некоторое время.")
    
    # Скачиваем видео
    file_path = await download_video(url, format_id, output_path)
    
    if not file_path:
        await query.edit_message_text("❌ Не удалось скачать видео. Пожалуйста, попробуйте другое качество или видео.")
        return
    
    # Проверяем размер файла
    file_size = os.path.getsize(file_path)
    if file_size > MAX_FILE_SIZE:
        await query.edit_message_text(
            f"❌ Размер видео ({file_size / (1024 * 1024):.1f} МБ) превышает ограничение Telegram (50 МБ).\n\n"
            "Пожалуйста, выберите более низкое качество."
        )
        cleanup_temp_files(file_path)
        return
    
    # Отправляем видео
    await query.edit_message_text("📤 Отправляю видео...")
    
    try:
        with open(file_path, 'rb') as video_file:
            await context.bot.send_video(
                chat_id=update.effective_chat.id,
                video=video_file,
                caption=f"📹 {title}\n\n🔍 Качество: {video_info['formats'][format_id]['display_name']}",
                supports_streaming=True,
                timeout=120
            )
        await query.edit_message_text("✅ Видео успешно отправлено!")
    except Exception as e:
        logger.error(f"Ошибка при отправке видео: {e}")
        await query.edit_message_text(f"❌ Ошибка при отправке видео: {str(e)}")
    finally:
        # Удаляем временный файл
        cleanup_temp_files(file_path)
