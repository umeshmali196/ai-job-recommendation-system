# AI-Powered Job Recommendation System — Project Analysis Report

**Analysis date:** 2 August 2026  
**Scope:** Every readable first-party file under `C:\AI_JOB_RECOMMENDER`, recursively. Binary assets and uploaded documents were inventoried by path/type/size rather than interpreted. The embedded virtual environments (`.venv/` and `jobportal/venv/`) are generated third-party installations and are not first-party source; they were excluded from source-level review.

## Executive Summary

This is a **monolithic, server-rendered Django job portal**. It has three installed apps:

* `users`: standard Django `User` registration plus a one-to-one candidate profile and GitHub social-account synchronisation.
* `jobs`: the real application core: job listing/search, applications, saved jobs, dashboard, HR workflow, a deterministic resume matching heuristic, and deterministic interview scoring.
* `recommendations`: an incomplete placeholder that defines a model but has neither migrations nor an integrated route or service.

The application renders HTML through Django templates and has **no REST/JSON API, serializers, custom middleware, or production deployment configuration**. Its “AI” implementation is TF-IDF + cosine similarity plus hand-written scoring rules; installed transformer/face-recognition packages are not used by the first-party application runtime.

The foundation is credible for a learning project: models have relationships and constraints, CSRF/auth middleware is enabled, the core code passes `manage.py check` and the discovered test suite. However, the project is not production-ready due to committed personal resumes/media, a hard-coded development secret, `DEBUG=True`, oversized inline templates, weak upload validation, unguarded destructive GET endpoints, duplicated routes/assets, and an unmaintained/over-pinned requirements file.

## Repository Inventory

### Top-level content

| Location | Contents / purpose | Review result |
|---|---|---|
| `jobportal/` | Django project, apps, templates, static/media, requirements, local server logs, diagrams | Primary source tree |
| `logo/` | 11 company logo image assets | Presentation assets; not referenced by first-party Python |
| `daigrams/` | PNG/Word/PDF design artefacts (directory name is misspelled) | Documentation artefacts; contains prior diagrams |
| `*.png` at root | UI screenshots | Evidence/reference only |
| `hr_dashboard_updated.html`, `hr_review_updated.html`, `interview_questions_page.html` | Large standalone static design prototypes (2,174 / 1,444 / 1,346 lines) | Duplicate/non-routed UI source |
| `AI Powered Job Recommendation System.docx` | Project documentation | Binary document; inventoried only |
| `.venv/` | Workspace virtual environment | Generated dependency content; excluded |

### Django project tree

```text
jobportal/
├── manage.py                         Django command entry point
├── requirements.txt                  64 pinned packages
├── README.md                         Setup and feature claims
├── jobportal/                        Settings, root URLs, ASGI/WSGI, home view
├── users/                            Candidate profile, registration, GitHub sync
│   ├── migrations/                   6 schema migrations
│   └── templatetags/                 social provider availability tag
├── jobs/                             Domain and workflow implementation
│   ├── migrations/                   22 schema/data migrations
│   ├── utils.py                      Matching, parsing, scoring, offer helpers
│   └── face_detection.py             Unused local webcam demo
├── recommendations/                  Incomplete Recommendation model placeholder
├── templates/                        20 Django HTML templates
├── static/css/style.css              Two-line placeholder stylesheet
├── media/                            10 logo images, 2 profile photos, 37 resume copies
├── *diagram*.svg, sequence_diagram.puml, diagrams_export.html
├── server.out.log / server.err.log   Runtime artefacts (empty at review)
├── tmp_edge_profile/                 Browser runtime artefacts
└── venv/                             Committed virtual environment (generated; 14k+ files)
```

### Readable-source coverage and asset inventory

Reviewed source includes all Python modules, all migrations, 20 Django templates, the three root standalone HTML prototypes, CSS, README, requirements, PlantUML, SVG/HTML diagrams, and empty log files. Empty package markers (`__init__.py`) and empty tests were recorded as such.

* Source-heavy files: `jobs/views.py` (753 lines), `jobs/utils.py` (265), `jobs/models.py` (139), `jobportal/settings.py` (137), and inline-heavy `templates/base.html` (1,096).
* Template-specific CSS dominates templates; `static/css/style.css` explicitly says it is a placeholder.
* `media/` contains 5 PNG, 3 JFIF, 2 JPG/JPEG logo/profile photos and 37 uploaded resume documents (16 PDF and 21 DOCX). Most resumes are duplicated storage-name variants of the same documents, containing likely personal data.
* Root screenshots/diagrams/logos and `media/` assets are binary and therefore were catalogued, not semantically extracted.

