import re

SKILLS = [
    "Python",
    "Java",
    "C++",
    "SQL",
    "FastAPI",
    "React",
    "Next.js",
    "Node.js",
    "Machine Learning",
    "AI",
    "JavaScript",
    "TypeScript",
    "HTML",
    "CSS",
    "Git",
    "Docker"
]

def extract_skills(text):

    text_lower = text.lower()

    found_skills = []

    for skill in SKILLS:
        pattern = r"(?<![\w+.#])" + re.escape(skill.lower()) + r"(?![\w+.#])"

        if re.search(pattern, text_lower):
            found_skills.append(skill)

    return found_skills
