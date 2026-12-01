# ai-job-recommendation-system
AI-powered job portal with resume analysis, job recommendations and interview question generation (Django)

# AI-Powered Job Recommendation System

An AI-powered job portal built with Django. It analyses a candidate's resume, recommends matching jobs, tracks applications, and generates AI-based interview questions. It also gives HR a dashboard to review applicants.

---

## Features

**For candidates**
- Register, log in and manage a profile
- Upload a resume and get an automatic resume analysis
- Get personalised job recommendations based on skills and experience
- Apply for jobs and track application status
- Practise with AI-generated interview questions for a chosen job

**For HR / recruiters**
- Post and manage job listings
- HR dashboard with all applicants in one place
- Review applications and update their status

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript (Django templates) |
| Database | SQLite (default) |
| AI / Recommendation | Resume analysis, skill matching, AI interview question generation |

---

## Project Structure

```
AI_JOB_RECOMMENDER/
├── jobportal/          # Project settings and main URLs
├── jobs/               # Job listings and applications
├── users/              # Authentication and profiles
├── recommendations/    # Job recommendation logic
├── templates/          # HTML templates
├── media/              # Uploaded resumes and files
├── daigrams/           # Architecture and workflow diagrams
├── manage.py
└── requirements.txt
```

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/umeshmali196/ai-job-recommendation-system.git
cd ai-job-recommendation-system
```

### 2. Create and activate a virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
Create a `.env` file in the project root (this file is not uploaded to GitHub):
```
SECRET_KEY=your-django-secret-key
AI_API_KEY=your-ai-api-key
```

### 5. Run migrations and start the server
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

---

## Screenshots

| Home | Login |
|---|---|
| ![Home](home_page_screenshot.png) | ![Login](login_page_screenshot.png) |

| HR Dashboard | HR Review |
|---|---|
| ![HR Dashboard](hr_dashboard_updated.png) | ![HR Review](hr_review_updated.png) |

| Interview Questions |
|---|
| ![Interview Questions](interview_questions_actual_screenshot.png) |

---

## Documentation

- `PROJECT_ANALYSIS_REPORT.md`: detailed project analysis
- `PROJECT_COMPLETE_WORKFLOW.html`: end-to-end workflow
- `CAMPUS_INTERVIEW_QA_GUIDE.html`: interview questions and answers about this project
- `daigrams/`: architecture and workflow diagrams

---

## How It Works

1. The candidate registers and uploads a resume.
2. The system extracts skills and experience from the resume.
3. Extracted skills are matched against job listings to produce ranked recommendations.
4. The candidate applies, and HR reviews the application from the dashboard.
5. The candidate can generate interview questions for the job to prepare.

---

## Future Improvements

- Email notifications for application status changes
- Better ranking with embeddings-based matching
- Deployment on a cloud platform

---

## Author

**Umesh Mahajan**
MCA | Data Science and AI/ML
GitHub: [umeshmali196](https://github.com/umeshmali196)
Email: umeshmahajan196@gmail.com
