import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models import Board, BoardColumn, Task


class TestTaskValidation:
    """
    TEST #1: Creating a task with empty title fails (validation + backend enforcement).
    """

    def test_create_task_with_empty_title_fails(self, client: TestClient, db: Session):
        """
        Verify that creating a task with an empty title is rejected.
        Tests both Pydantic validation and backend DB constraints.
        """
        # Get sample board and column from seed data
        board = db.query(Board).filter(Board.name == "Sample Board").first()
        column = db.query(BoardColumn).filter(BoardColumn.board_id == board.id).first()

        # Attempt to create task with empty title
        response = client.post(
            "/api/tasks/",
            json={
                "title": "",  # Empty title
                "description": "Test description",
                "priority": "High",
                "column_id": column.id,
            },
        )

        # Should fail with 400 Bad Request
        assert response.status_code == 400
        assert "empty" in response.json()["detail"].lower()

    def test_create_task_with_only_whitespace_fails(self, client: TestClient, db: Session):
        """
        Verify that creating a task with only whitespace is rejected.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()
        column = db.query(BoardColumn).filter(BoardColumn.board_id == board.id).first()

        response = client.post(
            "/api/tasks/",
            json={
                "title": "   ",  # Only whitespace
                "description": "Test",
                "priority": "Medium",
                "column_id": column.id,
            },
        )

        assert response.status_code == 400
        assert "empty" in response.json()["detail"].lower()

    def test_create_task_with_valid_title_succeeds(self, client: TestClient, db: Session):
        """
        Verify that creating a task with a valid title succeeds.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()
        column = db.query(BoardColumn).filter(BoardColumn.board_id == board.id).first()

        response = client.post(
            "/api/tasks/",
            json={
                "title": "Valid Task",
                "description": "A real task",
                "priority": "High",
                "column_id": column.id,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Valid Task"
        assert data["priority"] == "High"


class TestTaskMovement:
    """
    TEST #2: Moving a task updates its column (status) correctly.
    Verifies that task column_id changes and persists.
    """

    def test_move_task_updates_column(self, client: TestClient, db: Session):
        """
        Create a task, move it to a different column, verify column_id changed.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()
        columns = db.query(BoardColumn).filter(BoardColumn.board_id == board.id).order_by(BoardColumn.position).all()

        # columns[0] = "To Do", columns[1] = "In Progress", columns[2] = "Done"
        source_column = columns[0]
        target_column = columns[2]

        # Create a task in "To Do"
        create_response = client.post(
            "/api/tasks/",
            json={
                "title": "Task to Move",
                "description": "Moving this task",
                "priority": "Medium",
                "column_id": source_column.id,
            },
        )
        task_id = create_response.json()["id"]

        # Verify task is in source column
        task_before = db.query(Task).filter(Task.id == task_id).first()
        assert task_before.column_id == source_column.id

        # Move task to "Done" column
        move_response = client.post(
            f"/api/tasks/{task_id}/move",
            params={"column_id": target_column.id},
        )

        assert move_response.status_code == 200
        moved_task = move_response.json()
        assert moved_task["column_id"] == target_column.id

        # Verify in database
        task_after = db.query(Task).filter(Task.id == task_id).first()
        assert task_after.column_id == target_column.id

    def test_move_task_to_invalid_column_fails(self, client: TestClient, db: Session):
        """
        Attempting to move a task to a non-existent column should fail.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()
        column = db.query(BoardColumn).filter(BoardColumn.board_id == board.id).first()

        # Create a task
        create_response = client.post(
            "/api/tasks/",
            json={
                "title": "Task",
                "description": "Test",
                "priority": "Low",
                "column_id": column.id,
            },
        )
        task_id = create_response.json()["id"]

        # Try to move to invalid column
        move_response = client.post(
            f"/api/tasks/{task_id}/move",
            params={"column_id": 9999},  # Non-existent column
        )

        assert move_response.status_code == 404
        assert "not found" in move_response.json()["detail"].lower()


class TestComplexQueries:
    """
    TEST #3: Complex query correctness.
    Verify that task count per column and priority grouping return correct results.
    """

    def test_task_count_per_column_query(self, client: TestClient, db: Session):
        """
        Query: Get count of tasks per column on a board.
        Seed data has 6 tasks: 2 in "To Do", 2 in "In Progress", 2 in "Done".
        Verify the counts are correct.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()

        response = client.get(f"/api/tasks/board/{board.id}/summary")

        assert response.status_code == 200
        data = response.json()

        # Verify structure
        assert isinstance(data, list)
        assert len(data) == 3  # 3 columns

        # Check counts (seed data has specific distribution)
        column_counts = {item["column_name"]: item["task_count"] for item in data}

        # Seed data: 2 tasks in "To Do", 2 in "In Progress", 2 in "Done"
        assert column_counts["To Do"] == 2
        assert column_counts["In Progress"] == 2
        assert column_counts["Done"] == 2

    def test_tasks_by_priority_query(self, client: TestClient, db: Session):
        """
        Query: Get tasks grouped by priority, newest first.
        Verify grouping is correct and tasks within each priority are ordered by created_at DESC.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()

        response = client.get(f"/api/tasks/board/{board.id}/by-priority")

        assert response.status_code == 200
        data = response.json()

        # Verify structure (High, Medium, Low groups)
        assert "High" in data
        assert "Medium" in data
        assert "Low" in data

        # Verify High priority tasks exist (seed has them)
        assert len(data["High"]) > 0

        # Verify tasks within High priority are ordered by created_at DESC (newest first)
        high_tasks = data["High"]
        for i in range(len(high_tasks) - 1):
            current_task = high_tasks[i]
            next_task = high_tasks[i + 1]
            # Current task's created_at should be >= next task's created_at (desc order)
            assert current_task["created_at"] >= next_task["created_at"]

    def test_task_count_after_delete(self, client: TestClient, db: Session):
        """
        Verify that deleting a task correctly updates the count per column query.
        """
        board = db.query(Board).filter(Board.name == "Sample Board").first()
        column = db.query(BoardColumn).filter(BoardColumn.board_id == board.id).first()

        # Get initial count
        initial_response = client.get(f"/api/tasks/board/{board.id}/summary")
        initial_data = initial_response.json()
        initial_count = next(
            item["task_count"] for item in initial_data if item["column_id"] == column.id
        )

        # Create and delete a task
        create_response = client.post(
            "/api/tasks/",
            json={
                "title": "Temp Task",
                "description": "Will be deleted",
                "priority": "Low",
                "column_id": column.id,
            },
        )
        task_id = create_response.json()["id"]

        # Verify count increased
        after_create = client.get(f"/api/tasks/board/{board.id}/summary")
        after_create_data = after_create.json()
        after_create_count = next(
            item["task_count"] for item in after_create_data if item["column_id"] == column.id
        )
        assert after_create_count == initial_count + 1

        # Delete the task
        client.delete(f"/api/tasks/{task_id}")

        # Verify count is back to initial
        after_delete = client.get(f"/api/tasks/board/{board.id}/summary")
        after_delete_data = after_delete.json()
        after_delete_count = next(
            item["task_count"] for item in after_delete_data if item["column_id"] == column.id
        )
        assert after_delete_count == initial_count