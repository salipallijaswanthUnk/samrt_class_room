from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import ClassRoom, Circular

circulars_bp = Blueprint("circulars", __name__)


@circulars_bp.route("/circulars")
@login_required
def list_circulars():
    if current_user.is_faculty() or current_user.is_admin():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all() if current_user.is_faculty() else ClassRoom.query.all()
        circulars = Circular.query.order_by(Circular.created_at.desc()).all()
        return render_template("circulars_faculty.html", classrooms=classrooms, circulars=circulars)

    target_classroom_ids = [e.classroom_id for e in current_user.enrollments] if hasattr(current_user, 'enrollments') else []
    circulars = Circular.query.filter(
        (Circular.target_classroom_id.is_(None)) | (Circular.target_classroom_id.in_(target_classroom_ids))
    ).order_by(Circular.created_at.desc()).all()
    return render_template("circulars_student.html", circulars=circulars)


@circulars_bp.route("/circulars/create", methods=["POST"])
@login_required
def create_circular():
    if not (current_user.is_faculty() or current_user.is_admin()):
        flash("Permission denied.", "error")
        return redirect(url_for("circulars.list_circulars"))

    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    target_classroom_id = request.form.get("target_classroom_id") or None
    if target_classroom_id:
        target_classroom_id = int(target_classroom_id)

    if not title or not body:
        flash("Title and body are required.", "error")
        return redirect(url_for("circulars.list_circulars"))

    circular = Circular(
        title=title,
        body=body,
        posted_by=current_user.id,
        target_classroom_id=target_classroom_id,
    )
    db.session.add(circular)
    db.session.commit()

    flash("Circular posted successfully.", "success")
    return redirect(url_for("circulars.list_circulars"))
