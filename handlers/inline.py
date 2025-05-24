import logging
from telegram import Update, InlineQueryResultArticle, InputTextMessageContent, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import CallbackContext
from uuid import uuid4

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Обработчик инлайн-запросов
async def inline_query(update: Update, context: CallbackContext):
    """Обработчик инлайн-запросов для поиска видео."""
    from utils.youtube import search_youtube_videos
    from config import INLINE_CACHE_TIME
    
    query = update.inline_query.query
    
    if not query:
        return
    
    # Отправляем запрос на поиск видео
    results = await search_youtube_videos(query)
    
    # Формируем результаты для инлайн-режима
    inline_results = []
    for video in results:
        video_id = video.get('id')
        title = video.get('title', 'Без названия')
        thumbnail = video.get('thumbnail')
        duration = video.get('duration', 0)
        channel = video.get('channel', 'Unknown')
        
        # Формируем текст описания
        description = f"⏱ {duration // 60}:{duration % 60:02d} | 📺 {channel}"
        
        # Создаем клавиатуру для выбора качества после выбора видео
        keyboard = [
            [InlineKeyboardButton("Скачать видео", callback_data=f"select_{video_id}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Формируем текст сообщения, которое будет отправлено при выборе результата
        content = InputTextMessageContent(
            message_text=f"🎬 <b>{title}</b>\n\n"
                        f"⏱ Длительность: {duration // 60}:{duration % 60:02d}\n"
                        f"📺 Канал: {channel}\n\n"
                        f"🔗 https://www.youtube.com/watch?v={video_id}",
            parse_mode='HTML'
        )
        
        # Добавляем результат в список
        inline_results.append(
            InlineQueryResultArticle(
                id=str(uuid4()),
                title=title,
                description=description,
                thumb_url=thumbnail,
                input_message_content=content,
                reply_markup=reply_markup
            )
        )
    
    # Отправляем результаты
    await update.inline_query.answer(inline_results, cache_time=INLINE_CACHE_TIME)

# Обработчик callback-запросов для выбора видео из инлайн-результатов
async def select_video_callback(update: Update, context: CallbackContext):
    """Обработчик callback-запросов для выбора видео из инлайн-результатов."""
    from utils.youtube import get_video_info, filter_video_formats
    
    query = update.callback_query
    await query.answer()
    
    # Парсим callback_data
    _, video_id = query.data.split('_', 1)
    
    # Формируем URL видео
    url = f"https://www.youtube.com/watch?v={video_id}"
    
    # Отправляем сообщение о начале обработки
    await query.edit_message_text(
        text=query.message.text + "\n\n🔍 Получаю информацию о видео...",
        parse_mode='HTML'
    )
    
    # Получаем информацию о видео
    video_info = await get_video_info(url)
    
    if not video_info:
        await query.edit_message_text(
            text=query.message.text + "\n\n❌ Не удалось получить информацию о видео.",
            parse_mode='HTML'
        )
        return
    
    # Фильтруем форматы видео
    formats = filter_video_formats(video_info.get('formats', []))
    
    if not formats:
        await query.edit_message_text(
            text=query.message.text + "\n\n❌ Не найдены подходящие форматы для скачивания.",
            parse_mode='HTML'
        )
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
    await query.edit_message_text(
        text=query.message.text + "\n\nВыберите качество видео для скачивания:",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )
