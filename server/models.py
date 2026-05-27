from datetime import date

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates


db = SQLAlchemy()


class Exercise(db.Model):
    __tablename__ = "exercises"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )
    workouts = db.relationship(
        "Workout",
        secondary="workout_exercises",
        viewonly=True,
        back_populates="exercises",
    )

    __table_args__ = (
        db.CheckConstraint("length(name) >= 2", name="exercise_name_min_length"),
        db.CheckConstraint("category IN ('strength', 'cardio', 'mobility', 'core')", name="valid_exercise_category"),
    )

    @validates("name")
    def validate_name(self, key, name):
        if not name or len(name.strip()) < 2:
            raise ValueError("Exercise name must be at least 2 characters.")
        return name.strip()

    @validates("category")
    def validate_category(self, key, category):
        valid_categories = ["strength", "cardio", "mobility", "core"]
        if category not in valid_categories:
            raise ValueError("Category must be strength, cardio, mobility, or core.")
        return category


class Workout(db.Model):
    __tablename__ = "workouts"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = db.relationship(
        "Exercise",
        secondary="workout_exercises",
        viewonly=True,
        back_populates="workouts",
    )

    __table_args__ = (
        db.CheckConstraint("duration_minutes > 0", name="positive_workout_duration"),
        db.CheckConstraint("duration_minutes <= 300", name="reasonable_workout_duration"),
    )

    @validates("date")
    def validate_date(self, key, workout_date):
        if workout_date is None:
            raise ValueError("Workout date is required.")
        if workout_date > date.today():
            raise ValueError("Workout date cannot be in the future.")
        return workout_date

    @validates("duration_minutes")
    def validate_duration_minutes(self, key, duration_minutes):
        if duration_minutes is None or duration_minutes <= 0:
            raise ValueError("Workout duration must be greater than 0.")
        if duration_minutes > 300:
            raise ValueError("Workout duration must be 300 minutes or less.")
        return duration_minutes


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    __table_args__ = (
        db.CheckConstraint("reps IS NULL OR reps > 0", name="positive_reps"),
        db.CheckConstraint("sets IS NULL OR sets > 0", name="positive_sets"),
        db.CheckConstraint("duration_seconds IS NULL OR duration_seconds > 0", name="positive_duration_seconds"),
        db.UniqueConstraint("workout_id", "exercise_id", name="unique_exercise_per_workout"),
    )

    @validates("reps", "sets", "duration_seconds")
    def validate_positive_numbers(self, key, value):
        if value is not None and value <= 0:
            raise ValueError(f"{key} must be greater than 0.")
        return value
