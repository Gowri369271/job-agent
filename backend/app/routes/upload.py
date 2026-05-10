from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
from tempfile import NamedTemporaryFile
import fitz

from app.services.parser import extract_skills
from app.database.session import get_db
from app.models.user import User
from app.services.job_search import LAST_SEARCH_STATUS, search_jobs
from app.services.matcher import calculate_match

router = APIRouter()

@router.get("/jobs/test")
def test_job_search(skill: str = "Python"):

    jobs = search_jobs(skill)

    return {
        "query": skill,
        "status": LAST_SEARCH_STATUS,
        "count": len(jobs),
        "jobs": [
            {
                "title": job.get("title"),
                "company": job.get("company", {}).get("display_name"),
                "source": LAST_SEARCH_STATUS.get("source"),
                "redirect_url": job.get("redirect_url")
            }
            for job in jobs[:5]
        ]
    }

@router.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF resumes are supported")

    contents = await file.read()

    suffix = Path(file.filename or "resume.pdf").suffix or ".pdf"

    with NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(contents)
        temp_path = temp_file.name

    try:
        with fitz.open(temp_path) as doc:
            text = ""

            for page in doc:
                text += page.get_text()
    finally:
        Path(temp_path).unlink(missing_ok=True)

    skills = extract_skills(text)

    jobs = []

    seen_jobs = set()

    for skill in skills[:5]:

        fetched_jobs = search_jobs(skill)

        for job in fetched_jobs:
            title = job.get("title")
            company = job.get("company", {}).get("display_name")
            job_key = (title, company)

            if job_key in seen_jobs:
                continue

            seen_jobs.add(job_key)

            description = job.get("description", "")

            score, matched = calculate_match(
                skills,
                description
            )

            jobs.append({
                "title": title,
                "company": company,
                "match_score": score,
                "matched_skills": matched,
                "source": LAST_SEARCH_STATUS.get("source")
            })

    new_user = db.query(User).filter(User.email == "test@example.com").first()

    if new_user:
        new_user.resume_text = text
        new_user.skills = ", ".join(skills)
    else:
        new_user = User(
            name="Test User",
            email="test@example.com",
            resume_text=text,
            skills=", ".join(skills)
        )

        db.add(new_user)


    db.commit()

    return {
        "filename": file.filename,
        "extracted_text": text[:2000],
        "skills": skills,
        "message": "Saved to database",
        "job_search_status": LAST_SEARCH_STATUS,
        "jobs": jobs
    }
