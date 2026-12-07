from docx import Document
from pathlib import Path

content = {
    "title": "Smart Classroom ERP Project Objectives",
    "sections": [
        {
            "heading": "Project Overview",
            "paragraphs": [
                "The Smart Classroom ERP is a web-based platform designed to centralize college classroom workflows, support academic collaboration, and provide students with AI-powered learning assistance.",
            ],
        },
        {
            "heading": "Primary Objectives",
            "paragraphs": [
                "1. Build a role-based classroom management system for students, faculty, and administrators.",
                "2. Enable faculty to create and manage classrooms, timetables, attendance, quizzes, and course resources in one place.",
                "3. Allow students to join classrooms, access notes, see weekly timetables, take quizzes, view attendance, and track progress.",
                "4. Provide an AI chatbot assistant that uses student notes and classroom context to answer questions.",
                "5. Support secure login, classroom enrollment, and permission-based access across different user roles.",
            ],
        },
        {
            "heading": "Functional Objectives",
            "paragraphs": [
                "• User authentication and role management for students, faculty, and admins.",
                "• Classroom creation with course subject, faculty assignment, and join codes.",
                "• Timetable management, including manual entry and bulk JSON import for faculty.",
                "• Note uploading with text extraction and summary capabilities.",
                "• Quiz creation, question management, student attempts, and score tracking.",
                "• Attendance recording and classroom attendance reports.",
                "• AI chatbot integration for answering student questions using OpenAI.",
            ],
        },
        {
            "heading": "Technical Objectives",
            "paragraphs": [
                "• Use Flask as the web framework with SQLAlchemy ORM and SQLite database support.",
                "• Organize application logic using Blueprints, templates, and shared extensions.",
                "• Load configuration from environment variables and use a modular settings file.",
                "• Keep the AI integration encapsulated in a dedicated engine module.",
                "• Provide a clean, responsive UI with shared templates and CSS utilities.",
            ],
        },
        {
            "heading": "Quality and Review Objectives",
            "paragraphs": [
                "• Maintain code clarity through well-structured models, routes, and templates.",
                "• Ensure the application can be launched locally and verified on port 5000.",
                "• Keep the user experience simple for classroom workflow and study support.",
                "• Make the system easy to extend for future modules like exams, surveys, and reports.",
            ],
        },
    ],
}

doc = Document()
doc.add_heading(content["title"], level=0)
for section in content["sections"]:
    doc.add_heading(section["heading"], level=1)
    for paragraph in section["paragraphs"]:
        doc.add_paragraph(paragraph)

path = Path(__file__).resolve().parent.parent / "project_objectives.docx"
doc.save(path)
print(path)
