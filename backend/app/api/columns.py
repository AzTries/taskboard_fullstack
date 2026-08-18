from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import BoardColumn, Board
from app.schemas import ColumnCreate, ColumnResponse

router = APIRouter()


@router.post("/", response_model=ColumnResponse)
async def create_column(column: ColumnCreate, db: Session = Depends(get_db)):
    """
    Create a new column on a board.
    """
    # Verify board exists
    board = db.query(Board).filter(Board.id == column.board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")

    db_column = BoardColumn(**column.model_dump())
    db.add(db_column)
    try:
        db.commit()
        db.refresh(db_column)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail="Column name must be unique per board")
    return db_column


@router.get("/{column_id}", response_model=ColumnResponse)
async def get_column(column_id: int, db: Session = Depends(get_db)):
    """
    Get a column by ID with all its tasks.
    """
    column = db.query(BoardColumn).filter(BoardColumn.id == column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")
    return column


@router.put("/{column_id}", response_model=ColumnResponse)
async def update_column(column_id: int, name: str, db: Session = Depends(get_db)):
    """
    Update a column's name.
    """
    column = db.query(BoardColumn).filter(BoardColumn.id == column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")
    
    column.name = name
    db.commit()
    db.refresh(column)
    return column


@router.delete("/{column_id}")
async def delete_column(column_id: int, db: Session = Depends(get_db)):
    """
    Delete a column and all its tasks.
    """
    column = db.query(BoardColumn).filter(BoardColumn.id == column_id).first()
    if not column:
        raise HTTPException(status_code=404, detail="Column not found")
    db.delete(column)
    db.commit()
    return {"detail": "Column deleted"}