## Architecture

### Architectural style

Classic Django MVT (Model–View–Template) monolith on SQLite:

```mermaid
flowchart LR
    Browser --> Middleware[Django security/session/CSRF/auth middleware]
    Middleware --> RootURLs[jobportal.urls]
    RootURLs --> Users[users app]
    RootURLs --> Jobs[jobs app]
    RootURLs --> Allauth[django-allauth]
    Jobs --> Models[(SQLite: auth + users + jobs + allauth tables)]
    Users --> Models
    Jobs --> Engine[TF-IDF / heuristic scoring in jobs.utils]
    Engine --> Models
    Jobs --> Templates[Django templates + Bootstrap/Chart.js CDNs]
    Users --> Templates
    Templates --> Browser
    Jobs --> Media[Local MEDIA_ROOT resumes/photos/logos]
    Allauth --> OAuth[Google/GitHub OAuth]
```

The project has a single process and database. Business logic is mostly placed in function-based views and `jobs.utils`; no service layer, repository abstraction, Celery worker, cache, background task, DRF API, or external model-serving layer exists.

### Configuration and entry points

* `manage.py`, `jobportal/asgi.py`, and `jobportal/wsgi.py` bootstrap `jobportal.settings` for commands, ASGI, and WSGI respectively.
* `jobportal/settings.py` configures Django 6.0.3, SQLite (`BASE_DIR/db.sqlite3`), templates, local static/media paths, console email, standard password validators, allauth, Google/GitHub providers, Jazzmin, and three local apps.
* `jobportal/urls.py` owns root paths, includes `users.urls`, `jobs.urls`, and allauth routes; it also duplicates several job routes directly at root.
* `jobportal/views.py` serves a no-content favicon and the home-page aggregate counts.

## App Descriptions

### `users`

Purpose: candidate account creation and profile lifecycle. It uses Django’s built-in `auth.User`, adds `Profile` through a one-to-one relation, creates/saves profiles on `post_save`, offers a registration form, edits profile data from the jobs dashboard, and copies GitHub social-account fields into `Profile`.

There is only one URL in `users/urls.py`: the empty path maps to `register`, included both at `/register/` and `/users/`. `/users/` therefore unexpectedly shows the registration page rather than a profile resource.

### `jobs`

Purpose: core job-market workflow. It defines jobs, candidate applications, saved jobs, and status history; lists/filter jobs; accepts applications and files; calculates recommendation/resume/interview/offer metrics; renders candidate and HR dashboards; schedules interviews; sends console-email notifications; and exposes administrative views.

### `recommendations`

Purpose as written: placeholder persistence for `Recommendation(user, job, match_score)`. It has a trivial `home` view, no URL configuration, no migration, no admin registration, no use in views/utilities/templates, and no tests. Actual recommendations are calculated on demand in `jobs.utils.recommend_jobs_for_profile` and are not stored.

## Django Components

### Models and database schema

| Model | Responsibility | Key fields / constraints |
|---|---|---|
| Built-in `auth.User` | Account, password, staff/superuser flags | Used for login and staff authorization |
| `users.Profile` | Candidate details and uploaded media | `OneToOne(User)`, contact/headline/location/skills/summary, GitHub fields, photo, resume, `updated_at` |
| `jobs.Job` | Recruiter-entered opening | title/company/location/category/type/salary/role metadata/skills/description/company media and click counters |
| `jobs.Application` | One candidate application to one job | FKs to User and Job, resume/contact, status, interview data, JSON questions/answers, scores, offer data; unique `(user, job)` |
| `jobs.ApplicationTimeline` | Auditable status/activity record | FK to Application, nullable actor FK User, status/note/time |
| `jobs.SavedJob` | Candidate bookmark | User–Job join table; unique `(user, job)` |
| `recommendations.Recommendation` | Intended saved recommendation | User–Job join + float score; **no migration/table is created by current migrations** |

### ER overview

