from fastapi import APIRouter, Depends
from sqlmodel import Session

from ..database import get_db
from ..models.habit import HabitCreate, HabitRead
from ..services import (
    get_all_habits, create_habit,
    check_habit, uncheck_habit,
    delete_habit, get_quote
)

router = APIRouter()


@router.get("/quote")
def daily_quote():
    return get_quote()


@router.get("/", response_model=list[HabitRead])
def list_habits(db: Session = Depends(get_db)):
    return get_all_habits(db)


@router.post("/", response_model=HabitRead, status_code=201)
def add_habit(data: HabitCreate, db: Session = Depends(get_db)):
    return create_habit(data, db)


@router.post("/{habit_id}/check", response_model=HabitRead)
def mark_done(habit_id: int, db: Session = Depends(get_db)):
    return check_habit(habit_id, db)


@router.post("/{habit_id}/uncheck", response_model=HabitRead)
def mark_undone(habit_id: int, db: Session = Depends(get_db)):
    return uncheck_habit(habit_id, db)


@router.delete("/{habit_id}")
def remove_habit(habit_id: int, db: Session = Depends(get_db)):
    return delete_habit(habit_id, db)