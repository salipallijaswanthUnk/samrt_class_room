from flask import Blueprint, render_template, request, jsonify, Response
from flask_login import login_required, current_user
from typing import Optional
from sqlalchemy import false, or_

from extensions import db
from models import ChatLog, Note, Enrollment
import ai_engine

chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/chatbot")
@login_required
def chatbot_page():
    history = (
        ChatLog.query.filter_by(student_id=current_user.id)
        .order_by(ChatLog.created_at.desc())
        .limit(20)
        .all()
    )
    return render_template("chatbot.html", history=list(reversed(history)))


@chatbot_bp.route("/chatbot/ask", methods=["POST"])
@login_required
def ask():
    question = request.json.get("question", "").strip() if request.is_json else request.form.get("question", "").strip()
    if not question:
        return jsonify({"error": "Please type a question."}), 400

    # Build short recent history for conversational context
    recent = (
        ChatLog.query.filter_by(student_id=current_user.id)
        .order_by(ChatLog.created_at.desc())
        .limit(3)
        .all()
    )
    history = []
    for log in reversed(recent):
        history.append({"role": "user", "content": log.question})
        history.append({"role": "assistant", "content": log.answer})

    def _build_note_context() -> Optional[str]:
        enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
        classroom_ids = [e.classroom_id for e in enrollments]
        class_filter = Note.classroom_id.in_(classroom_ids) if classroom_ids else false()
        notes = (
            Note.query.filter(
                or_(Note.uploaded_by == current_user.id, class_filter)
            )
            .order_by(Note.created_at.desc())
            .limit(6)
            .all()
        )
        if not notes:
            return None

        note_parts = []
        for note in notes:
            summary = (note.summary or "").strip()
            content = summary if summary else (note.extracted_text or "").replace("\n", " ").strip()[:420]
            if content:
                note_parts.append(f"{note.title}: {content}")

        return "\n\n".join(note_parts)[:2800] if note_parts else None

    note_context = _build_note_context()

    def generate_answer():
        buffer = []
        try:
            for chunk in ai_engine.ask_chatbot_stream(question, history=history, note_context=note_context):
                buffer.append(chunk)
                yield chunk
        except Exception as exc:
            yield f"AI service error: {exc}"
            return

        answer = "".join(buffer).strip()
        log = ChatLog(student_id=current_user.id, question=question, answer=answer)
        db.session.add(log)
        db.session.commit()

    response = Response(generate_answer(), mimetype="text/plain; charset=utf-8")
    if note_context:
        response.headers["X-Note-Grounded"] = "true"
    return response
