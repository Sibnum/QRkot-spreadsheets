"""Эндпоинты для создания отчётов на Яндекс Диске."""
from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClient, get_yandex_client
from app.crud import charity_project_crud
from app.services.yandex_api import create_simple_report

router = APIRouter()


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать отчёт на Яндекс Диске',
    description="""
    Создаёт .xlsx-файл с отчётом по проектам.

    Файл сохраняется на Яндекс Диске в папке "QRKot Reports"
    и становится доступен по публичной ссылке.

    Требуются права суперпользователя.
    """
)
async def get_report(
    session: AsyncSession = Depends(get_async_session),
    yandex_client: YandexDiskClient = Depends(get_yandex_client)
):
    """Формирует отчёт по закрытым проектам и возвращает публичную ссылку."""
    closed_projects = await (
        charity_project_crud.get_projects_by_completion_rate(session)
    )
    if not closed_projects:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail='Нет закрытых проектов для формирования отчёта.'
        )
    try:
        return await create_simple_report(closed_projects, yandex_client)
    except Exception as error:
        raise HTTPException(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            detail=f'Не удалось создать отчёт: {error}'
        ) from error
