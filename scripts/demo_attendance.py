import os
import sys

# ensure project root is importable when running this script
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app
from extensions import db
from models import User, ClassRoom, Enrollment, Attendance

app = create_app()

FAC_EMAIL = "faculty@example.com"
FAC_PW = "faculty_pass"
STU_EMAIL = "student@example.com"
STU_PW = "student_pass"

with app.app_context():
    # create users if missing
    faculty = User.query.filter_by(email=FAC_EMAIL).first()
    if not faculty:
        faculty = User(name="Demo Faculty", email=FAC_EMAIL, role="faculty")
        faculty.set_password(FAC_PW)
        db.session.add(faculty)
        db.session.commit()
        print("Created faculty:", FAC_EMAIL)

    student = User.query.filter_by(email=STU_EMAIL).first()
    if not student:
        student = User(name="Demo Student", email=STU_EMAIL, role="student")
        student.set_password(STU_PW)
        db.session.add(student)
        db.session.commit()
        print("Created student:", STU_EMAIL)

    # create a classroom for faculty
    classroom = ClassRoom.query.filter_by(name="Demo Class", faculty_id=faculty.id).first()
    if not classroom:
        classroom = ClassRoom(name="Demo Class", subject="Demo", faculty_id=faculty.id, join_code="DEMO01")
        db.session.add(classroom)
        db.session.commit()
        print("Created classroom Demo Class, id=", classroom.id)

    # enroll student
    enrollment = Enrollment.query.filter_by(student_id=student.id, classroom_id=classroom.id).first()
    if not enrollment:
        enrollment = Enrollment(student_id=student.id, classroom_id=classroom.id)
        db.session.add(enrollment)
        db.session.commit()
        print("Enrolled student in Demo Class")

    # Use test client to log in and mark attendance
    client = app.test_client()

    # login as faculty
    resp = client.post('/login', data={'email': FAC_EMAIL, 'password': FAC_PW}, follow_redirects=True)
    if resp.status_code != 200:
        print('Login failed:', resp.status_code)
    else:
        print('Logged in as faculty')

    # prepare attendance form
    form = {f"status_{student.id}": 'present'}

    mark_url = f"/attendance/{classroom.id}/mark"
    resp = client.post(mark_url, data=form, follow_redirects=True)
    print('Posted attendance, status code:', resp.status_code)

    # verify
    record = Attendance.query.filter_by(classroom_id=classroom.id, student_id=student.id).order_by(Attendance.date.desc()).first()
    if record:
        print('Attendance recorded:', record.student_id, record.status, record.date, 'marked_by', record.marked_by)
    else:
        print('No attendance record found')
