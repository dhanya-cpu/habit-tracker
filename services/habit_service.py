from sqlmodel import Session, select
from fastapi import HTTPException
from datetime import date, timedelta
import httpx

from ..models.habit import Habit, HabitLog, HabitCreate, HabitRead


def _calc_streak(logs: list[HabitLog]) -> int:
    if not logs:
        return 0
    dates = sorted({l.logged_date for l in logs}, reverse=True)
    streak = 0
    expected = date.today()
    for d in dates:
        if d == expected:
            streak += 1
            expected -= timedelta(days=1)
        else:
            break
    return streak


def _done_today(logs: list[HabitLog]) -> bool:
    return any(l.logged_date == date.today() for l in logs)


def get_all_habits(db: Session) -> list[HabitRead]:
    habits = db.exec(select(Habit)).all()
    result = []
    for h in habits:
        logs = db.exec(select(HabitLog).where(HabitLog.habit_id == h.id)).all()
        result.append(HabitRead(
            id=h.id, name=h.name, emoji=h.emoji,
            streak=_calc_streak(logs),
            done_today=_done_today(logs),
            created_at=h.created_at
        ))
    return result


def create_habit(data: HabitCreate, db: Session) -> HabitRead:
    habit = Habit(name=data.name, emoji=data.emoji)
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return HabitRead(id=habit.id, name=habit.name, emoji=habit.emoji,
                     streak=0, done_today=False, created_at=habit.created_at)


def check_habit(habit_id: int, db: Session) -> HabitRead:
    habit = db.get(Habit, habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    logs = db.exec(select(HabitLog).where(HabitLog.habit_id == habit_id)).all()
    if not _done_today(logs):
        db.add(HabitLog(habit_id=habit_id, logged_date=date.today()))
        db.commit()
        logs = db.exec(select(HabitLog).where(HabitLog.habit_id == habit_id)).all()
    return HabitRead(id=habit.id, name=habit.name, emoji=habit.emoji,
                     streak=_calc_streak(logs), done_today=True,
                     created_at=habit.created_at)


def uncheck_habit(habit_id: int, db: Session) -> HabitRead:
    habit = db.get(Habit, habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    today_log = db.exec(
        select(HabitLog).where(
            HabitLog.habit_id == habit_id,
            HabitLog.logged_date == date.today()
        )
    ).first()
    if today_log:
        db.delete(today_log)
        db.commit()
    logs = db.exec(select(HabitLog).where(HabitLog.habit_id == habit_id)).all()
    return HabitRead(id=habit.id, name=habit.name, emoji=habit.emoji,
                     streak=_calc_streak(logs), done_today=False,
                     created_at=habit.created_at)


def delete_habit(habit_id: int, db: Session) -> dict:
    habit = db.get(Habit, habit_id)
    if not habit:
        raise HTTPException(status_code=404, detail="Habit not found")
    for log in db.exec(select(HabitLog).where(HabitLog.habit_id == habit_id)).all():
        db.delete(log)
    db.delete(habit)
    db.commit()
    return {"message": "Deleted"}


def get_quote() -> dict:
    try:
        r = httpx.get("https://zenquotes.io/api/today", timeout=5)
        data = r.json()[0]
        return {"quote": data["q"], "author": data["a"]}
    except Exception:
        return {"quote": "Small steps every day lead to big results.", "author": "Unknown"}