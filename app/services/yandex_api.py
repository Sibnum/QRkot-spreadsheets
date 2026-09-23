import io
import xlsxwriter

from datetime import datetime, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient
from app.models.charity_project import CharityProject


def format_time_delta(delta: timedelta) -> str:
    """Вычисляет количество дней, часов и минут."""
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60

    if delta.days:
        return f'{delta.days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


def generate_report_filename() -> str:
    """Генерирует имя .xlsx-файла, используя формат отчёта."""
    now_date_time = datetime.now().strftime(settings.report_format)
    safe_filename = f'Отчёт от {now_date_time}'
    return safe_filename


async def create_simple_report(
        session: AsyncSession,
        yandex_client: YandexDiskClient,
):
    """Формирует отчёт по закрытым проектам и загружает его на Яндекс Диск."""
    result_data = await session.execute(
        select(CharityProject).where(CharityProject.fully_invested.is_(True))
    )
    closed_projects = result_data.scalars().all()

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Отчёт')

    title_format = workbook.add_format({'bold': True, 'font_size': 14})
    header_format = workbook.add_format(
        {
            'bold': True,
            'bg_color': '#2F75B5',
            'font_color': 'white',
            'border': 1,
            'align': 'center'
        }
    )
    cell_format = workbook.add_format({'border': 1, 'align': 'center'})

    report_filename = generate_report_filename()
    worksheet.merge_range('A1:C1', report_filename, title_format)
    headers = ('Название проекта', 'Время сбора', 'Описание')
    for col, header in enumerate(headers):
        worksheet.write(1, col, header, header_format)

    for row_num, project in enumerate(closed_projects, start=2):
        worksheet.write(row_num, 0, project.name, cell_format)
        duration = format_time_delta(
            project.close_date - project.create_date
        )
        worksheet.write(row_num, 1, duration, cell_format)
        worksheet.write(row_num, 2, project.description, cell_format)

    total_row = len(closed_projects) + 2
    total_closed_project = len(closed_projects)
    worksheet.merge_range(
        total_row,
        0,
        total_row,
        1,
        f'Итого проектов: {total_closed_project}',
        header_format
    )
    worksheet.write(total_row, 2, len(closed_projects), header_format)

    workbook.close()

    upload_url, file_path = await yandex_client.create_excel_file(report_filename)
    await yandex_client.upload_file(upload_url, output.getvalue())
    return await yandex_client.publish_file(file_path)