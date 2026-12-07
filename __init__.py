from routes.core import core_bp
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.attendance import attendance_bp
from routes.chatbot import chatbot_bp
from routes.circulars import circulars_bp
from routes.classroom import classroom_bp
from routes.exams import exams_bp
from routes.grievance import grievance_bp
from routes.notes import notes_bp
from routes.quiz import quiz_bp
from routes.survey import survey_bp
from routes.timetable import timetable_bp


def register_routes(app):
    app.register_blueprint(core_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(circulars_bp)
    app.register_blueprint(classroom_bp)
    app.register_blueprint(exams_bp)
    app.register_blueprint(grievance_bp)
    app.register_blueprint(notes_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(survey_bp)
    app.register_blueprint(timetable_bp)