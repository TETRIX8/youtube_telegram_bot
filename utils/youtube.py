import os
import logging
import asyncio
from yt_dlp import YoutubeDL
from urllib.parse import urlparse, parse_qs

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Функция для проверки, является ли URL ссылкой на YouTube
def is_youtube_url(url):
    """Проверяет, является ли URL ссылкой на YouTube."""
    parsed_url = urlparse(url)
    if 'youtube.com' in parsed_url.netloc or 'youtu.be' in parsed_url.netloc:
        return True
    return False

# Функция для получения информации о видео
async def get_video_info(url):
    """Получает информацию о видео по URL."""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'format': 'best',
    }
    
    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'id': info.get('id'),
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'duration': info.get('duration'),
                'formats': [
                    {
                        'format_id': f.get('format_id'),
                        'ext': f.get('ext'),
                        'resolution': f"{f.get('width', 'N/A')}x{f.get('height', 'N/A')}",
                        'filesize': f.get('filesize'),
                        'format_note': f.get('format_note', ''),
                    }
                    for f in info.get('formats', [])
                    if f.get('ext') == 'mp4' and f.get('acodec') != 'none' and f.get('vcodec') != 'none'
                ]
            }
    except Exception as e:
        logger.error(f"Ошибка при получении информации о видео: {e}")
        return None

# Функция для фильтрации форматов видео
def filter_video_formats(formats):
    """Фильтрует форматы видео, оставляя только MP4 с разными разрешениями."""
    # Словарь для хранения уникальных разрешений
    unique_resolutions = {}
    
    for fmt in formats:
        resolution = fmt.get('resolution', '')
        height = resolution.split('x')[-1] if 'x' in resolution else '0'
        
        # Пропускаем форматы без разрешения или с неизвестным разрешением
        if height == 'N/A' or not height.isdigit():
            continue
            
        height = int(height)
        
        # Сохраняем только форматы с наибольшим размером файла для каждого разрешения
        if height not in unique_resolutions or fmt.get('filesize', 0) > unique_resolutions[height].get('filesize', 0):
            unique_resolutions[height] = fmt
    
    # Сортируем по разрешению (от высокого к низкому)
    sorted_formats = sorted(unique_resolutions.values(), 
                           key=lambda x: int(x['resolution'].split('x')[-1]) if 'x' in x['resolution'] and x['resolution'].split('x')[-1].isdigit() else 0, 
                           reverse=True)
    
    # Добавляем понятные названия для пользователя
    for fmt in sorted_formats:
        height = fmt['resolution'].split('x')[-1] if 'x' in fmt['resolution'] else 'Unknown'
        if height.isdigit():
            fmt['display_name'] = f"{height}p"
        else:
            fmt['display_name'] = "Unknown quality"
    
    return sorted_formats

# Функция для скачивания видео
async def download_video(url, format_id, output_path):
    """Скачивает видео по URL с указанным форматом."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    ydl_opts = {
        'format': format_id,
        'outtmpl': output_path,
        'quiet': False,
        'no_warnings': True,
    }
    
    try:
        # Запускаем скачивание в отдельном потоке, чтобы не блокировать основной поток
        loop = asyncio.get_event_loop()
        with YoutubeDL(ydl_opts) as ydl:
            await loop.run_in_executor(None, lambda: ydl.download([url]))
        
        # Проверяем, что файл был скачан
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return output_path
        else:
            logger.error(f"Файл не был скачан или имеет нулевой размер: {output_path}")
            return None
    except Exception as e:
        logger.error(f"Ошибка при скачивании видео: {e}")
        return None

# Функция для поиска видео на YouTube
async def search_youtube_videos(query, max_results=10):
    """Ищет видео на YouTube по запросу."""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'extract_flat': True,
        'format': 'best',
    }
    
    try:
        with YoutubeDL(ydl_opts) as ydl:
            # Формируем URL для поиска
            search_url = f"ytsearch{max_results}:{query}"
            info = ydl.extract_info(search_url, download=False)
            
            results = []
            for entry in info.get('entries', []):
                results.append({
                    'id': entry.get('id'),
                    'title': entry.get('title'),
                    'url': f"https://www.youtube.com/watch?v={entry.get('id')}",
                    'thumbnail': entry.get('thumbnails', [{}])[0].get('url') if entry.get('thumbnails') else None,
                    'duration': entry.get('duration'),
                    'channel': entry.get('channel', entry.get('uploader', 'Unknown')),
                })
            
            return results
    except Exception as e:
        logger.error(f"Ошибка при поиске видео: {e}")
        return []

# Функция для очистки временных файлов
def cleanup_temp_files(file_path):
    """Удаляет временный файл."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Удален временный файл: {file_path}")
    except Exception as e:
        logger.error(f"Ошибка при удалении временного файла: {e}")
