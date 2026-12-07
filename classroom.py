import random
import string

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import ClassRoom, Enrollment

classroom_bp = Blueprint("classroom", __name__)


def _generate_join_code():
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if not ClassRoom.query.filter_by(join_code=code).first():
            return code


@classroom_bp.route("/classrooms")
@login_required
def list_classrooms():
    if current_user.is_faculty():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
    elif current_user.is_student():
        enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
        classrooms = [e.classroom for e in enrollments]
    else:
        classrooms = ClassRoom.query.all()
    return render_template("classrooms.html", classrooms=classrooms)


@classroom_bp.route("/classrooms/create", methods=["POST"])
@login_required
def create_classroom():
    if not current_user.is_faculty():
        flash("Only faculty can create classes.", "error")
        return redirect(url_for("classroom.list_classrooms"))

    name = request.form.get("name", "").strip()
    subject = request.form.get("subject", "").strip()
    if not name or not subject:
        flash("Class name and subject are required.", "error")
        return redirect(url_for("classroom.list_classrooms"))

    classroom = ClassRoom(
        name=name,
        subject=subject,
        faculty_id=current_user.id,
        join_code=_generate_join_code(),
    )
    db.session.add(classroom)
    db.session.commit()

    flash(f"Class created. Share join code {classroom.join_code} with students.", "success")
    return redirect(url_for("classroom.list_classrooms"))


@classroom_bp.route("/classrooms/join", methods=["POST"])
@login_required
def join_classroom():
    if not current_user.is_student():
        flash("Only students can join classes.", "error")
        return redirect(url_for("classroom.list_classrooms"))

    code = request.form.get("join_code", "").strip().upper()
    classroom = ClassRoom.query.filter_by(join_code=code).first()
    if not classroom:
        flash("Invalid join code.", "error")
        return redirect(url_for("classroom.list_classrooms"))

    existing = Enrollment.query.filter_by(
        student_id=current_user.id, classroom_id=classroom.id
    ).first()
    if existing:
        flash("You're already enrolled in this class.", "info")
        return redirect(url_for("classroom.list_classrooms"))

    enrollment = Enrollment(student_id=current_user.id, classroom_id=classroom.id)
    db.session.add(enrollment)
    db.session.commit()

    flash(f"Joined {classroom.name}.", "success")
    return redirect(url_for("classroom.list_classrooms"))
