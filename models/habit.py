from sqlmodel import Field, SQLModel
from datetime import datetime, date
from typing import Optional


class Habit(SQLModel, table=True):
    __tablename__ = "habits"
    id:         Optional[int] = Field(default=None, primary_key=True)
    name:       str
    emoji: str = Field(default="[done]")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class HabitLog(SQLModel, table=True):
    __tablename__ = "habit_logs"
    id:          Optional[int] = Field(default=None, primary_key=True)
    habit_id:    int = Field(foreign_key="habits.id")
    logged_date: date = Field(default_factory=date.today)

class HabitCreate(SQLModel):
    name:  str
    emoji: Optional[str] = "[done]"


class HabitRead(SQLModel):
    id:         int
    name:       str
    emoji:      str
    streak:     int = 0
    done_today: bool = False
    created_at: datetime