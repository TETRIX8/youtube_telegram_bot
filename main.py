import os
import logging
import asyncio
from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, InlineQueryHandler, filters

# Импортируем обработчики
from handlers.commands import start_command, help_command, url_handler, download_callback
from handlers.inline import inline_query, select_video_callback

# Импортируем конфигурацию
from config import BOT_TOKEN, TEMP_DIR

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def setup_commands(application):
    """Настраивает команды бота для отображения в меню."""
    commands = [
        BotCommand("start", "Запустить бота"),
        BotCommand("help", "Показать справку по использованию")
    ]
    await application.bot.set_my_commands(commands)

async def main():
    """Основная функция для запуска бота."""
    # Создаем директорию для временных файлов, если она не существует
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    # Создаем экземпляр приложения
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Регистрируем обработчик для URL
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, url_handler))
    
    # Регистрируем обработчики callback-запросов
    application.add_handler(CallbackQueryHandler(download_callback, pattern="^download_"))
    application.add_handler(CallbackQueryHandler(select_video_callback, pattern="^select_"))
    
    # Регистрируем обработчик инлайн-запросов
    application.add_handler(InlineQueryHandler(inline_query))
    
    # Настраиваем команды бота
    await setup_commands(application)
    
    # Запускаем бота
    await application.initialize()
    await application.start()
    await application.updater.start_polling()
    
    logger.info("Бот запущен!")
    
    # Держим бота запущенным до прерывания
    try:
        await application.updater.start_polling()
        await asyncio.Future()  # Бесконечное ожидание
    except (KeyboardInterrupt, SystemExit):
        logger.info("Завершение работы бота...")
    finally:
        await application.stop()
        await application.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
