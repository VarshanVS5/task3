"""Unit tests for Task, TaskManager, and TaskManagerCLI."""

from __future__ import annotations

import unittest

from src.cli import TaskManagerCLI
from src.task import Task, TaskPriority, TaskStatus
from src.task_manager import TaskManager, TaskNotFoundError


class TestTaskModel(unittest.TestCase):
    """Tests for the Task class and its enums."""

    def test_create_valid_task_with_defaults(self) -> None:
        task = Task(id=1, title="  Write report  ", description="  Q4 summary  ")
        self.assertEqual(task.id, 1)
        self.assertEqual(task.title, "Write report")
        self.assertEqual(task.description, "Q4 summary")
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertEqual(task.priority, TaskPriority.MEDIUM)

    def test_create_task_accepts_string_enums(self) -> None:
        task = Task(
            id=2,
            title="Fix bug",
            status="in progress",
            priority="high",
        )
        self.assertEqual(task.status, TaskStatus.IN_PROGRESS)
        self.assertEqual(task.priority, TaskPriority.HIGH)

    def test_invalid_id_raises_value_error(self) -> None:
        for bad_id in (0, -3, True):
            with self.subTest(bad_id=bad_id):
                with self.assertRaises(ValueError):
                    Task(id=bad_id, title="Test")

    def test_empty_title_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            Task(id=1, title="   ")

    def test_invalid_status_or_priority_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            Task(id=1, title="Test", status="unknown")
        with self.assertRaises(ValueError):
            Task(id=1, title="Test", priority="urgent")

    def test_atomic_update_does_not_mutate_on_error(self) -> None:
        task = Task(id=1, title="Original", priority=TaskPriority.LOW)
        with self.assertRaises(ValueError):
            task.update(title="New Title", priority="invalid")
        self.assertEqual(task.title, "Original")
        self.assertEqual(task.priority, TaskPriority.LOW)

    def test_to_dict_and_str(self) -> None:
        task = Task(id=1, title="Demo", description="Details")
        self.assertEqual(
            task.to_dict(),
            {
                "id": 1,
                "title": "Demo",
                "description": "Details",
                "status": "Pending",
                "priority": "Medium",
            },
        )
        rendered = str(task)
        self.assertIn("[#1] Demo", rendered)
        self.assertIn("Status: Pending", rendered)
        self.assertIn("Priority: Medium", rendered)
        self.assertIn("Description: Details", rendered)


class TestTaskManager(unittest.TestCase):
    """Tests for TaskManager CRUD operations and edge cases."""

    def setUp(self) -> None:
        self.manager = TaskManager()

    def test_initial_state_is_empty(self) -> None:
        self.assertTrue(self.manager.is_empty())
        self.assertEqual(len(self.manager), 0)
        self.assertEqual(self.manager.list_tasks(), [])

    def test_create_and_read_tasks(self) -> None:
        t1 = self.manager.create_task("Task 1", "Desc 1", priority=TaskPriority.HIGH)
        t2 = self.manager.create_task("Task 2", status=TaskStatus.IN_PROGRESS)

        self.assertEqual(t1.id, 1)
        self.assertEqual(t2.id, 2)
        self.assertFalse(self.manager.is_empty())
        self.assertEqual(len(self.manager), 2)
        self.assertEqual(self.manager.get_task(1), t1)
        self.assertEqual(self.manager.get_task(2), t2)
        self.assertEqual(self.manager.list_tasks(), [t1, t2])

    def test_update_task_partial_and_full(self) -> None:
        self.manager.create_task("Old title", "Old desc")
        updated = self.manager.update_task(
            1,
            title="New title",
            status=TaskStatus.COMPLETED,
            priority=TaskPriority.HIGH,
        )
        self.assertEqual(updated.title, "New title")
        self.assertEqual(updated.description, "Old desc")
        self.assertEqual(updated.status, TaskStatus.COMPLETED)
        self.assertEqual(updated.priority, TaskPriority.HIGH)

    def test_delete_task_and_monotonic_ids(self) -> None:
        t1 = self.manager.create_task("First")
        t2 = self.manager.create_task("Second")
        deleted = self.manager.delete_task(t1.id)

        self.assertEqual(deleted, t1)
        self.assertEqual(self.manager.list_tasks(), [t2])

        # New task should get ID 3, not reuse deleted ID 1.
        t3 = self.manager.create_task("Third")
        self.assertEqual(t3.id, 3)

    def test_invalid_ids_raise_task_not_found_error(self) -> None:
        self.manager.create_task("Only task")
        for missing_id in (99, 0, -5):
            with self.subTest(missing_id=missing_id):
                with self.assertRaises(TaskNotFoundError):
                    self.manager.get_task(missing_id)
                with self.assertRaises(TaskNotFoundError):
                    self.manager.update_task(missing_id, title="Nope")
                with self.assertRaises(TaskNotFoundError):
                    self.manager.delete_task(missing_id)

    def test_operations_on_empty_manager_raise_task_not_found_error(self) -> None:
        with self.assertRaises(TaskNotFoundError):
            self.manager.get_task(1)
        with self.assertRaises(TaskNotFoundError):
            self.manager.update_task(1, title="Nope")
        with self.assertRaises(TaskNotFoundError):
            self.manager.delete_task(1)

    def test_filter_tasks_by_status_and_priority(self) -> None:
        t1 = self.manager.create_task(
            "A", status=TaskStatus.PENDING, priority=TaskPriority.HIGH
        )
        t2 = self.manager.create_task(
            "B", status=TaskStatus.COMPLETED, priority=TaskPriority.HIGH
        )
        self.manager.create_task(
            "C", status=TaskStatus.PENDING, priority=TaskPriority.LOW
        )

        self.assertEqual(self.manager.list_tasks(status="completed"), [t2])
        self.assertEqual(self.manager.list_tasks(priority="high"), [t1, t2])
        self.assertEqual(
            self.manager.list_tasks(status=TaskStatus.PENDING, priority=TaskPriority.HIGH),
            [t1],
        )