```mermaid
erDiagram
    AUTH_USER ||--|| PROFILE : "has"
    AUTH_USER ||--o{ APPLICATION : "submits"
    JOB ||--o{ APPLICATION : "receives"
    APPLICATION ||--o{ APPLICATION_TIMELINE : "records"
    AUTH_USER o|--o{ APPLICATION_TIMELINE : "acts on"
    AUTH_USER ||--o{ SAVED_JOB : "saves"
    JOB ||--o{ SAVED_JOB : "is saved"
    AUTH_USER ||--o{ RECOMMENDATION : "would receive"
    JOB ||--o{ RECOMMENDATION : "would be recommended"

    AUTH_USER { bigint id PK }
    PROFILE { bigint id PK bigint user_id FK file resume image profile_photo }
    JOB { bigint id PK string title string company string category text skills_required }
    APPLICATION { bigint id PK bigint user_id FK bigint job_id FK string status json generated_questions json submitted_answers }
    APPLICATION_TIMELINE { bigint id PK bigint application_id FK bigint actor_id FK string status }
    SAVED_JOB { bigint id PK bigint user_id FK bigint job_id FK }
    RECOMMENDATION { bigint id PK bigint user_id FK bigint job_id FK float match_score }
```

`Application` stores denormalized candidate name/email/phone/skills and computed scores to preserve an application snapshot. Job skills and profile skills are comma-delimited `TextField`s rather than normalized skill entities; that is simple but limits validation, indexing, synonym handling, and query accuracy. `Job.salary` is text, which forces fragile number extraction for salary suggestions.

### Migrations

* `users` migrations `0001`–`0006`: create `Profile`, make skills optional, add resume, GitHub fields, contact/headline/location/summary, and photo.
* `jobs` migrations `0001`–`0022`: start with `Job`, add company/details, add `Application`, evolve status/score/interview fields, add category/location/role fields, seed/category-backfill jobs, add `SavedJob`, and finally add `ApplicationTimeline`, workflow fields, backfill data, and unique application constraint.
* Data migrations: `0017` categorizes existing jobs by keyword; `0018` converts offline interviews to online; `0019` seeds eight sample category jobs; `0022` silently deletes duplicate application pairs before imposing the unique constraint and creates one timeline event per legacy application.

### Views, URLs, templates, and request flow

There are no class-based application views aside from Django’s built-in `LoginView` and `LogoutView`.

| Route group | View(s) | Template / response | Access |
|---|---|---|---|
| `/` and `/favicon.ico` | `home`, `favicon` | `home.html`; 204 | Public |
| `/register/`, `/users/` | `users.register` | `users/register.html` | Public |
| `/login/`, `/logout/` | allauth-compatible Django auth views | `users/login.html`; redirect home | Public / session user |
| `/accounts/…` | django-allauth | Provider/account views | Provider-dependent |
| `/jobs/` | `job_list` | `jobs/job_list.html` | Public |
| `/jobs/category/<slug>/` | `category_jobs` | `jobs/category_jobs.html` | Public |
| `/job/<id>/` or `/jobs/<id>/` | `job_detail` | `jobs/job_detail.html` | Public |
| `/apply/<id>/` or `/jobs/apply/<id>/` | `apply_job` | `jobs/apply.html` | Login required |
| `/save/<id>/`, `/jobs/save/<id>/` | `toggle_save_job` | redirect | Login + POST required |
| `/dashboard/` / legacy `/jobs/dashboard/` | `dashboard` | `users/dashboard.html` | Login required |
| saved/success/delete routes | `saved_jobs`, `application_success`, `delete_application` | templates/redirect | Login required |
| company visit | `visit_company` | External redirect | Public |
| HR routes | `hr_dashboard`, `hr_application_review`, `update_status`, `admin_dashboard` | HR templates/redirect | Staff required |
| interview routes | `interview`, report/download/start/finish | template/plain-text download | Login; object ownership except staff |

**Complete application flow:** URL resolver selects a function-based view → decorators/middleware establish session user and enforce login/staff requirements → view queries Django ORM → for candidate flows it parses resume/local profile and invokes `jobs.utils` → view mutates models/timeline/email where needed → `render()` sends a Django template, or redirects/downloads a plain-text interview report. No serializer, JSON response, fetch/XHR, or REST endpoint is present.

**Example: apply:** `/apply/<job_id>/` → `apply_job` requires login → rejects an existing `(user, job)` application → validates `JobApplicationForm` → saves provided resume into `Profile` → extracts resume text → calculates insights → creates `Application` and timeline → console-email confirmation → stores an application id in the session → redirect to `application_success` → rendered success page.

**Example: HR interview:** HR GETs review → app questions are generated once/persisted → HR schedules through `HRApplicationUpdateForm` → timeline + console email → candidate POSTs interview answers → deterministic evaluator writes component/final scores and status → `interview_report` or text download.

### Forms

