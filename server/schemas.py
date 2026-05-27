from datetime import date

from marshmallow import Schema, ValidationError, fields, validates, validates_schema


VALID_CATEGORIES = ["strength", "cardio", "mobility", "core"]


class PlainExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    category = fields.Str(required=True)
    equipment_needed = fields.Bool(required=True)

    @validates("name")
    def validate_name(self, name):
        if not name or len(name.strip()) < 2:
            raise ValidationError("Exercise name must be at least 2 characters.")

    @validates("category")
    def validate_category(self, category):
        if category not in VALID_CATEGORIES:
            raise ValidationError("Category must be strength, cardio, mobility, or core.")


class PlainWorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True)
    notes = fields.Str(allow_none=True)

    @validates("duration_minutes")
    def validate_duration_minutes(self, duration_minutes):
        if duration_minutes <= 0:
            raise ValidationError("Workout duration must be greater than 0.")
        if duration_minutes > 300:
            raise ValidationError("Workout duration must be 300 minutes or less.")

    @validates("date")
    def validate_date(self, workout_date):
        if workout_date > date.today():
            raise ValidationError("Workout date cannot be in the future.")


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(allow_none=True)
    sets = fields.Int(allow_none=True)
    duration_seconds = fields.Int(allow_none=True)
    exercise = fields.Nested(PlainExerciseSchema, dump_only=True)
    workout = fields.Nested(PlainWorkoutSchema, dump_only=True)

    @validates("reps")
    def validate_reps(self, reps):
        if reps is not None and reps <= 0:
            raise ValidationError("Reps must be greater than 0.")

    @validates("sets")
    def validate_sets(self, sets):
        if sets is not None and sets <= 0:
            raise ValidationError("Sets must be greater than 0.")

    @validates("duration_seconds")
    def validate_duration_seconds(self, duration_seconds):
        if duration_seconds is not None and duration_seconds <= 0:
            raise ValidationError("Duration seconds must be greater than 0.")

    @validates_schema
    def validate_tracking_fields(self, data, **kwargs):
        has_reps_and_sets = data.get("reps") is not None and data.get("sets") is not None
        has_duration = data.get("duration_seconds") is not None

        if not has_reps_and_sets and not has_duration:
            raise ValidationError("Add reps and sets, duration_seconds, or both.")


class ExerciseSchema(PlainExerciseSchema):
    workout_exercises = fields.List(fields.Nested(WorkoutExerciseSchema), dump_only=True)
    workouts = fields.List(fields.Nested(PlainWorkoutSchema), dump_only=True)


class WorkoutSchema(PlainWorkoutSchema):
    workout_exercises = fields.List(fields.Nested(WorkoutExerciseSchema), dump_only=True)
    exercises = fields.List(fields.Nested(PlainExerciseSchema), dump_only=True)
