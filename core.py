from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

from models import ClassRoom, Enrollment, QuizAttempt, Note, Attendance, Circular
from extensions import db

core_bp = Blueprint("core", __name__)


@core_bp.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("core.dashboard"))
    return render_template("landing.html")


@core_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.is_student():
        enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
        classroom_ids = [e.classroom_id for e in enrollments]
        attempts = (
            QuizAttempt.query.filter_by(student_id=current_user.id)
            .order_by(QuizAttempt.taken_at.desc())
            .limit(5)
            .all()
        )
        avg_score = 0
        all_attempts = QuizAttempt.query.filter_by(student_id=current_user.id).all()
        if all_attempts:
            avg_score = round(sum(a.percentage for a in all_attempts) / len(all_attempts), 1)

        present_count = Attendance.query.filter_by(
            student_id=current_user.id, status="present"
        ).count()
        total_marked = Attendance.query.filter_by(student_id=current_user.id).count()
        attendance_pct = round((present_count / total_marked) * 100, 1) if total_marked else 0

        circulars = Circular.query.filter(
            (Circular.target_classroom_id.is_(None)) | (Circular.target_classroom_id.in_(classroom_ids))
        ).order_by(Circular.created_at.desc()).limit(5).all() if classroom_ids else Circular.query.filter(Circular.target_classroom_id.is_(None)).order_by(Circular.created_at.desc()).limit(5).all()

        return render_template(
            "student_dashboard.html",
            classroom_count=len(classroom_ids),
            recent_attempts=attempts,
            avg_score=avg_score,
            attendance_pct=attendance_pct,
            circulars=circulars,
        )

    if current_user.is_faculty():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
        classroom_ids = [c.id for c in classrooms]
        student_count = Enrollment.query.filter(
            Enrollment.classroom_id.in_(classroom_ids)
        ).count() if classroom_ids else 0
        notes_count = Note.query.filter_by(uploaded_by=current_user.id).count()

        return render_template(
            "faculty_dashboard.html",
            classrooms=classrooms,
            student_count=student_count,
            notes_count=notes_count,
        )

    if current_user.is_admin():
        from models import User
        total_users = User.query.count()
        total_students = User.query.filter_by(role="student").count()
        total_faculty = User.query.filter_by(role="faculty").count()
        total_classrooms = ClassRoom.query.count()
        total_notes = Note.query.count()
        total_quizzes_taken = QuizAttempt.query.count()

        return render_template(
            "admin_dashboard.html",
            total_users=total_users,
            total_students=total_students,
            total_faculty=total_faculty,
            total_classrooms=total_classrooms,
            total_notes=total_notes,
            total_quizzes_taken=total_quizzes_taken,
        )

    return redirect(url_for("auth.login"))