* `UserRegisterForm`: Django `UserCreationForm` augmented with email, optional names.
* `CandidateProfileForm`: edits profile plus proxy fields on `User`; accepts PDF/DOC/DOCX resume and common image suffixes.
* `ProfilePhotoForm`: profile image-only form with suffix validation.
* `JobApplicationForm`: candidate application; prepopulates user/profile, requires a current or uploaded PDF resume.
* `HRApplicationUpdateForm`: edits status/notes/schedule/link; requires schedule fields when status becomes `Interview Scheduled`.

### Admin

`users.admin` registers `Profile` with defaults. `jobs.admin` registers Job/Application/ApplicationTimeline/SavedJob with useful display columns, filters, search, ordering, readonly counters, and application FK autocomplete. Jazzmin restyles Django admin. `Recommendation` is not registered.

### Templates, static, and media

All templates inherit `base.html` except the unused external prototypes. `base.html` supplies navigation, alerts, a responsive drawer, Bootstrap 5.3.2 and Font Awesome CDNs, plus large inline CSS/JavaScript. `users/dashboard.html` includes Chart.js via CDN. `templates/jobs/_job_cards.html` is a reusable partial. The output set includes home, auth/register/logout, candidate dashboard, list/category/detail/apply/saved/success, HR dashboard/review, interview/report, and two unused pages (`admin_dashboard.html`, `interview_result.html`).

`STATICFILES_DIRS` points to `jobportal/static`; its only CSS file is intentionally a placeholder. `MEDIA_ROOT` is `jobportal/media`, exposed by `static()` only when DEBUG is true. Company logos, profile photos, and private resumes are served from it in development.

### Middleware, signals, serializers, APIs

* **Middleware:** only Django default security/session/common/CSRF/auth/messages/clickjacking middleware plus `allauth.account.middleware.AccountMiddleware`; no custom middleware.
* **Signals:** `Profile` creation/save on `User.post_save`; allauth social-account add/update signals copy GitHub fields to the profile. `UsersConfig.ready()` imports `users.signals` to register them.
* **Serializers / REST API:** none. Django REST Framework is not a dependency.
* **External API use:** no application HTTP client calls. Google/GitHub OAuth uses django-allauth; email uses Django’s console backend. No genuine AI inference, map, or job-board API is called.

## Authentication and Authorization

Authentication is session-based with Django `ModelBackend` and allauth’s backend. Local users register through `UserRegisterForm`, then use Django `LoginView`; logout uses `LogoutView` and a POST form in the base template. Password validators are enabled. allauth mounts `/accounts/` and supports Google/GitHub login when provider app credentials/configuration exist. GitHub environment variables are read, while Google requires an admin-configured SocialApp.

Authorization is role-by-flag:

* `@login_required` protects candidate mutation/dashboard/interview functions.
* `@staff_member_required` protects HR dashboard/review/status routes; `is_staff` users can access any application interview/report.
* Object-level ownership is explicitly filtered for candidate applications; staff bypass that in `get_application_for_interview`.
* There are no groups, permissions, recruiter/company tenant model, custom user model, rate limits, or policy layer.

## AI/ML, NLP, Resume Parsing, and Recommendation Workflow

### What is implemented

1. `extract_text_from_resume` selects PDF or DOCX parser by extension.
2. PDF uses `PyPDF2.PdfReader`; DOCX opens `word/document.xml` and strips XML tags with regex.
3. Skills are split from comma/slash/newline text and compared by case-insensitive substring.
4. `TfidfVectorizer(stop_words="english")` fits exactly two documents (resume and job assembled text); cosine similarity becomes semantic score (0–100).
5. Match percentage is `50% skill overlap + 35% TF-IDF similarity + 15% profile completion`.
6. Resume score is a fixed formula based on word count, profile summary, GitHub, and skill count.
7. Jobs are rescored in Python on each relevant page and sorted by match percentage; scores are not persisted to `Recommendation`.
8. Interview questions are deterministic pseudo-random templates seeded from application/user/job IDs. Answers receive keyword/length/assertive-word/sentence-count scores; no audio/video/LLM/NLP model is used.
9. Final score is `30% resume + 25% match + 45% interview`; salary suggestion parses numeric substrings from a free-text salary field.

### Packages present but not used in first-party code

`sentence-transformers`, `transformers`, `torch`, `huggingface_hub`, `tokenizers`, `safetensors`, `face-recognition`, `dlib`, `numpy`, `scipy`, and `face_recognition_models` are installed but not imported by application source. `opencv-python` is imported only by an unused local desktop webcam loop. Therefore, README wording such as semantic AI/face visibility should be presented as a future/experimental direction, not an active server capability.

