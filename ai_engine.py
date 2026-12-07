import os


def _fallback_answer(question):
    return (
        "I can help with classroom tasks, but no external AI service is configured. "
        f"You asked: {question}"
    )


def generate_quiz(topic, difficulty, num_questions):
    questions = []
    for index in range(max(1, min(int(num_questions), 20))):
        questions.append({
            "question": f"Which statement best describes {topic}?",
            "options": {
                "A": f"An important concept in {topic}",
                "B": "An unrelated topic",
                "C": "A random data format",
                "D": "None of the above",
            },
            "correct_option": "A",
            "explanation": f"This placeholder question covers {topic}.",
        })
    return questions


def summarize_notes(text):
    clean = " ".join(text.split())
    excerpt = clean[:500]
    sentences = [part.strip() for part in excerpt.replace("!", ".").replace("?", ".").split(".") if part.strip()]
    return {"summary": excerpt or "No text was extracted.", "key_points": sentences[:5]}


def recommend_focus_areas(top_weak, avg_score):
    if top_weak:
        return "Review " + ", ".join(top_weak) + " and revisit the related notes."
    if avg_score:
        return "Continue practicing quizzes and review questions you answered incorrectly."
    return "Take a quiz to receive personalized recommendations."


def ask_chatbot_stream(question, history=None, note_context=None):
    if note_context:
        yield "Based on your course notes: " + note_context[:600]
    else:
        yield _fallback_answer(question)
