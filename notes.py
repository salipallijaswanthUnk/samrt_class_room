import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user

from extensions import db
from models import Note, ClassRoom, Enrollment
from file_utils import allowed_file, unique_filename, extract_text
import ai_engine

notes_bp = Blueprint("notes", __name__)


@notes_bp.route("/notes")
@login_required
def list_notes():
    if current_user.is_faculty():
        notes = Note.query.filter_by(uploaded_by=current_user.id).order_by(Note.created_at.desc()).all()
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
    elif current_user.is_student():
        enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
        classroom_ids = [e.classroom_id for e in enrollments]
        notes = (
            Note.query.filter(Note.classroom_id.in_(classroom_ids)).order_by(Note.created_at.desc()).all()
            if classroom_ids else []
        )
        classrooms = [e.classroom for e in enrollments]
    else:
        notes, classrooms = Note.query.order_by(Note.created_at.desc()).all(), []

    return render_template("notes.html", notes=notes, classrooms=classrooms)


@notes_bp.route("/notes/upload", methods=["POST"])
@login_required
def upload_note():
    file = request.files.get("file")
    title = request.form.get("title", "").strip()
    classroom_id = request.form.get("classroom_id") or None

    if not file or file.filename == "":
        flash("Please choose a file to upload.", "error")
        return redirect(url_for("notes.list_notes"))

    if not allowed_file(file.filename, current_app.config["ALLOWED_EXTENSIONS"]):
        flash("Only PDF, DOCX, and TXT files are supported.", "error")
        return redirect(url_for("notes.list_notes"))

    stored_name = unique_filename(file.filename)
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], stored_name)
    file.save(save_path)

    raw_text = extract_text(save_path)

    note = Note(
        title=title or file.filename,
        original_filename=file.filename,
        stored_filename=stored_name,
        extracted_text=raw_text,
        classroom_id=classroom_id,
        uploaded_by=current_user.id,
    )
    db.session.add(note)
    db.session.commit()

    flash("Note uploaded. Generating summary...", "success")
    return redirect(url_for("notes.view_note", note_id=note.id))


@notes_bp.route("/notes/<int:note_id>")
@login_required
def view_note(note_id):
    note = Note.query.get_or_404(note_id)

    if not note.summary and note.extracted_text:
        try:
            result = ai_engine.summarize_notes(note.extracted_text)
            note.summary = result.get("summary", "")
            note.key_points = "\n".join(result.get("key_points", []))
            db.session.commit()
        except Exception as exc:
            flash(f"Could not generate summary right now: {exc}", "error")

    key_points = note.key_points.split("\n") if note.key_points else []
    return render_template("note_detail.html", note=note, key_points=key_points)