## Function and Class Catalogue

### Models, forms, admin, and configuration classes

| Symbol | Purpose |
|---|---|
| `Profile.__str__` | Shows username in admin/logging. |
| `Job.__str__` / `get_skills_list` | Human label; comma-split required skills. |
| `Application.Status` / `Application.__str__` | Workflow choices; human application label. |
| `ApplicationTimeline.__str__`, `SavedJob.__str__`, `Recommendation.__str__` | Human labels. |
| `UserRegisterForm` | Local account registration form. |
| `CandidateProfileForm.__init__/clean_resume/clean_profile_photo/save` | Prefills user data, checks suffixes, and updates User + Profile. |
| `ProfilePhotoForm.__init__/clean_profile_photo` | CSS setup and required image suffix check. |
| `JobApplicationForm.__init__/clean_resume/clean` | Prefills candidate values and ensures a PDF/current resume. |
| `HRApplicationUpdateForm.__init__/clean` | Styles fields and validates scheduled interview data. |
| `JobAdmin`, `ApplicationAdmin`, `ApplicationTimelineAdmin`, `SavedJobAdmin` | Django admin customization. |
| `UsersConfig.ready` | Imports signal handlers. `JobsConfig` / `RecommendationsConfig` name apps. |
| `provider_enabled` template tag | Reports whether allauth has a configured provider app. |

### User/profile functions

| Function | Purpose |
|---|---|
| `register` | GET shows registration form; POST creates user then redirects login. |
| `create_user_profile` / `save_user_profile` | Post-save profile lifecycle. |
| `get_github_account` | Finds first GitHub SocialAccount. |
| `sync_github_profile` | Copies GitHub OAuth extra_data fields into Profile. |
| `sync_added_social_account` / `sync_updated_social_account` | Trigger GitHub profile sync for relevant allauth signals. |

### Job view helpers and endpoints

| Function | Purpose |
|---|---|
| `build_role_details` | Combines job-specific and category default role metadata for display. |
| `get_saved_job_ids`, `mark_saved_jobs` | Fetch and annotate current user’s saved jobs. |
| `attach_match_percentages` | Scores a job iterable for logged-in user or writes zero for anonymous. |
| `record_timeline` | Writes a workflow event. |
| `build_profile_actions`, `parse_profile_skills` | Dashboard onboarding/action data. |
| `build_interview_link` | Converts local interview route into absolute URL; retains external link. |
| `send_application_confirmation`, `send_interview_invitation`, `send_final_decision_email` | Console email notifications (fail silently). |
| `enrich_jobs_with_application_status` | Adds in-memory status annotation by job id. |
| `job_list`, `category_jobs`, `job_detail`, `visit_company` | Public browsing/search/detail/company counter redirect. |
| `apply_job`, `application_success`, `toggle_save_job`, `saved_jobs`, `dashboard`, `delete_application` | Candidate workflow. |
| `hr_dashboard`, `hr_application_review`, `update_status`, `admin_dashboard` | Staff workflow; admin dashboard only redirects to HR dashboard. |
| `get_application_for_interview`, `interview`, `interview_report`, `download_interview_report`, `finish_interview`, `start_interview` | Interview access, processing, output, and legacy redirects. |
| `login_view` | Unrouted duplicate manual login implementation. |

### AI/recommendation utility functions

| Function | Purpose |
|---|---|
| `split_skills`, `normalize_words` | Tokenization helpers. |
| `extract_text_from_pdf`, `extract_text_from_docx`, `extract_text_from_resume` | Local resume text extraction. |
| `calculate_semantic_match` | Two-document TF-IDF/cosine score. |
| `calculate_profile_completion`, `get_profile_completion_checks` | Weighted completion score/data. |
| `calculate_resume_insights` | Match/resume/missing-skill summary formula. |
| `recommend_jobs_for_profile` | Scores, annotates, sorts, limits job instances. |
| `generate_interview_questions` | Seeded template questions and keyword lists. |
| `evaluate_interview` | Heuristic per-answer and aggregate interview scoring. |
| `calculate_final_score`, `suggest_salary`, `build_offer_letter` | Outcome scoring and text generation. |
| `start_face_detection` | OpenCV local webcam loop; unused, blocking, and unsuitable for web requests. |

### Test and migration functions

