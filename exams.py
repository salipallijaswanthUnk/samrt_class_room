from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import ClassRoom, Enrollment, Exam, ExamScore, User

exams_bp = Blueprint("exams", __name__)


@exams_bp.route("/exams")
@login_required
def list_exams():
    if current_user.is_faculty():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
        exams = Exam.query.filter(Exam.classroom_id.in_([c.id for c in classrooms])).order_by(Exam.created_at.desc()).all()
        return render_template("exams_faculty.html", exams=exams, classrooms=classrooms)

    if current_user.is_student():
        scores = ExamScore.query.filter_by(student_id=current_user.id).order_by(ExamScore.recorded_at.desc()).all()
        return render_template("report_card.html", scores=scores)

    exams = Exam.query.order_by(Exam.created_at.desc()).all()
    return render_template("exams_admin.html", exams=exams)


@exams_bp.route("/exams/create", methods=["POST"])
@login_required
def create_exam():
    if not current_user.is_faculty():
        flash("Only faculty can create exams.", "error")
        return redirect(url_for("exams.list_exams"))

    classroom_id = request.form.get("classroom_id", type=int)
    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()

    if not classroom_id or not name or not subject:
        flash("All exam fields are required.", "error")
        return redirect(url_for("exams.list_exams"))

    classroom = ClassRoom.query.get_or_404(classroom_id)
    if classroom.faculty_id != current_user.id:
        flash("You don't have access to this classroom.", "error")
        return redirect(url_for("exams.list_exams"))

    exam = Exam(classroom_id=classroom_id, name=name, subject=subject, created_by=current_user.id)
    db.session.add(exam)
    db.session.commit()

    flash("Exam created. Now record student scores.", "success")
    return redirect(url_for("exams.list_exams"))


@exams_bp.route("/exams/<int:exam_id>/record", methods=["GET", "POST"])
@login_required
def record_scores(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if not current_user.is_faculty() or exam.classroom.faculty_id != current_user.id:
        flash("Access denied.", "error")
        return redirect(url_for("exams.list_exams"))

    enrollments = Enrollment.query.filter_by(classroom_id=exam.classroom_id).all()
    if request.method == "POST":
        for enrollment in enrollments:
            score = request.form.get(f"score_{enrollment.student_id}")
            if score is None:
                continue
            try:
                score = float(score)
            except ValueError:
                continue

            existing = ExamScore.query.filter_by(exam_id=exam.id, student_id=enrollment.student_id).first()
            if existing:
                existing.score = score
                existing.recorded_at = datetime.utcnow()
            else:
                db.session.add(
                    ExamScore(
                        exam_id=exam.id,
                        student_id=enrollment.student_id,
                        score=score,
                        recorded_at=datetime.utcnow(),
                    )
                )
        db.session.commit()
        flash("Scores updated.", "success")
        return redirect(url_for("exams.list_exams"))

    return render_template("exam_scores.html", exam=exam, enrollments=enrollments)
