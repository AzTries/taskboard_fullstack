from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Board
from app.schemas import BoardCreate, BoardResponse

router = APIRouter()


@router.post("/", response_model=BoardResponse)
async def create_board(board: BoardCreate, db: Session = Depends(get_db)):
    """
    Create a new board.
    """
    db_board = Board(name=board.name)
    db.add(db_board)
    try:
        db.commit()
        db.refresh(db_board)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail="Board name must be unique")
    return db_board


@router.get("/{board_id}", response_model=BoardResponse)
async def get_board(board_id: int, db: Session = Depends(get_db)):
    """
    Get a board by ID with all its columns and tasks.
    """
    board = db.query(Board).filter(Board.id == board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


@router.get("/", response_model=list[BoardResponse])
async def list_boards(db: Session = Depends(get_db)):
    """
    List all boards.
    """
    boards = db.query(Board).all()
    return boards


@router.delete("/{board_id}")
async def delete_board(board_id: int, db: Session = Depends(get_db)):
    """
    Delete a board and all its columns and tasks.
    """
    board = db.query(Board).filter(Board.id == board_id).first()
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    db.delete(board)
    db.commit()
    return {"detail": "Board deleted"}