`GitHubProfileSyncTests` has two GitHub-sync test methods. `JobCategoryTests` contains four category/detail tests, but `manage.py test` discovered only the two users tests in this environment; this needs investigation. Data migrations define `populate_job_categories`, `convert_offline_interviews_to_online`, `seed_remaining_category_jobs`, and `backfill_application_data`, as described in the migrations section.

## Dependencies

`requirements.txt` contains 64 exact pins. They can be grouped as follows.

| Group | Dependencies | Why present / observed use |
|---|---|---|
| Web framework | `Django==6.0.3`, `asgiref`, `sqlparse`, `tzdata`, `pytz` | Django runtime; only Django/ASGI/sqlparse are direct framework needs. |
| Auth/admin | `django-allauth==65.15.0`, `django-jazzmin==3.0.3`, `oauthlib`, `requests-oauthlib`, `PyJWT`, `cryptography`, `requests`, `urllib3`, `certifi`, `charset-normalizer`, `idna` | OAuth/allauth and themed admin; HTTP/auth transitive dependencies. |
| ML used | `scikit-learn==1.8.0`, `scipy`, `joblib`, `threadpoolctl`, `numpy` | TF-IDF and cosine similarity; numpy/scipy transitive. |
| Resume/image | `PyPDF2==3.0.1`, `pillow==12.1.1` | PDF extraction and Django ImageField; DOCX is parsed with stdlib zipfile. |
| Unused ML/LLM | `sentence-transformers`, `transformers`, `torch`, `huggingface_hub`, `hf-xet`, `tokenizers`, `safetensors`, `filelock`, `fsspec`, `networkx`, `sympy`, `regex`, `PyYAML`, `packaging`, `tqdm`, `typing_extensions` | Installed but not imported by first-party runtime. |
| Unused CV | `opencv-python`, `face-recognition`, `face_recognition_models`, `dlib` | OpenCV is only in unused webcam code; other packages unreferenced. |
| CLI/transitive | `annotated-doc`, `anyio`, `click`, `colorama`, `h11`, `httpcore`, `httpx`, `Jinja2`, `markdown-it-py`, `MarkupSafe`, `mdurl`, `mpmath`, `Pygments`, `rich`, `shellingham`, `typer`, `setuptools`, `cffi`, `pycparser` | Environment freeze/transitive packages, not direct application imports. |
| Database mismatch | `djongo==1.3.7`, `pymongo==3.11.4` | Not configured or imported; application uses SQLite, so remove unless Mongo is intentionally planned. |

## Duplicate, Unused, and Misleading Content

1. `recommendations.Recommendation` is unused and has no migration/admin/URL; recommendation logic lives in `jobs.utils`.
2. `jobs.face_detection.start_face_detection` is unused and only works as a local interactive OpenCV window.
3. `jobs.views.login_view` is unused; root URL uses Django `LoginView`.
4. `templates/admin_dashboard.html` and `templates/interview_result.html` are unused. `admin_dashboard` redirects rather than rendering the former.
5. `/job/...`, `/apply/...`, etc. are duplicated with `/jobs/...` legacy paths, creating ambiguous canonical URLs and extra maintenance.
6. Root standalone HR/interview HTML prototypes duplicate rendered template styling but are not Django templates/routes.
7. `static/css/style.css` is unused in practice because styling is inline in templates.
8. `face-recognition`, transformer stack, Djongo/Mongo, and many freeze dependencies are unused.
9. Logo directories and company-logo media duplicate image assets; uploaded resume/media contains many duplicate copies.
10. `JOB_CATEGORY_RULES` repeats `Job.CATEGORY_CHOICES` and category concepts also exist in migration keywords.

## Findings: Bugs, Security, Performance, and Code Smells

### High priority

1. **Secrets and debug configuration committed.** `SECRET_KEY` is hard-coded and `DEBUG=True`; media is publicly served in debug. Move secrets/config to environment variables, rotate the exposed key, set production hosts/security settings, and never deploy DEBUG.
2. **Sensitive files committed.** `media/resumes/` contains real resume copies and profile images; `venv/`, `tmp_edge_profile/`, logs, screenshots, and generated assets are repository clutter. Remove tracked PII/generated files using an approved history-remediation process, add `.gitignore`, and use protected object storage.
3. **Destructive GET endpoint.** `delete_application` accepts GET and deletes an application. Require POST, CSRF protection, confirmation, and preferably soft withdrawal.
4. **Open redirect risk.** `toggle_save_job` and `update_status` redirect arbitrary `next`/`Referer` values without host validation. Use `url_has_allowed_host_and_scheme` or only named internal routes.
5. **Upload validation trusts extensions only.** Forms do not validate content type, size, corrupt files, image dimensions, or malware. A PDF may be a renamed arbitrary payload; profile resumes allow `.doc` but extractor cannot process `.doc`. Add size/type inspection, storage scanning, and explicit support policy.

