import os
from pathlib import Path
import requests

def load_env_file():

    env_path = Path(__file__).resolve().parents[2] / ".env"

    if not env_path.exists():
        return

    for line in env_path.read_text().splitlines():
        if not line or line.strip().startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

load_env_file()

LAST_SEARCH_STATUS = {
    "source": "not_run",
    "message": "No job search has been run yet"
}

FALLBACK_JOBS = [
    {
        "title": "Python Backend Developer",
        "company": {"display_name": "Local Match"},
        "description": "Build APIs with Python, FastAPI, SQL, Docker, and Git."
    },
    {
        "title": "Full Stack Developer",
        "company": {"display_name": "Local Match"},
        "description": "Work across React, Next.js, TypeScript, JavaScript, HTML, CSS, FastAPI, and SQL."
    },
    {
        "title": "Machine Learning Engineer",
        "company": {"display_name": "Local Match"},
        "description": "Create AI and Machine Learning systems using Python, SQL, and production APIs."
    },
    {
        "title": "Frontend React Developer",
        "company": {"display_name": "Local Match"},
        "description": "Build user interfaces with React, Next.js, JavaScript, TypeScript, HTML, and CSS."
    },
    {
        "title": "Software Engineer",
        "company": {"display_name": "Local Match"},
        "description": "Develop applications with Java, C++, Python, SQL, Git, and Docker."
    }
]

def search_jobs(skill):

    config = get_adzuna_config()

    if not config["app_id"] or not config["app_key"]:
        return handle_search_error(
            "missing_credentials",
            "Set ADZUNA_APP_ID and ADZUNA_APP_KEY to fetch real Adzuna jobs",
            skill,
            config
        )

    url = f"https://api.adzuna.com/v1/api/jobs/{config['country']}/search/1"

    params = {
        "app_id": config["app_id"],
        "app_key": config["app_key"],
        "results_per_page": config["results_per_page"],
        "what": skill,
        "content-type": "application/json"
    }

    headers = {
        "Accept": "application/json"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.HTTPError as error:
        status_code = error.response.status_code if error.response else "unknown"
        response_text = error.response.text[:300] if error.response else ""
        return handle_search_error(
            "adzuna_http_error",
            f"Adzuna returned HTTP {status_code}. {response_text}",
            skill,
            config
        )
    except requests.RequestException as error:
        return handle_search_error("adzuna_network_error", str(error), skill, config)
    except ValueError:
        return handle_search_error("adzuna_bad_json", "Adzuna returned invalid JSON", skill, config)

    results = data.get("results", [])

    if not results:
        return handle_search_error(
            "adzuna_empty",
            f"Adzuna returned no jobs for '{skill}' in country '{config['country']}'",
            skill,
            config
        )

    LAST_SEARCH_STATUS.update({
        "source": "adzuna",
        "message": f"Fetched {len(results)} jobs from Adzuna",
        "country": config["country"],
        "query": skill,
        "credentials_loaded": True
    })

    return results

def get_adzuna_config():

    load_env_file()

    return {
        "app_id": os.getenv("ADZUNA_APP_ID"),
        "app_key": os.getenv("ADZUNA_APP_KEY"),
        "country": os.getenv("ADZUNA_COUNTRY", "in"),
        "use_fallback": os.getenv("ADZUNA_USE_FALLBACK", "true").lower() == "true",
        "results_per_page": int(os.getenv("ADZUNA_RESULTS_PER_PAGE", "10"))
    }

def handle_search_error(source, message, skill, config):

    LAST_SEARCH_STATUS.update({
        "source": source,
        "message": message,
        "country": config["country"],
        "query": skill,
        "credentials_loaded": bool(config["app_id"] and config["app_key"])
    })

    if config["use_fallback"]:
        return fallback_jobs(skill)

    return []

def fallback_jobs(skill):

    skill_lower = skill.lower()

    matched_jobs = [
        job for job in FALLBACK_JOBS
        if skill_lower in job["description"].lower()
    ]

    return matched_jobs or FALLBACK_JOBS[:3]
