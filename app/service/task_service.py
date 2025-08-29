from uuid import UUID
from typing import Optional
from app.models.task import Task
from sqlalchemy.ext.asyncio import AsyncSession
from app.repository.task_repository import TaskRepository


class TaskService:
    """
    Сервис для работы с задачами.
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = TaskRepository(session)

    async def get_task_by_title(self, title: str):
        """
        Поиск записи в таблице Task по названию.
        """
        return await self.repository.get_by_title(title)

    async def add_task(self, title: str, description: str = None) -> Task:
        """
        Создание новой записи в таблице Task.
        """
        task = Task(
            title=title,
            description=description
        )
        return await self.repository.add(task)

    async def get_task_by_id(self, task_id: UUID) -> Optional[Task]:
        """
        Поиск задачи по id.
        """
        return await self.repository.get_by_id(task_id)

    async def get_all_tasks(self):
        """
        Получение всех задач в системе
        """
        return await self.repository.get_all()

    async def update_task(self, task: Task):
        """
        Обновление задачи в системе.
        """
        return await self.repository.update(task)

    async def delete(self, task: Task):
        """
        Удаление задачи из системы.
        """
        return await self.repository.delete(task)
