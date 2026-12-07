# Smart Classroom

Smart Classroom is a Flask-based learning management application for students,
faculty, and administrators. It combines classroom management with attendance,
notes, quizzes, exams, circulars, surveys, timetables, grievances, progress
tracking, and an AI-assisted study interface.

## Features

- Role-based dashboards for students, faculty, and administrators
- Classroom creation and join codes
- Attendance marking and reports
- PDF, DOCX, and TXT note uploads with summaries and key points
- Automatic quiz generation and quiz attempts
- Exam and score management
- Circulars and timetable management
- Student grievances and survey responses
- Progress reports and weak-topic recommendations
- Chat interface grounded in uploaded note context

## Requirements

- Python 3.9 or later
- Flask and the dependencies listed in `requirements.txt`

## Setup

From the project directory, create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the development server:

```powershell
python app.py
```

Open <http://127.0.0.1:5000> in a browser.

The app initializes a SQLite database at `instance/smart_classroom.db` and
creates the required tables automatically on startup.

## Configuration

Set a secret key in the environment before running a production or shared
deployment:

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-value"
python app.py
```

The default development secret key is suitable only for local testing.

## Accounts

New accounts can register as a student or faculty member. Administrator
accounts are not offered through public registration and must be created
directly in the database or by an authorized administrator workflow.

## Supported Uploads

Notes can be uploaded in these formats:

- PDF
- DOCX
- TXT

Uploads are stored in `static/uploads/`.

## AI Behavior

The included AI engine provides local placeholder summaries, quiz questions,
recommendations, and note-context chatbot responses. It does not call an
external AI API unless additional integration is added.
