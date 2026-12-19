
from datetime import date

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator, ConfigDict
from sqlalchemy.orm import Session

from database import get_db, engine
from models import Base, WorkoutSet as WorkoutSetModel


# Create database tables if they do not already exist.
# Existing records and tables are preserved.
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="GymOS API",
    description="Backend API for tracking gym workouts and progress.",
    version="1.0.0"
)


# -------------------------------
# PYDANTIC SCHEMAS
# -------------------------------

class WorkoutSetCreate(BaseModel):
    workout_date: date
    exercise: str = Field(min_length=1, max_length=100)
    set_number: int = Field(ge=1)
    weight: float = Field(ge=0)
    reps: int = Field(gt=0)
    rir: int | None = Field(default=None, ge=0, le=10)
    notes: str | None = None

    @field_validator("exercise")
    @classmethod
    def validate_exercise(cls, value):
        if not value.strip():
            raise ValueError("Exercise name cannot be empty")

        return value.strip()


class WorkoutSetUpdate(WorkoutSetCreate):
    pass


class WorkoutSetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    workout_date: date
    exercise: str
    set_number: int
    weight: float
    reps: int
    rir: int | None
    notes: str | None


# -------------------------------
# HOME
# -------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to GymOS!"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# -------------------------------
# CREATE WORKOUT SET
# -------------------------------

@app.post(
    "/sets",
    response_model=WorkoutSetResponse,
    status_code=status.HTTP_201_CREATED
)
def create_set(
    workout_set: WorkoutSetCreate,
    db: Session = Depends(get_db)
):

    new_set = WorkoutSetModel(
        workout_date=workout_set.workout_date,
        exercise=workout_set.exercise,
        set_number=workout_set.set_number,
        weight=workout_set.weight,
        reps=workout_set.reps,
        rir=workout_set.rir,
        notes=workout_set.notes
    )

    db.add(new_set)
    db.commit()
    db.refresh(new_set)

    return new_set


# -------------------------------
# GET ALL WORKOUT SETS
# -------------------------------

@app.get(
    "/sets",
    response_model=list[WorkoutSetResponse]
)
def get_sets(db: Session = Depends(get_db)):

    return (
        db.query(WorkoutSetModel)
        .order_by(
            WorkoutSetModel.workout_date.desc(),
            WorkoutSetModel.id.desc()
        )
        .all()
    )


# -------------------------------
# GET ONE WORKOUT SET
# -------------------------------

@app.get(
    "/sets/{set_id}",
    response_model=WorkoutSetResponse
)
def get_set(
    set_id: int,
    db: Session = Depends(get_db)
):

    workout_set = db.get(WorkoutSetModel, set_id)

    if workout_set is None:
        raise HTTPException(
            status_code=404,
            detail="Workout set not found"
        )

    return workout_set


# -------------------------------
# UPDATE WORKOUT SET
# -------------------------------

@app.put(
    "/sets/{set_id}",
    response_model=WorkoutSetResponse
)
def update_set(
    set_id: int,
    updated_data: WorkoutSetUpdate,
    db: Session = Depends(get_db)
):

    workout_set = db.get(WorkoutSetModel, set_id)

    if workout_set is None:
        raise HTTPException(
            status_code=404,
            detail="Workout set not found"
        )

    workout_set.workout_date = updated_data.workout_date
    workout_set.exercise = updated_data.exercise
    workout_set.set_number = updated_data.set_number
    workout_set.weight = updated_data.weight
    workout_set.reps = updated_data.reps
    workout_set.rir = updated_data.rir
    workout_set.notes = updated_data.notes

    db.commit()
    db.refresh(workout_set)

    return workout_set


# -------------------------------
# DELETE WORKOUT SET
# -------------------------------

@app.delete(
    "/sets/{set_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_set(
    set_id: int,
    db: Session = Depends(get_db)
):

    workout_set = db.get(WorkoutSetModel, set_id)

    if workout_set is None:
        raise HTTPException(
            status_code=404,
            detail="Workout set not found"
        )

    db.delete(workout_set)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