### Correctness and maintainability

1. `visit_company` can redirect `None`/blank when a job lacks a website, likely causing an error; validate presence/allowed scheme and return a safe message.
2. `send_mail(..., fail_silently=True)` hides notification failures; console backend means no real email is sent. Log failures and use configured transactional email in production.
3. `Application.resume` is required but `JobApplicationForm` makes it optional and copies profile resume later. It works only through manual assignment; model/form semantics are confusing and error-prone.
4. Selecting/rejecting an application is possible before an interview, and `update_status` bypasses HR form schedule rules; use an explicit transition policy/state machine.
5. `ApplicationTimeline` records one event per explicit update but direct Django-admin changes do not automatically generate audit events.
6. `Recommendation` cannot be migrated safely as written in this project history and will cause model/migration drift (`makemigrations --check` should be enforced).
7. Test discovery finds 2 users tests despite four `jobs` test methods being present. Confirm test labels/discovery configuration and make CI run all apps.
8. README says DOCX parsing and all listed features, but application form only permits PDF on apply and there is no actual face detection/advanced NLP/REST API. Align documentation with runtime.

### Performance and quality

1. Every job-list/detail/dashboard request can read and parse a resume and fit TF-IDF repeatedly for every candidate/job pair. A dashboard scores `Job.objects.all()` synchronously. Cache extracted text/features; precompute asynchronously or paginate/filter before scoring.
2. Individual counters use read-modify-write (`job.views_count += 1`); concurrent requests can lose updates. Use `F('views_count') + 1`.
3. HR dashboard makes many separate status `COUNT` queries; conditional aggregation can reduce it to one query.
4. Resume extraction catches every exception and returns empty text with no logging, making corrupted-file diagnosis impossible.
5. TF-IDF is trained on a two-document corpus each call; it is lexical, not semantic, and ranking quality will be weak for synonyms, spelling variants, multi-word skills, and short documents.
6. Templates are excessively large and contain repeated inline CSS/JS, hindering cacheability, maintainability, CSP, and accessibility review. Move into static bundles/templates/components.
7. `Job.salary` / skills as text, and JSON-heavy `Application`, make reporting/querying harder; normalise where product requirements warrant it.

## Django Best-Practice Improvements and Refactoring Plan

1. **Secure configuration:** introduce `.env.example`, `django-environ` or equivalent, split development/production settings, configure secure cookies/HTTPS/HSTS/CSRF trusted origins, and rotate secret keys.
2. **Repository hygiene:** add `.gitignore` for environments, DB, media, logs, caches, browsers and generated reports; remove PII and duplicate artefacts from source control.
3. **Model/service boundaries:** place matching/interview/notification logic in services such as `jobs/services/matching.py`, `interviews.py`, and `notifications.py`; retain views as orchestration only.
4. **Canonical routing:** choose `/jobs/...` as canonical, redirect legacy paths or remove them, namespace app URLs, and replace hard-coded `/` links with `reverse`/template URLs.
5. **Workflow integrity:** use POST-only mutations (`require_POST`), object permissions, named status transition rules, transactions around application/timeline writes, and audit creation regardless of UI/admin path.
6. **File safety:** use Django validation plus MIME/magic inspection, file size limits, image verification, virus scanning/object storage, private download authorization, and periodic cleanup of stale uploads.
7. **Recommendations:** normalise skills (or use PostgreSQL arrays/search), persist extracted resume text/features safely, queue recomputation with Celery/RQ, cache results, define evaluation data/metrics, and label the current system as heuristic until a model is proven.
8. **Frontend:** extract shared styles/scripts to static assets, reduce template duplication, add accessible form errors/labels and CSP/SRI strategy, and remove prototypes or turn them into actual templates.
9. **Testing/quality:** add tests for permissions, POST-only actions, upload validation, state transitions, recommendation formulas, all routes, migrations, and email behaviour; configure coverage/lint/format/type checks and CI.
10. **Data/deployment:** switch to PostgreSQL for production, use a custom user model early if future roles require it, add pagination/indexes, configure production static/media storage, logging, health checks, and ASGI/WSGI server deployment.

## Documentation Gaps

