import json
from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db
from models import ClassRoom, Enrollment, TimetableEntry

timetable_bp = Blueprint("timetable", __name__)

DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _validate_time(value: str) -> bool:
    try:
        datetime.strptime(value, "%H:%M")
        return True
    except ValueError:
        return False


def _normalize_import_payload(payload):
    if isinstance(payload, str):
        payload = json.loads(payload)

    if not isinstance(payload, list):
        raise ValueError("The timetable import payload must be a JSON array.")

    normalized = []
    for index, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Entry #{index} must be an object.")

        day = str(item.get("day", "")).strip()
        start_time = str(item.get("start_time", "")).strip()
        end_time = str(item.get("end_time", "")).strip()
        subject = str(item.get("subject", "")).strip()
        room = str(item.get("room", "") or "TBD").strip() or "TBD"

        if not all([day, start_time, end_time, subject]):
            raise ValueError(f"Entry #{index} is missing one of day, start_time, end_time, or subject.")
        if day not in DAYS_OF_WEEK:
            raise ValueError(f"Entry #{index} has an invalid day value: {day}")
        if not _validate_time(start_time) or not _validate_time(end_time):
            raise ValueError(f"Entry #{index} must use 24-hour HH:MM values.")
        if start_time >= end_time:
            raise ValueError(f"Entry #{index} must have a start time earlier than the end time.")

        normalized.append(
            {
                "day": day,
                "start_time": start_time,
                "end_time": end_time,
                "subject": subject,
                "room": room,
            }
        )

    return normalized


@timetable_bp.route("/timetable")
@login_required
def view_timetable():
    if current_user.is_faculty():
        classrooms = ClassRoom.query.filter_by(faculty_id=current_user.id).all()
        selected_id = request.args.get("classroom_id", type=int)
        selected_classroom = None
        entries = []
        if selected_id:
            selected_classroom = ClassRoom.query.get(selected_id)
        elif classrooms:
            selected_classroom = classrooms[0]

        if selected_classroom:
            entries = (
                TimetableEntry.query.filter_by(classroom_id=selected_classroom.id)
                .order_by(TimetableEntry.day, TimetableEntry.start_time)
                .all()
            )
        return render_template(
            "timetable_faculty.html",
            classrooms=classrooms,
            selected_classroom=selected_classroom,
            entries=entries,
            days=DAYS_OF_WEEK,
        )

    if current_user.is_student():
        enrollments = Enrollment.query.filter_by(student_id=current_user.id).all()
        classroom_ids = [e.classroom_id for e in enrollments]
        entries = (
            TimetableEntry.query.filter(TimetableEntry.classroom_id.in_(classroom_ids))
            .order_by(TimetableEntry.day, TimetableEntry.start_time)
            .all()
            if classroom_ids
            else []
        )
        return render_template("timetable_student.html", entries=entries)

    # Admin sees all timetables for quick review.
    entries = TimetableEntry.query.order_by(TimetableEntry.day, TimetableEntry.start_time).all()
    return render_template("timetable_admin.html", entries=entries)


@timetable_bp.route("/timetable/<int:classroom_id>/add", methods=["POST"])
@login_required
def add_timetable_entry(classroom_id):
    classroom = ClassRoom.query.get_or_404(classroom_id)
    if classroom.faculty_id != current_user.id:
        flash("You don't have permission to update this timetable.", "error")
        return redirect(url_for("timetable.view_timetable"))

    day = request.form.get("day")
    start_time = request.form.get("start_time", "").strip()
    end_time = request.form.get("end_time", "").strip()
    subject = request.form.get("subject", "").strip()
    room = request.form.get("room", "").strip()

    if not all([day, start_time, end_time, subject, room]):
        flash("All timetable fields are required.", "error")
        return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))

    if day not in DAYS_OF_WEEK:
        flash("Invalid day selected.", "error")
        return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))
    if not _validate_time(start_time) or not _validate_time(end_time):
        flash("Timetable times must use 24-hour HH:MM format.", "error")
        return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))
    if start_time >= end_time:
        flash("The start time must be earlier than the end time.", "error")
        return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))

    entry = TimetableEntry(
        classroom_id=classroom_id,
        day=day,
        start_time=start_time,
        end_time=end_time,
        subject=subject,
        room=room,
        created_by=current_user.id,
    )
    db.session.add(entry)
    db.session.commit()

    flash("Timetable entry added.", "success")
    return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))


@timetable_bp.route("/timetable/<int:classroom_id>/import", methods=["POST"])
@login_required
def import_timetable_entries(classroom_id):
    classroom = ClassRoom.query.get_or_404(classroom_id)
    if classroom.faculty_id != current_user.id:
        flash("You don't have permission to update this timetable.", "error")
        return redirect(url_for("timetable.view_timetable"))

    payload = request.form.get("entries_json", "").strip()
    if not payload:
        payload = request.get_json(silent=True)

    try:
        entries = _normalize_import_payload(payload)
    except Exception as exc:
        flash(f"Invalid timetable JSON: {exc}", "error")
        return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))

    try:
        for item in entries:
            db.session.add(
                TimetableEntry(
                    classroom_id=classroom_id,
                    day=item["day"],
                    start_time=item["start_time"],
                    end_time=item["end_time"],
                    subject=item["subject"],
                    room=item["room"],
                    created_by=current_user.id,
                )
            )
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash("Unable to import the timetable entries right now.", "error")
        return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))

    flash(f"Imported {len(entries)} timetable entries.", "success")
    return redirect(url_for("timetable.view_timetable", classroom_id=classroom_id))
