"""Task domain model, status/priority enums, and validation."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TaskStatus(Enum):
    """Lifecycle status of a task."""

    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"

    @classmethod
    def from_str(cls, value: str) -> TaskStatus:
        """Parse a status from user input (case-insensitive)."""
        normalized = value.strip().lower().replace("_", " ").replace("-", " ")
        mapping = {
            "pending": cls.PENDING,
            "in progress": cls.IN_PROGRESS,
            "inprogress": cls.IN_PROGRESS,
            "completed": cls.COMPLETED,
            "done": cls.COMPLETED,
        }
        if normalized not in mapping:
            valid = ", ".join(status.value for status in cls)
            raise ValueError(f"Invalid status '{value}'. Choose from: {valid}.")
        return mapping[normalized]


class TaskPriority(Enum):
    """Priority level of a task."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

    @classmethod
    def from_str(cls, value: str) -> TaskPriority:
        """Parse a priority from user input (case-insensitive)."""
        normalized = value.strip().lower()
        mapping = {
            "low": cls.LOW,
            "medium": cls.MEDIUM,
            "med": cls.MEDIUM,
            "high": cls.HIGH,
        }
        if normalized not in mapping:
            valid = ", ".join(priority.value for priority in cls)
            raise ValueError(f"Invalid priority '{value}'. Choose from: {valid}.")
        return mapping[normalized]


@dataclass
class Task:
    """Represents a single task item."""

    id: int
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or isinstance(self.id, bool) or self.id <= 0:
            raise ValueError("Task ID must be a positive integer.")

        self.title = self._validate_title(self.title)
        self.description = self.description.strip()

        if isinstance(self.status, str):
            self.status = TaskStatus.from_str(self.status)
        elif not isinstance(self.status, TaskStatus):
            raise TypeError("status must be a TaskStatus enum or valid string.")

        if isinstance(self.priority, str):
            self.priority = TaskPriority.from_str(self.priority)
        elif not isinstance(self.priority, TaskPriority):
            raise TypeError("priority must be a TaskPriority enum or valid string.")

    @staticmethod
    def _validate_title(title: str) -> str:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title cannot be empty.")
        return title.strip()

    def update(
        self,
        *,
        title: str | None = None,
        description: str | None = None,
        status: TaskStatus | str | None = None,
        priority: TaskPriority | str | None = None,
    ) -> None:
        """Update one or more fields on this task with validation."""
        new_title = self._validate_title(title) if title is not None else self.title
        new_description = (
            description.strip() if description is not None else self.description
        )

        if status is not None:
            new_status = (
                TaskStatus.from_str(status) if isinstance(status, str) else status
            )
            if not isinstance(new_status, TaskStatus):
                raise TypeError("status must be a TaskStatus enum or valid string.")
        else:
            new_status = self.status

        if priority is not None:
            new_priority = (
                TaskPriority.from_str(priority)
                if isinstance(priority, str)
                else priority
            )
            if not isinstance(new_priority, TaskPriority):
                raise TypeError("priority must be a TaskPriority enum or valid string.")
        else:
            new_priority = self.priority

        # Apply atomically after all validations pass.
        self.title = new_title
        self.description = new_description
        self.status = new_status
        self.priority = new_priority

    def to_dict(self) -> dict[str, int | str]:
        """Serialize task fields into a plain dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "priority": self.priority.value,
        }

    def __str__(self) -> str:
        desc = self.description if self.description else "(no description)"
        return (
            f"[#{self.id}] {self.title} | "
            f"Status: {self.status.value} | Priority: {self.priority.value}\n"
            f"    Description: {desc}"
        )