The README is the only substantive developer document and it is helpful but incomplete/inconsistent. Missing or weak items: architecture decision record; data/PII retention policy; environment-variable reference for allauth; seed/admin credentials policy; actual test commands and expected discovery; production deployment; API statement (there is none); route canonicalisation; recommendation limitations and fairness/evaluation; resume upload limits; roles/permissions matrix; migration/data-seeding implications; dependency rationale/lock strategy; screenshots/diagrams index; and a license selection. Its repository tree and “future enhancements” should be reconciled with the actual current code.

## How to Run Locally

From `C:\AI_JOB_RECOMMENDER\jobportal` on Windows:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`; Django admin is at `/admin/`. For GitHub OAuth set `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET`; configure a Google SocialApp through admin. The existing `jobportal/venv` can run the project, but it should not be relied on or committed. Use `python manage.py test` and `python manage.py check` after setup.

## Complexity and Quality Assessment

**Complexity:** medium (approximately 6–8/10). The domain flow is multi-stage—profile, search, matching, application, timeline, HR review, interview, offer—and has six persistent first-party model concepts plus allauth models. The implementation remains structurally simple: function-based views, SQLite, and no distributed components.

**Code quality:** moderate for an academic/portfolio project (about 5/10). Positives include readable names, useful model constraints, basic decorators, migration history, dedicated matching utilities, and some tests. Constraints are large God-like views/templates, dead code/dependencies, limited error handling/security hardening, no formal API/service layering, weak test coverage, and important production security/data-hygiene gaps.

## Interview Preparation Summary

### One-minute explanation

“This is a Django MVT job portal. Django’s built-in User plus a Profile holds candidate information. Jobs, Applications, SavedJobs, and ApplicationTimeline model the hiring workflow in SQLite. Candidates browse/filter roles, upload a resume, get an on-demand TF-IDF/cosine-similarity match score, apply, and complete a template-based scored interview. Staff users review applications, schedule interviews, update status, and generate an offer text. Authentication uses Django sessions plus django-allauth for Google/GitHub. It is a server-rendered application, not a REST architecture; its current AI is a transparent heuristic rather than a trained model.”

### Likely technical questions and concise answers

| Question | Strong answer based on this codebase |
|---|---|
| Why does `Profile` use one-to-one with `User`? | Authentication remains Django’s proven built-in model while optional candidate/business fields are separated; post-save signals create the profile. |
| How do you prevent duplicate applications? | `Application` has a database unique constraint on `(user, job)` and the view prechecks it. The constraint is the authoritative concurrent-safety layer; catch `IntegrityError` too. |
| How does recommendation work? | Resume PDF/DOCX text plus job text are compared with two-document TF-IDF cosine similarity; skill overlap and profile completion are weighted into a 0–100 match. It is heuristic lexical matching, not a trained embedding model. |
| What are limitations of the algorithm? | It recomputes per request, treats substring skill matches as exact enough, lacks synonym/entity extraction/evaluation/fairness controls, and its two-document TF-IDF corpus is weak. Precompute and validate with relevance metrics. |
| How is authorization enforced? | `login_required` protects candidate functions, `staff_member_required` protects HR functions, and interview fetches filter by owning user unless staff. There are no group/object permission classes. |
| What happens when a candidate applies? | The form validates a resume, profile resume is saved, insights are computed, the Application/timeline are saved, console email is sent, then the user is redirected to success/dashboard. |
| Why use `select_related` / `prefetch_related`? | Views use them for job/user/timeline relations to avoid common N+1 queries; the recommendation path still needs optimisation. |
| What would you change for production? | Remove PII/venv from Git, environment-based settings and secure storage, POST-only mutations, hardened uploads/private media, PostgreSQL, async/cached recommendation work, canonical routes, structured services, tests/CI/logging. |
| Does the project expose an API? | No. It renders Django templates and returns redirects/plain text only. Adding DRF would require serializers, viewsets/permissions, versioning, pagination, and API tests. |
| How does social login work? | django-allauth manages provider auth; GitHub allauth signals copy `SocialAccount.extra_data` into Profile. Google scope is configured but a SocialApp must be configured separately. |

## Verification Performed

Executed from `jobportal/` using the repository’s bundled Python environment:

```text
python manage.py check  -> System check identified no issues (0 silenced).
python manage.py test   -> Found 2 test(s); 2 passed.
```

The passing suite is not evidence of full coverage; the `jobs/tests.py` methods noted above were not discovered by the executed command and should be investigated before relying on it in CI.
