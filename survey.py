from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import ClassRoom, Enrollment, Survey, SurveyQuestion, SurveyResponse

survey_bp = Blueprint("survey", __name__)


@survey_bp.route("/surveys")
@login_required
def list_surveys():
    if current_user.is_faculty() or current_user.is_admin():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all() if current_user.is_faculty() else ClassRoom.query.all()
        surveys = Survey.query.order_by(Survey.created_at.desc()).all()
        return render_template("surveys_faculty.html", surveys=surveys, classrooms=classrooms)

    enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
    classroom_ids = [e.classroom_id for e in enrollments]
    surveys = Survey.query.filter(
        (Survey.target_classroom_id.is_(None)) | (Survey.target_classroom_id.in_(classroom_ids))
    ).order_by(Survey.created_at.desc()).all()
    completed_ids = {r.survey_id for r in SurveyResponse.query.filter_by(student_id=current_user.id).all()}
    return render_template("surveys_student.html", surveys=surveys, completed_ids=completed_ids)


@survey_bp.route("/surveys/create", methods=["POST"])
@login_required
def create_survey():
    if not (current_user.is_faculty() or current_user.is_admin()):
        flash("Permission denied.", "error")
        return redirect(url_for("survey.list_surveys"))

    title = request.form.get("title", "").strip()
    target_classroom_id = request.form.get("target_classroom_id") or None
    if target_classroom_id:
        target_classroom_id = int(target_classroom_id)

    questions = []
    for index in range(1, 6):
        text = request.form.get(f"question_{index}", "").strip()
        qtype = request.form.get(f"question_{index}_type")
        choices = request.form.get(f"question_{index}_choices", "").strip()
        if text:
            questions.append((text, qtype, choices))

    if not title or not questions:
        flash("Survey title and at least one question are required.", "error")
        return redirect(url_for("survey.list_surveys"))

    survey = Survey(title=title, target_classroom_id=target_classroom_id, created_by=current_user.id)
    db.session.add(survey)
    db.session.flush()

    for text, qtype, choices in questions:
        db.session.add(
            SurveyQuestion(
                survey_id=survey.id,
                question_text=text,
                question_type=qtype,
                choices=choices if qtype == "multiple-choice" else None,
            )
        )

    db.session.commit()
    flash("Survey created successfully.", "success")
    return redirect(url_for("survey.list_surveys"))


@survey_bp.route("/surveys/<int:survey_id>")
@login_required
def view_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    existing = SurveyResponse.query.filter_by(survey_id=survey.id, student_id=current_user.id).first()
    if current_user.is_student() and existing:
        return redirect(url_for("survey.survey_results", survey_id=survey.id))

    questions = SurveyQuestion.query.filter_by(survey_id=survey.id).all()
    return render_template("survey_take.html", survey=survey, questions=questions, existing=existing)


@survey_bp.route("/surveys/<int:survey_id>/submit", methods=["POST"])
@login_required
def submit_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    if not current_user.is_student():
        flash("Only students can submit survey responses.", "error")
        return redirect(url_for("survey.list_surveys"))

    responses = []
    questions = SurveyQuestion.query.filter_by(survey_id=survey.id).all()
    for question in questions:
        answer = request.form.get(f"question_{question.id}", "").strip()
        if answer:
            responses.append(SurveyResponse(
                survey_id=survey.id,
                student_id=current_user.id,
                question_id=question.id,
                answer_text=answer,
            ))

    if not responses:
        flash("Please answer at least one question.", "error")
        return redirect(url_for("survey.view_survey", survey_id=survey.id))

    db.session.add_all(responses)
    db.session.commit()
    flash("Survey submitted. Thank you!", "success")
    return redirect(url_for("survey.list_surveys"))


@survey_bp.route("/surveys/<int:survey_id>/results")
@login_required
def survey_results(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    if not (current_user.is_faculty() or current_user.is_admin()):
        flash("Access denied.", "error")
        return redirect(url_for("survey.list_surveys"))

    questions = SurveyQuestion.query.filter_by(survey_id=survey.id).all()
    responses = SurveyResponse.query.filter_by(survey_id=survey.id).all()
    return render_template(
        "survey_results.html",
        survey=survey,
        questions=questions,
        responses=responses,
    )
