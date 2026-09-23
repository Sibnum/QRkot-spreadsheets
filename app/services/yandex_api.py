from datetime import datetime, timedelta

from app.core.config import settings


async def format_time_delta(delta: timedelta) -> str:
    """Вычисляет количество дней, часов и минут."""
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60

    if delta.days:
        return f'{delta.days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


def generate_report_filename() -> str:
    """Генерирует имя .xlsx-файла, используя формат отчёта."""
    now_date_time = datetime.now().strftime(settings.report_format)
    safe_filename = f'Отчёт_{now_date_time}'
    return safe_filename


async def create_simple_report():