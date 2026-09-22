from datetime import timedelta


async def format_time_delta(delta: timedelta) -> str:
    """Вычисляет количество дней, часов и минут."""
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60

    if delta.days:
        return f'{delta.days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'
