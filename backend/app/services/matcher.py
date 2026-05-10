def calculate_match(user_skills, job_description):

    score = 0

    matched_skills = []

    for skill in user_skills:

        if skill.lower() in job_description.lower():
            score += 1
            matched_skills.append(skill)

    if len(user_skills) == 0:
        return 0, []

    final_score = (score / len(user_skills)) * 100

    return round(final_score, 2), matched_skills