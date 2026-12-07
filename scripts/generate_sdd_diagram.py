from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
image_path = root / "use_case_diagram.png"

width, height = 1200, 900
background = (255, 255, 255)
line_color = (0, 0, 0)
actor_color = (50, 50, 120)
use_case_color = (230, 230, 255)
text_color = (0, 0, 0)

image = Image.new("RGB", (width, height), background)
draw = ImageDraw.Draw(image)
font = ImageFont.load_default()

# Actors
actors = [
    (100, 120, "Admin"),
    (100, 300, "Faculty"),
    (100, 520, "Student"),
]
for x, y, label in actors:
    draw.ellipse((x - 40, y - 40, x + 40, y + 40), outline=actor_color, width=3)
    try:
        bbox = draw.textbbox((0, 0), label, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    except AttributeError:
        w, h = font.getsize(label)
    draw.text((x - w / 2, y - h / 2), label, fill=text_color, font=font)

# Use case bubbles
bubbles = [
    (520, 120, "Manage Users\n(Admin)"),
    (520, 260, "Create/Join Class\n(Classroom Management)"),
    (520, 380, "Upload/Review Notes\n(Note Summarization)"),
    (520, 520, "Create/Take Quizzes\n(Assessment)"),
    (520, 660, "AI Chat Tutor\n(Chatbot)"),
    (920, 420, "Attendance & Reports\n(Attendance)"),
    (920, 580, "Timetable / Circulars\n(Schedule & Notices)"),
]
for x, y, label in bubbles:
    box = (x - 220, y - 60, x + 220, y + 60)
    draw.rounded_rectangle(box, radius=24, fill=use_case_color, outline=line_color, width=2)
    lines = label.split("\n")
    line_height = 0
    text_y = y - 20
    for line in lines:
        try:
            bbox = draw.textbbox((0, 0), line, font=font)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        except AttributeError:
            w, h = font.getsize(line)
        draw.text((x - w / 2, text_y), line, fill=text_color, font=font)
        text_y += h + 4

# Connect actors to use cases
connections = [
    ((140, 120), (300, 120)),
    ((140, 300), (300, 260)),
    ((140, 300), (300, 380)),
    ((140, 520), (300, 520)),
    ((140, 520), (300, 660)),
    ((180, 120), (740, 420)),
    ((180, 300), (740, 420)),
    ((180, 520), (740, 420)),
    ((180, 520), (740, 580)),
]
for start, end in connections:
    draw.line((*start, *end), fill=line_color, width=2)

# Title
title = "Figure 1: Smart Classroom Use Case Diagram"
try:
    bbox = draw.textbbox((0, 0), title, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
except AttributeError:
    w, h = font.getsize(title)
draw.text(((width - w) / 2, 820), title, fill=text_color, font=font)

image.save(image_path)
print(f"Created use case diagram at {image_path}")
