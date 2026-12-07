import json
from collections import Counter

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user

from extensions import db
from models import Quiz, Question, QuizAttempt, ClassRoom, Enrollment
import ai_engine

quiz_bp = Blueprint("quiz", __name__)


@quiz_bp.route("/quizzes")
@login_required
def list_quizzes():
    if current_user.is_faculty():
        quizzes = Quiz.query.filter_by(created_by=current_user.id).order_by(Quiz.created_at.desc()).all()
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
        return render_template("quiz_list.html", quizzes=quizzes, classrooms=classrooms)

    # student view: quizzes from enrolled classrooms + attempt status
    enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
    classroom_ids = [e.classroom_id for e in enrollments]
    quizzes = (
        Quiz.query.filter(Quiz.classroom_id.in_(classroom_ids)).order_by(Quiz.created_at.desc()).all()
        if classroom_ids else []
    )
    attempted_ids = {
        a.quiz_id for a in QuizAttempt.query.filter_by(student_id=current_user.id).all()
    }
    return render_template("quiz_list.html", quizzes=quizzes, attempted_ids=attempted_ids)


@quiz_bp.route("/quizzes/create", methods=["POST"])
@login_required
def create_quiz():
    if not current_user.is_faculty():
        flash("Only faculty can create quizzes.", "error")
        return redirect(url_for("quiz.list_quizzes"))

    topic = request.form.get("topic", "").strip()
    difficulty = request.form.get("difficulty", "medium")
    num_questions = int(request.form.get("num_questions", 5))
    classroom_id = request.form.get("classroom_id") or None

    if not topic:
        flash("Please provide a topic for the quiz.", "error")
        return redirect(url_for("quiz.list_quizzes"))

    try:
        generated = ai_engine.generate_quiz(topic, difficulty, num_questions)
    except Exception as exc:
        flash(f"AI service error while generating quiz: {exc}", "error")
        return redirect(url_for("quiz.list_quizzes"))

    if not generated:
        flash("Could not generate questions. Try a different topic.", "error")
        return redirect(url_for("quiz.list_quizzes"))

    quiz = Quiz(
        title=f"{topic} ({difficulty})",
        topic=topic,
        difficulty=difficulty,
        classroom_id=classroom_id,
        created_by=current_user.id,
    )
    db.session.add(quiz)
    db.session.flush()  # get quiz.id before commit

    for q in generated:
        options = q.get("options", {})
        question = Question(
            quiz_id=quiz.id,
            question_text=q.get("question", ""),
            option_a=options.get("A", ""),
            option_b=options.get("B", ""),
            option_c=options.get("C", ""),
            option_d=options.get("D", ""),
            correct_option=q.get("correct_option", "A"),
            explanation=q.get("explanation", ""),
        )
        db.session.add(question)

    db.session.commit()
    flash(f"Quiz '{quiz.title}' created with {len(generated)} questions.", "success")
    return redirect(url_for("quiz.list_quizzes"))


@quiz_bp.route("/quizzes/<int:quiz_id>/take")
@login_required
def take_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    already = QuizAttempt.query.filter_by(quiz_id=quiz_id, student_id=current_user.id).first()
    if already:
        return redirect(url_for("quiz.quiz_result", attempt_id=already.id))
    return render_template("quiz_take.html", quiz=quiz)


@quiz_bp.route("/quizzes/<int:quiz_id>/submit", methods=["POST"])
@login_required
def submit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    answers = {}
    score = 0

    for question in quiz.questions:
        chosen = request.form.get(f"question_{question.id}")
        answers[str(question.id)] = chosen
        if chosen and chosen == question.correct_option:
            score += 1

    attempt = QuizAttempt(
        quiz_id=quiz.id,
        student_id=current_user.id,
        score=score,
        total_questions=len(quiz.questions),
        answers_json=json.dumps(answers),
    )

    # weak topic tagging: if the student scored under 60%, flag this quiz's topic as weak
    if quiz.questions and (score / len(quiz.questions)) < 0.6:
        attempt.weak_topics = quiz.topic

    db.session.add(attempt)
    db.session.commit()

    return redirect(url_for("quiz.quiz_result", attempt_id=attempt.id))


@quiz_bp.route("/attempts/<int:attempt_id>")
@login_required
def quiz_result(attempt_id):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    quiz = Quiz.query.get_or_404(attempt.quiz_id)
    answers = json.loads(attempt.answers_json) if attempt.answers_json else {}
    return render_template("quiz_result.html", attempt=attempt, quiz=quiz, answers=answers)


@quiz_bp.route("/progress")
@login_required
def progress():
    attempts = (
        QuizAttempt.query.filter_by(student_id=current_user.id)
        .order_by(QuizAttempt.taken_at.asc())
        .all()
    )

    weak_topics = [a.weak_topics for a in attempts if a.weak_topics]
    weak_counter = Counter(weak_topics)
    top_weak = [topic for topic, _ in weak_counter.most_common(5)]

    avg_score = round(sum(a.percentage for a in attempts) / len(attempts), 1) if attempts else 0
    attempt_labels = [a.taken_at.strftime('%d %b') for a in attempts]
    attempt_scores = [a.percentage for a in attempts]

    recommendation = ""
    try:
        recommendation = ai_engine.recommend_focus_areas(top_weak, avg_score)
    except Exception:
        recommendation = "Recommendation unavailable right now — check your AI service configuration."

    return render_template(
        "progress.html",
        attempts=attempts,
        avg_score=avg_score,
        weak_topics=top_weak,
        recommendation=recommendation,
        attempt_labels=attempt_labels,
        attempt_scores=attempt_scores,
    )