class TestTaskManagerCLI(unittest.TestCase):
    """Tests for the interactive console menu flow and graceful error handling."""

    def _run_cli(self, inputs: list[str]) -> tuple[TaskManager, str]:
        iterator = iter(inputs)
        outputs: list[str] = []
        manager = TaskManager()
        cli = TaskManagerCLI(
            manager=manager,
            input_fn=lambda _prompt: next(iterator),
            output_fn=outputs.append,
        )
        cli.run()
        return manager, "\n".join(outputs)

    def test_empty_list_operations_handled_gracefully(self) -> None:
        _, output = self._run_cli(["2", "3", "4", "5", "6", "0"])
        self.assertIn("No tasks found.", output)
        self.assertIn("No tasks available to view.", output)
        self.assertIn("No tasks available to update.", output)
        self.assertIn("No tasks available to delete.", output)
        self.assertIn("No tasks available to filter.", output)
        self.assertIn("Goodbye!", output)

    def test_full_crud_menu_flow(self) -> None:
        inputs = [
            # Create task #1
            "1",
            "Write unit tests",
            "Cover CRUD and CLI flows",
            "high",
            "",  # default status: Pending
            # View all
            "2",
            # Update task #1
            "4",
            "1",
            "",  # keep title
            "",  # keep description
            "completed",
            "",  # keep priority
            # View by ID #1
            "3",
            "1",
            # Delete task #1
            "5",
            "1",
            # Exit
            "0",
        ]
        manager, output = self._run_cli(inputs)
        self.assertTrue(manager.is_empty())
        self.assertIn("Task created successfully!", output)
        self.assertIn("Task updated successfully!", output)
        self.assertIn("Status: Completed", output)
        self.assertIn("Deleted task [#1] 'Write unit tests'.", output)

    def test_invalid_menu_choice_and_invalid_ids_handled_gracefully(self) -> None:
        inputs = [
            # Invalid menu choice
            "99",
            # Create one task so view/update/delete prompt for an ID
            "1",
            "Sample",
            "",
            "",
            "",
            # Non-numeric ID on view
            "3",
            "abc",
            # Non-existent ID on update
            "4",
            "42",
            # Negative ID on delete
            "5",
            "-1",
            # Empty title rejected on create
            "1",
            "   ",
            # Exit
            "0",
        ]
        manager, output = self._run_cli(inputs)
        self.assertEqual(len(manager), 1)
        self.assertIn("Invalid menu option '99'", output)
        self.assertIn("Invalid ID 'abc'", output)
        self.assertIn("Task with ID 42 was not found.", output)
        self.assertIn("Task ID must be a positive integer.", output)
        self.assertIn("Task title cannot be empty.", output)


if __name__ == "__main__":
    unittest.main()
