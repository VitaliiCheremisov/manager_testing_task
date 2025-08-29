from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.task import Task
from typing import Optional, List


class TaskRepository:
    """
    Репозиторий для работы с таблицей Task.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, task: Task) -> Task:
        """
        Добавление новой задачи в базу данных.
        """
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def get_by_title(self, title: str) -> Optional[Task]:
        """
        Поиск задачи по названию.
        """
        stmt = select(Task).where(Task.title == title)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, task_id: str) -> Optional[Task]:
        """
        Поиск задачи по ID.
        """
        stmt = select(Task).where(Task.id == task_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Task]:
        """
        Получение списка всех задач с пагинацией.
        """
        stmt = select(Task).offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update(self, task: Task) -> Task:
        """
        Обновление задачи в базе данных.
        """
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete(self, task: Task) -> bool:
        """
        Удаление задачи из базы данных.
        """
        await self.session.delete(task)
        await self.session.commit()
        return True
