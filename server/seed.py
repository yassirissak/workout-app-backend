#!/usr/bin/env python3

from datetime import date, timedelta

from app import app
from models import Exercise, Workout, WorkoutExercise, db


with app.app_context():
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()

    push_up = Exercise(name="Push Up", category="strength", equipment_needed=False)
    jump_rope = Exercise(name="Jump Rope", category="cardio", equipment_needed=True)
    plank = Exercise(name="Plank", category="core", equipment_needed=False)
    hip_stretch = Exercise(name="Hip Stretch", category="mobility", equipment_needed=False)

    workout_one = Workout(
        date=date.today() - timedelta(days=2),
        duration_minutes=45,
        notes="Upper body and conditioning.",
    )
    workout_two = Workout(
        date=date.today() - timedelta(days=1),
        duration_minutes=30,
        notes="Core work with mobility finish.",
    )
    workout_three = Workout(
        date=date.today(),
        duration_minutes=25,
        notes="Quick cardio session.",
    )

    db.session.add_all([
        push_up,
        jump_rope,
        plank,
        hip_stretch,
        workout_one,
        workout_two,
        workout_three,
    ])
    db.session.commit()

    workout_exercises = [
        WorkoutExercise(workout_id=workout_one.id, exercise_id=push_up.id, reps=12, sets=3),
        WorkoutExercise(workout_id=workout_one.id, exercise_id=jump_rope.id, duration_seconds=300),
        WorkoutExercise(workout_id=workout_two.id, exercise_id=plank.id, duration_seconds=90, sets=3),
        WorkoutExercise(workout_id=workout_two.id, exercise_id=hip_stretch.id, duration_seconds=180),
        WorkoutExercise(workout_id=workout_three.id, exercise_id=jump_rope.id, duration_seconds=600),
    ]

    db.session.add_all(workout_exercises)
    db.session.commit()

    print("Database seeded.")
