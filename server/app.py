from flask import Flask, make_response, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import Exercise, Workout, WorkoutExercise, db
from schemas import ExerciseSchema, WorkoutExerciseSchema, WorkoutSchema


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_exercise_schema = WorkoutExerciseSchema()


def error_response(message, status_code):
    return make_response({"error": message}, status_code)


@app.errorhandler(ValidationError)
def handle_validation_error(error):
    return error_response(error.messages, 400)


@app.errorhandler(ValueError)
def handle_value_error(error):
    return error_response(str(error), 400)


@app.route("/workouts", methods=["GET", "POST"])
def workouts():
    if request.method == "GET":
        workouts = Workout.query.order_by(Workout.date.desc()).all()
        return make_response(workouts_schema.dump(workouts), 200)

    data = workout_schema.load(request.get_json() or {})
    workout = Workout(**data)

    db.session.add(workout)
    db.session.commit()

    return make_response(workout_schema.dump(workout), 201)


@app.route("/workouts/<int:id>", methods=["GET", "DELETE"])
def workout_by_id(id):
    workout = Workout.query.get(id)

    if not workout:
        return error_response("Workout not found.", 404)

    if request.method == "GET":
        return make_response(workout_schema.dump(workout), 200)

    db.session.delete(workout)
    db.session.commit()

    return make_response({}, 204)


@app.route("/exercises", methods=["GET", "POST"])
def exercises():
    if request.method == "GET":
        exercises = Exercise.query.order_by(Exercise.name).all()
        return make_response(exercises_schema.dump(exercises), 200)

    data = exercise_schema.load(request.get_json() or {})
    exercise = Exercise(**data)

    try:
        db.session.add(exercise)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response("Exercise name must be unique.", 400)

    return make_response(exercise_schema.dump(exercise), 201)


@app.route("/exercises/<int:id>", methods=["GET", "DELETE"])
def exercise_by_id(id):
    exercise = Exercise.query.get(id)

    if not exercise:
        return error_response("Exercise not found.", 404)

    if request.method == "GET":
        return make_response(exercise_schema.dump(exercise), 200)

    db.session.delete(exercise)
    db.session.commit()

    return make_response({}, 204)


@app.route("/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises", methods=["POST"])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = Workout.query.get(workout_id)
    exercise = Exercise.query.get(exercise_id)

    if not workout:
        return error_response("Workout not found.", 404)
    if not exercise:
        return error_response("Exercise not found.", 404)

    data = workout_exercise_schema.load(request.get_json() or {})
    workout_exercise = WorkoutExercise(
        workout_id=workout.id,
        exercise_id=exercise.id,
        **data,
    )

    try:
        db.session.add(workout_exercise)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response("This exercise is already part of the workout.", 400)

    return make_response(workout_exercise_schema.dump(workout_exercise), 201)


if __name__ == "__main__":
    app.run(port=5555, debug=True)
