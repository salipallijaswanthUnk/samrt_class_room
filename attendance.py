from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import Attendance, ClassRoom, Enrollment

attendance_bp = Blueprint("attendance", __name__)


@attendance_bp.route("/attendance")
@login_required
def attendance_home():
    if current_user.is_faculty():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
        return render_template("attendance_faculty.html", classrooms=classrooms)

    # student: show their own attendance history
    records = (
        Attendance.query.filter_by(student_id=current_user.id)
        .order_by(Attendance.date.desc())
        .all()
    )
    total = len(records)
    present = len([r for r in records if r.status == "present"])
    pct = round((present / total) * 100, 1) if total else 0
    return render_template("attendance_student.html", records=records, pct=pct)


@attendance_bp.route("/attendance/<int:classroom_id>/mark", methods=["GET", "POST"])
@login_required
def mark_attendance(classroom_id):
    classroom = ClassRoom.query.get_or_404(classroom_id)
    if classroom.faculty_id != current_user.id:
        flash("You don't have access to that class.", "error")
        return redirect(url_for("attendance.attendance_home"))

    enrollments = Enrollment.query.filter_by(classroom_id=classroom_id).all()

    if request.method == "POST":
        today = date.today()
        for enrollment in enrollments:
            status = request.form.get(f"status_{enrollment.student_id}", "absent")

            existing = Attendance.query.filter_by(
                classroom_id=classroom_id, student_id=enrollment.student_id, date=today
            ).first()
            if existing:
                existing.status = status
            else:
                record = Attendance(
                    classroom_id=classroom_id,
                    student_id=enrollment.student_id,
                    date=today,
                    status=status,
                    marked_by=current_user.id,
                )
                db.session.add(record)
        db.session.commit()
        flash("Attendance saved for today.", "success")
        return redirect(url_for("attendance.attendance_home"))

    students = [e.student for e in enrollments]
    return render_template("attendance_mark.html", classroom=classroom, students=students)


@attendance_bp.route("/attendance/<int:classroom_id>/report")
@login_required
def attendance_report(classroom_id):
    classroom = ClassRoom.query.get_or_404(classroom_id)
    if classroom.faculty_id != current_user.id:
        flash("You don't have access to that class.", "error")
        return redirect(url_for("attendance.attendance_home"))

    enrollments = Enrollment.query.filter_by(classroom_id=classroom_id).all()
    report = []
    for enrollment in enrollments:
        records = Attendance.query.filter_by(
            classroom_id=classroom_id, student_id=enrollment.student_id
        ).all()
        total = len(records)
        present = len([r for r in records if r.status == "present"])
        pct = round((present / total) * 100, 1) if total else 0
        report.append({"student": enrollment.student, "total": total, "present": present, "pct": pct})

    return render_template("attendance_report.html", classroom=classroom, report=report)
