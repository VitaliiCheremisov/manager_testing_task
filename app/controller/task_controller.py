import logging
from datetime import datetime
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from app.shemas.task import TaskResponseSсhema, TaskCreateSchema, TaskUpdateSchema
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.service.task_service import TaskService
from sqlalchemy.exc import SQLAlchemyError


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/v1/task", tags=["Управление задачами"])


async def get_task_service(db: AsyncSession = Depends(get_db)) -> TaskService:
    """Dependency для получения сервиса Задач"""
    return TaskService(db)


@router.post(
    "/",
    response_model=TaskResponseSсhema,
    summary="Создание новой задачи"
)
async def create_task(
    task_data: TaskCreateSchema,
    task_service: TaskService = Depends(get_task_service)
):
    """
    Создает новую задачу в системе.
    
    task_data (TaskCreateSchema): Данные для создания задачи, включающие:
        - title (str): Название задачи (обязательное)
        - description (str): Описание задачи (опциональное)

    Returns:
        TaskResponseSсhema: Созданная задача с полной информацией
        
    Raises:
        HTTPException (409): Если задача с таким названием уже существует
        HTTPException (500): При ошибках базы данных или других внутренних ошибках
        
    Example:
        POST /v1/task
        {
            "title": "Новая задача",
            "description": "Описание новой задачи"
        }
    """
    try:
        existing_task = await task_service.get_task_by_title(task_data.title)
        if existing_task:
            logger.warning(f"Задача с названием '{task_data.title}' уже существует")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Задача с названием '{task_data.title}' уже существует"
            )
        task = await task_service.add_task(
            title=task_data.title,
            description=task_data.description
        )
        return TaskResponseSсhema.model_validate(task)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Ошибка БД при создании задачи: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка БД при создании задачи: {e}"
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка при создании задачи: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Неожиданная ошибка при создании задачи: {e}"
        )


@router.get(
    "/id/{task_id}",
    response_model=TaskResponseSсhema,
    summary="Получение отдельной задачи по id задачи."
)
async def get_task(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """
    Получает задачу из системы по её идентификатору.
    
    Args:
        task_id (UUID): Уникальный идентификатор задачи
        
    Returns:
        TaskResponseSсhema: Задача с полной информацией
        
    Raises:
        HTTPException (404): Если задача с указанным id не найдена
        HTTPException (500): При ошибках базы данных или других внутренних ошибках
        
    Example:
        GET /v1/task/id/123e4567-e89b-12d3-a456-426614174000
    """
    try:
        existing_task = await task_service.get_task_by_id(task_id)
        if not existing_task:
            logger.warning(f"Поиск несуществующей задачи с id {task_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Задачи с id '{task_id}' не существует"
            )
        return TaskResponseSсhema.model_validate(existing_task)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Ошибка БД при поиске задачи: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка БД при поиске задачи: {e}"
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка при поиске задачи: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Неожиданная ошибка при поиске задачи: {e}"
        )


@router.get(
    "/all",
    response_model=List[TaskResponseSсhema],
    summary="Получение всех задач в системе"
)
async def get_all_tasks(
    task_service: TaskService = Depends(get_task_service)
):
    """
    Возвращает список всех задач в системе.

    Returns:
        List[TaskResponseSсhema]: Список задач с полной информацией по каждой

    Raises:
        HTTPException (500): При ошибках базы данных или других внутренних ошибках

    Example:
        GET /v1/task/all
    """
    try:
        tasks = await task_service.get_all_tasks()
        return [TaskResponseSсhema.model_validate(task) for task in tasks]
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Ошибка БД при поиске задач: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка БД при поиске задач: {e}"
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка при поиске задач: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Неожиданная ошибка при поиске задач: {e}"
        )


@router.patch(
    "/{task_id}",
    response_model=TaskResponseSсhema,
    summary="Обновление задачи по id задачи."
)
async def update_task(
    task_id: UUID,
    update_data: TaskUpdateSchema,
    task_service: TaskService = Depends(get_task_service)
):
    """
    Обновляет задачу из системе.
    
    Args:
        task_id (UUID): Уникальный идентификатор задачи
        
    Returns:
        TaskResponseSсhema: Задача с обновленной информацией
        
    Raises:
        HTTPException (404): Если задача с указанным id не найдена
        HTTPException (500): При ошибках базы данных или других внутренних ошибках
        
    Example:
        PATCH /v1/task/123e4567-e89b-12d3-a456-426614174000
    """
    try:
        existing_task = await task_service.get_task_by_id(task_id)
        if not existing_task:
            logger.warning(f"Задача с id '{task_id}' не существует")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Задача с id '{task_id}' не существует"
            )
        existing_task.description=update_data.description
        existing_task.status=update_data.status
        existing_task.updated_at=datetime.now()
        await task_service.update_task(existing_task)
        return TaskResponseSсhema.model_validate(existing_task)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Ошибка БД при обновлении задачи: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка БД при обновлении задачи: {e}"
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка при обновлении задачи: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Неожиданная ошибка при обновлении задачи: {e}"
        )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удаление задачи из системы"
)
async def delete_task(
    task_id: UUID,
    task_service: TaskService = Depends(get_task_service)
):
    """
    Удаляет задачу из системы.
    
    Args:
        task_id (UUID): Уникальный идентификатор задачи
        
    Returns:
        "message": "Задача с id b3deca54-c7e0-4ab3-b90b-be81d4e4c2d5 удалена"
        
    Raises:
        HTTPException (404): Если задача с указанным id не найдена
        HTTPException (500): При ошибках базы данных или других внутренних ошибках
        
    Example:
        DELETE /v1/task/123e4567-e89b-12d3-a456-426614174000
    """
    try:
        existing_task = await task_service.get_task_by_id(task_id)
        if not existing_task:
            logger.warning(f"Поиск несуществующей задачи с id {task_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Задачи с id '{task_id}' не существует"
            )
        await task_service.delete(existing_task)
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": f"Задача с id {task_id} удалена"}
        )
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Ошибка БД при поиске задачи: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка БД при поиске задачи: {e}"
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка при поиске задачи: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Неожиданная ошибка при поиске задачи: {e}"
        )
