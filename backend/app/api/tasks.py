from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.database import get_db
from app.models import Task, BoardColumn, Board
from app.schemas import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter()


# ===== CRUD Operations =====

@router.post("/", response_model=TaskResponse)
async def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """
    Create a new task.
    Validates: title is required and non-empty (enforced by Pydantic + DB NOT NULL).
    """
    # Verify column exists
    column = db.query(BoardColumn).filter(BoardColumn.id == task.column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")

    # Backend validation: title cannot be empty
    if not task.title or not task.title.strip():
        raise HTTPException(status_code=400, detail="Task title cannot be empty")

    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: Session = Depends(get_db)):
    """
    Get a task by ID.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    """
    Update a task (title, description, priority, column_id).
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Validate title if being updated
    if task_update.title is not None:
        if not task_update.title.strip():
            raise HTTPException(status_code=400, detail="Task title cannot be empty")
        task.title = task_update.title

    # Update other fields if provided
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.priority is not None:
        task.priority = task_update.priority
    if task_update.column_id is not None:
        # Verify column exists
        column = db.query(BoardColumn).filter(BoardColumn.id == task_update.column_id).first()
        if not column:
            raise HTTPException(status_code=404, detail="Column not found")
        task.column_id = task_update.column_id

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}")
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    """
    Delete a task.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"detail": "Task deleted"}


# ===== Task Movement =====

@router.post("/{task_id}/move")
async def move_task(task_id: int, column_id: int = Query(...), db: Session = Depends(get_db)):
    """
    Move a task from one column to another.
    Validates that the target column exists.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    column = db.query(BoardColumn).filter(BoardColumn.id == column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Target column not found")

    task.column_id = column_id
    db.commit()
    db.refresh(task)
    return task


# ===== Filtering =====

@router.get("/board/{board_id}/all", response_model=list[TaskResponse])
async def get_tasks_by_board(
    board_id: int,
    priority: str = Query(None, description="Filter by priority (Low, Medium, High)"),
    db: Session = Depends(get_db),
):
    """
    Get all tasks for a board, with optional priority filter.
    """
    # Verify board exists
    board = db.query(Board).filter(Board.id == board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")

    # Get all columns for this board
    columns = db.query(BoardColumn).filter(BoardColumn.board_id == board_id).all()
    column_ids = [col.id for col in columns]

    # Query tasks
    query = db.query(Task).filter(Task.column_id.in_(column_ids))

    # Optional: filter by priority
    if priority:
        if priority not in ["Low", "Medium", "High"]:
            raise HTTPException(status_code=400, detail="Invalid priority value")
        query = query.filter(Task.priority == priority)

    tasks = query.all()
    return tasks


# ===== COMPLEX QUERIES (Required by assignment) =====

@router.get("/board/{board_id}/summary")
async def get_task_count_per_column(board_id: int, db: Session = Depends(get_db)):
    """
    COMPLEX QUERY #1: Count tasks per column on a board.
    Returns: [{"column_id": 1, "column_name": "To Do", "task_count": 3}, ...]
    
    This query is NOT filtering all tasks and counting in Python.
    It uses SQL GROUP BY for efficiency.
    """
    # Verify board exists
    board = db.query(Board).filter(Board.id == board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")

    # SQL Query: GROUP BY column_id to count tasks per column
    from sqlalchemy import func
    result = (
        db.query(
            BoardColumn.id.label("column_id"),
            BoardColumn.name.label("column_name"),
            func.count(Task.id).label("task_count"),
        )
        .outerjoin(Task, Task.column_id == BoardColumn.id)
        .filter(BoardColumn.board_id == board_id)
        .group_by(BoardColumn.id, BoardColumn.name)
        .order_by(BoardColumn.position)
        .all()
    )

    return [
        {"column_id": row.column_id, "column_name": row.column_name, "task_count": row.task_count}
        for row in result
    ]


@router.get("/board/{board_id}/by-priority")
async def get_tasks_by_priority_newest_first(board_id: int, db: Session = Depends(get_db)):
    """
    COMPLEX QUERY #2: Get all tasks for a board, grouped by priority, newest first.
    Returns: {"High": [...tasks...], "Medium": [...tasks...], "Low": [...tasks...]}
    
    This query uses ORDER BY created_at DESC and groups in the response.
    """
    # Verify board exists
    board = db.query(Board).filter(Board.id == board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")

    # Get all columns for this board
    columns = db.query(BoardColumn).filter(BoardColumn.board_id == board_id).all()
    column_ids = [col.id for col in columns]

    # SQL Query: ORDER BY priority, then by created_at DESC (newest first)
    tasks = (
        db.query(Task)
        .filter(Task.column_id.in_(column_ids))
        .order_by(Task.priority, Task.created_at.desc())
        .all()
    )

    # Group tasks by priority in response
    grouped = {"High": [], "Medium": [], "Low": []}
    for task in tasks:
        grouped[task.priority].append(task)

    return grouped