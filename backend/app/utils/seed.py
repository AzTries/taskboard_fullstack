"""
Seed script for TaskFlow database.
Creates a sample board with columns and tasks.
"""

from sqlalchemy.orm import Session
from app.models import Board, BoardColumn, Task
from datetime import datetime, timedelta


def seed_database(db: Session):
    """
    Populate database with sample data if it doesn't already exist.
    """
    # Check if board already exists
    existing_board = db.query(Board).filter(Board.name == "Sample Board").first()
    if existing_board:
        return  # Already seeded

    # Create a board
    board = Board(name="Sample Board")
    db.add(board)
    db.flush()  # Get the board ID

    # Create columns
    columns_data = [
        {"name": "To Do", "position": 0},
        {"name": "In Progress", "position": 1},
        {"name": "Done", "position": 2},
    ]

    columns = []
    for col_data in columns_data:
        col = BoardColumn(board_id=board.id, **col_data)
        db.add(col)
        columns.append(col)
    db.flush()

    # Create sample tasks
    tasks_data = [
        {
            "column_id": columns[0].id,
            "title": "Design database schema",
            "description": "Create the initial database design for the task board",
            "priority": "High",
            "created_at": datetime.utcnow() - timedelta(days=5),
        },
        {
            "column_id": columns[0].id,
            "title": "Setup FastAPI backend",
            "description": "Initialize FastAPI project with CORS and SQLAlchemy",
            "priority": "High",
            "created_at": datetime.utcnow() - timedelta(days=4),
        },
        {
            "column_id": columns[1].id,
            "title": "Build task API endpoints",
            "description": "Create CRUD endpoints for tasks (GET, POST, PUT, DELETE)",
            "priority": "High",
            "created_at": datetime.utcnow() - timedelta(days=3),
        },
        {
            "column_id": columns[1].id,
            "title": "Build React frontend",
            "description": "Create Board, Column, and TaskCard components",
            "priority": "Medium",
            "created_at": datetime.utcnow() - timedelta(days=2),
        },
        {
            "column_id": columns[2].id,
            "title": "Write backend tests",
            "description": "Test validation, task movement, and database queries",
            "priority": "Medium",
            "created_at": datetime.utcnow() - timedelta(days=1),
        },
        {
            "column_id": columns[2].id,
            "title": "Deploy to production",
            "description": "Deploy backend to Render and frontend to Vercel",
            "priority": "Low",
            "created_at": datetime.utcnow(),
        },
    ]

    for task_data in tasks_data:
        task = Task(**task_data)
        db.add(task)

    db.commit()
    print("✅ Database seeded with sample data")