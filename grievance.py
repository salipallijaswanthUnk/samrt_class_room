from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import Grievance, User

grievance_bp = Blueprint("grievance", __name__)


@grievance_bp.route("/grievances")
@login_required
def list_grievances():
    if current_user.is_student():
        grievances = Grievance.query.filter_by(student_id=current_user.id).order_by(Grievance.created_at.desc()).all()
        return render_template("grievances_student.html", grievances=grievances)

    if current_user.is_admin():
        grievances = Grievance.query.order_by(Grievance.created_at.desc()).all()
        return render_template("grievances_admin.html", grievances=grievances)

    flash("Access denied.", "error")
    return redirect(url_for("core.dashboard"))


@grievance_bp.route("/grievances/submit", methods=["POST"])
@login_required
def submit_grievance():
    if not current_user.is_student():
        flash("Only students can submit grievances.", "error")
        return redirect(url_for("grievance.list_grievances"))

    category = request.form.get("category", "").strip()
    description = request.form.get("description", "").strip()

    if not category or not description:
        flash("Both category and description are required.", "error")
        return redirect(url_for("grievance.list_grievances"))

    grievance = Grievance(
        student_id=current_user.id,
        category=category,
        description=description,
        status="open",
    )
    db.session.add(grievance)
    db.session.commit()

    flash("Grievance submitted.", "success")
    return redirect(url_for("grievance.list_grievances"))


@grievance_bp.route("/grievances/<int:grievance_id>/update", methods=["POST"])
@login_required
def update_grievance(grievance_id):
    if not current_user.is_admin():
        flash("Only admin can update grievance status.", "error")
        return redirect(url_for("grievance.list_grievances"))

    grievance = Grievance.query.get_or_404(grievance_id)
    status = request.form.get("status")
    if status not in ("open", "in progress", "resolved"):
        flash("Invalid status.", "error")
        return redirect(url_for("grievance.list_grievances"))

    grievance.status = status
    db.session.commit()
    flash("Grievance status updated.", "success")
    return redirect(url_for("grievance.list_grievances"))
