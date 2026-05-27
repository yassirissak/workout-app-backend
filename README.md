# Flask SQLAlchemy Workout Application Backend

## Description

This project is a Flask backend API for a workout tracking application. It lets personal trainers create workouts, create reusable exercises, and add exercises to workouts with sets, reps, or duration details.

The app uses Flask, SQLAlchemy, Flask-Migrate, SQLite, and Marshmallow. It includes table constraints, model validations, schema validations, seed data, and REST-style API endpoints.

## Installation

Install the project dependencies:

```bash
pipenv install
```

Enter the virtual environment:

```bash
pipenv shell
```

Set the Flask app:

```bash
export FLASK_APP=server/app.py
```

Create and migrate the database:

```bash
flask db init
flask db migrate -m "create workout application tables"
flask db upgrade head
```

Seed the database:

```bash
python server/seed.py
```

## Running the App

Start the Flask server:

```bash
python server/app.py
```

The API runs at:

```text
http://localhost:5555
```

## Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/workouts` | Lists all workouts. |
| GET | `/workouts/<id>` | Shows one workout with its exercises and workout exercise details. |
| POST | `/workouts` | Creates a workout. |
| DELETE | `/workouts/<id>` | Deletes a workout and its related workout exercises. |
| GET | `/exercises` | Lists all exercises. |
| GET | `/exercises/<id>` | Shows one exercise with its related workouts. |
| POST | `/exercises` | Creates an exercise. |
| DELETE | `/exercises/<id>` | Deletes an exercise and its related workout exercises. |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Adds an exercise to a workout with reps, sets, or duration. |

## Testing With Postman

The API was tested using Postman. Set the request method and URL, choose the Body tab, select raw JSON, and send the sample data below.

Create a workout:

```text
POST http://localhost:5555/workouts
```

```json
{
  "date": "2026-05-27",
  "duration_minutes": 45,
  "notes": "Leg day"
}
```

Create an exercise:

```text
POST http://localhost:5555/exercises
```

```json
{
  "name": "Squat",
  "category": "strength",
  "equipment_needed": true
}
```

Add an exercise to a workout:

```text
POST http://localhost:5555/workouts/1/exercises/1/workout_exercises
```

```json
{
  "reps": 10,
  "sets": 3
}
```

## Validations

The API validates data in multiple places:

- Database constraints check required values, positive numbers, valid categories, and unique exercise names.
- Model validations prevent invalid names, categories, future workout dates, and invalid workout durations.
- Schema validations check request data before creating records.
