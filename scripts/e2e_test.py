import re
import requests

BASE = 'http://127.0.0.1:5000'

def get_csrf(html):
    m = re.search(r'name=["\']csrf_token["\']\s+value=["\']([^"\']+)["\']', html)
    if m:
        return m.group(1)
    m = re.search(r'<meta name="csrf-token" content="([^"]+)">', html)
    if m:
        return m.group(1)
    return None


def register(session, name, email, password, role='student'):
    r = session.get(BASE + '/register')
    token = get_csrf(r.text)
    payload = {'name': name, 'email': email, 'password': password, 'role': role}
    if token:
        payload['csrf_token'] = token
    r = session.post(BASE + '/register', data=payload)
    return r


def login(session, email, password):
    r = session.get(BASE + '/login')
    token = get_csrf(r.text)
    payload = {'email': email, 'password': password}
    if token:
        payload['csrf_token'] = token
    r = session.post(BASE + '/login', data=payload, allow_redirects=True)
    return r


def create_class(session, name, subject):
    r = session.get(BASE + '/classrooms')
    token = get_csrf(r.text)
    payload = {'name': name, 'subject': subject}
    if token:
        payload['csrf_token'] = token
    r = session.post(BASE + '/classrooms/create', data=payload, allow_redirects=True)
    return r


def get_join_code(session):
    r = session.get(BASE + '/classrooms')
    m = re.search(r'class="join-code-pill">([A-Z0-9]{6})<', r.text)
    return m.group(1) if m else None


def join_class(session, code):
    r = session.get(BASE + '/classrooms')
    token = get_csrf(r.text)
    payload = {'join_code': code}
    if token:
        payload['csrf_token'] = token
    r = session.post(BASE + '/classrooms/join', data=payload, allow_redirects=True)
    return r


def mark_attendance(session, classroom_id):
    url = f'{BASE}/attendance/{classroom_id}/mark'
    r = session.get(url)
    token = get_csrf(r.text)
    # find student ids from name attributes like status_123
    ids = re.findall(r'name=["\']status_(\d+)["\']', r.text)
    payload = {}
    for sid in ids:
        payload[f'status_{sid}'] = 'present'
    if token:
        payload['csrf_token'] = token
    r = session.post(url, data=payload, allow_redirects=True)
    return r


if __name__ == '__main__':
    admin_email = 'faculty1@example.test'
    admin_pass = 'password123'
    student_email = 'student1@example.test'
    student_pass = 'password123'

    # Faculty session
    faculty = requests.Session()
    print('Registering faculty...')
    print(register(faculty, 'Faculty One', admin_email, admin_pass, role='faculty').status_code)
    print('Logging in faculty...')
    print(login(faculty, admin_email, admin_pass).status_code)
    print('Creating class...')
    print(create_class(faculty, 'CS301 Section A', 'Data Structures').status_code)
    code = get_join_code(faculty)
    print('Join code:', code)

    # Student session
    student = requests.Session()
    print('Registering student...')
    print(register(student, 'Student One', student_email, student_pass, role='student').status_code)
    print('Logging in student...')
    print(login(student, student_email, student_pass).status_code)
    print('Joining class...')
    print(join_class(student, code).status_code)

    # Find classroom id from classrooms page (faculty view)
    r = faculty.get(BASE + '/classrooms')
    m = re.search(r'href="/attendance/(\d+)/mark"', r.text)
    classroom_id = m.group(1) if m else None
    print('Classroom id:', classroom_id)

    print('Marking attendance...')
    print(mark_attendance(faculty, classroom_id).status_code)

    print('E2E test completed')
