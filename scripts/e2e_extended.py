import re
import requests
import os
import io
import sys
from pathlib import Path

# Ensure repo root is on sys.path so we can import app and models when needed
repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root))

BASE = 'http://127.0.0.1:5000'


def get_csrf(html):
    m = re.search(r'name=["\']csrf_token["\']\s+value=["\']([^"\']+)["\']', html)
    if m:
        return m.group(1)
    m = re.search(r'<meta name="csrf-token" content="([^"]+)">', html)
    if m:
        return m.group(1)
    return None


def login(session, email, password):
    r = session.get(BASE + '/login')
    token = get_csrf(r.text)
    payload = {'email': email, 'password': password}
    if token:
        payload['csrf_token'] = token
    r = session.post(BASE + '/login', data=payload, allow_redirects=True)
    return r


def create_quiz(session, topic, difficulty, num_questions, classroom_id=None):
    r = session.get(BASE + '/quizzes')
    token = get_csrf(r.text)
    payload = {'topic': topic, 'difficulty': difficulty, 'num_questions': str(num_questions)}
    if classroom_id:
        payload['classroom_id'] = str(classroom_id)
    if token:
        payload['csrf_token'] = token
    r = session.post(BASE + '/quizzes/create', data=payload, allow_redirects=True)
    return r


def fallback_create_quiz_direct(topic, difficulty, num_questions, created_by, classroom_id=None):
    # create a simple quiz directly in the DB using app context
    from app import app
    from models import Quiz, Question
    with app.app_context():
        quiz = Quiz(title=f"{topic} ({difficulty})", topic=topic, difficulty=difficulty, classroom_id=classroom_id, created_by=created_by)
        from extensions import db
        db.session.add(quiz)
        db.session.flush()
        for i in range(1, num_questions+1):
            q = Question(quiz_id=quiz.id, question_text=f"Sample question {i}?", option_a='A1', option_b='B1', option_c='C1', option_d='D1', correct_option='A', explanation='Because A')
            db.session.add(q)
        db.session.commit()
        return quiz.id


def find_quiz_id(session):
    r = session.get(BASE + '/quizzes')
    m = re.search(r'href="/quizzes/(\d+)/take"', r.text)
    return m.group(1) if m else None


def take_and_submit_quiz(session, quiz_id):
    r = session.get(f'{BASE}/quizzes/{quiz_id}/take')
    token = get_csrf(r.text)
    qids = re.findall(r'name="question_(\d+)"', r.text)
    payload = {}
    for qid in qids:
        payload[f'question_{qid}'] = 'A'
    if token:
        payload['csrf_token'] = token
    r = session.post(f'{BASE}/quizzes/{quiz_id}/submit', data=payload, allow_redirects=True)
    return r


def upload_note_text(session, text, title='Test Note'):
    r = session.get(BASE + '/notes')
    token = get_csrf(r.text)
    # create in-memory text file
    f = io.BytesIO(text.encode('utf-8'))
    f.name = 'test.txt'
    files = {'file': ('test.txt', f, 'text/plain')}
    data = {'title': title}
    if token:
        data['csrf_token'] = token
    r = session.post(BASE + '/notes/upload', files=files, data=data, allow_redirects=True)
    return r


def view_latest_note(session):
    r = session.get(BASE + '/notes')
    m = re.search(r'href="/notes/(\d+)"', r.text)
    if not m:
        return None, None
    nid = m.group(1)
    r2 = session.get(f'{BASE}/notes/{nid}')
    return nid, r2


def ask_chatbot(session, question):
    # get CSRF token from meta
    r = session.get(BASE + '/chatbot')
    token = get_csrf(r.text)
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['X-CSRFToken'] = token
    r = session.post(BASE + '/chatbot/ask', json={'question': question}, headers=headers, stream=True)
    text = ''
    try:
        for chunk in r.iter_content(chunk_size=1024):
            if chunk:
                text += chunk.decode('utf-8', errors='ignore')
    except Exception as e:
        text = f'ERROR: {e}'
    return r.status_code, text


if __name__ == '__main__':
    faculty_email = 'faculty1@example.test'
    faculty_pass = 'password123'
    student_email = 'student1@example.test'
    student_pass = 'password123'

    faculty = requests.Session()
    student = requests.Session()

    print('Logging in faculty...')
    print(login(faculty, faculty_email, faculty_pass).status_code)

    # Try to create quiz; if AI not configured, fallback to direct DB insert
    print('Attempting to create quiz (may use AI)...')
    resp = create_quiz(faculty, 'Linear Algebra', 'easy', 3)
    html = resp.text if resp is not None else ''
    if 'AI service error' in html or 'Could not generate questions' in html:
        print('AI failed — creating quiz directly in DB')
        # find faculty id by visiting classrooms or using models
        from app import app
        with app.app_context():
            from models import User
            user = User.query.filter_by(email=faculty_email).first()
            fid = user.id if user else None
        qid = fallback_create_quiz_direct('Linear Algebra', 'easy', 3, created_by=fid)
    else:
        qid = find_quiz_id(faculty)
    print('Quiz id:', qid)

    # Student takes quiz
    print('Logging in student...')
    print(login(student, student_email, student_pass).status_code)
    print('Taking and submitting quiz...')
    print(take_and_submit_quiz(student, qid).status_code)

    # Upload note and view summary
    print('Uploading a note (text)...')
    r = upload_note_text(student, 'These are sample lecture notes about matrices and vectors.')
    print('Upload response:', r.status_code)
    nid, view = view_latest_note(student)
    print('Viewed note id:', nid)
    if view is not None:
        if 'Could not generate summary' in view.text:
            print('AI summary unavailable for note (likely no API key).')
        else:
            print('Note summary fetched; length', len(view.text))

    # Chatbot
    print('Testing chatbot (may fail without API key)...')
    status, content = ask_chatbot(student, 'Explain eigenvalues in simple terms.')
    print('Chatbot response code:', status)
    print('Chatbot response snippet:', content[:200])

    print('Extended E2E completed')
