from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from extensions import db
from models import User, ClassRoom, Note, QuizAttempt, Quiz

admin_bp = Blueprint("admin", __name__)


def _require_admin():
    return current_user.is_authenticated and current_user.is_admin()


@admin_bp.route("/admin/users")
@login_required
def manage_users():
    if not _require_admin():
        flash("Admin access required.", "error")
        return redirect(url_for("core.dashboard"))

    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin_users.html", users=users)


@admin_bp.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@login_required
def delete_user(user_id):
    if not _require_admin():
        flash("Admin access required.", "error")
        return redirect(url_for("core.dashboard"))

    if user_id == current_user.id:
        flash("You can't delete your own account.", "error")
        return redirect(url_for("admin.manage_users"))

    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f"Removed {user.name}.", "success")
    return redirect(url_for("admin.manage_users"))


@admin_bp.route("/admin/reports")
@login_required
def reports():
    if not _require_admin():
        flash("Admin access required.", "error")
        return redirect(url_for("core.dashboard"))

    classrooms = ClassRoom.query.all()
    top_quizzes = (
        Quiz.query.order_by(Quiz.created_at.desc()).limit(10).all()
    )
    total_attempts = QuizAttempt.query.count()
    avg_score = 0
    all_attempts = QuizAttempt.query.all()
    if all_attempts:
        avg_score = round(sum(a.percentage for a in all_attempts) / len(all_attempts), 1)

    return render_template(
        "admin_reports.html",
        classrooms=classrooms,
        top_quizzes=top_quizzes,
        total_attempts=total_attempts,
        avg_score=avg_score,
        total_notes=Note.query.count(),
    )
