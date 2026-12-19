
from datetime import date

from sqlalchemy import Date, Integer, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class WorkoutSet(Base):
    __tablename__ = "workout_sets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    workout_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    exercise: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    set_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    weight: Mapped[float] = mapped_column(
        Numeric(6, 2),
        nullable=False
    )

    reps: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    rir: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    notes: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )
