# Smart Quote Request Assistant

**DEV1004 – DevOps | Assessment 3: Continuous Integration / Continuous Deployment Pipeline**  
**Author:** Simona Chiapperino | **Version:** 2.0.0

[![Continuous Integration](https://github.com/ChiSimo/DEV1004-A3-Smart-Quote-Assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/ChiSimo/DEV1004-A3-Smart-Quote-Assistant/actions/workflows/ci.yml)

- [Live application](https://dev1004-a3-smart-quote-assistant-latest.onrender.com)
- [Source repository](https://github.com/ChiSimo/DEV1004-A3-Smart-Quote-Assistant)
- [Workflow runs and downloadable artifacts](https://github.com/ChiSimo/DEV1004-A3-Smart-Quote-Assistant/actions)
- [Original Assessment 1 repository](https://github.com/ChiSimo/DEV1004-smart-quote-assistant)

> Educational prototype. Use fictional customer information only. Estimates are not formal quotations. The free PostgreSQL instance is scheduled to expire on 5 January 2027; the free web service may take 50 seconds or longer to wake up.

## 1. Project overview

The Smart Quote Request Assistant collects information about stone restoration jobs and produces an approximate price range, a complexity classification and a site inspection recommendation. The original Assessment 1 application was a Python command-line program that saved requests to a local text file. For Assessment 3, I kept the original pricing and classification rules and added a web interface, automated tests, Docker, cloud hosting and database storage.

My goal was to reduce the amount of manual work needed to test and deploy the application. When I push a change to GitHub, the pipeline checks the code and, if the required tests pass, builds and deploys the Docker image automatically.

| Capability | Assessment 1 | Assessment 3 |
|---|---|---|
| Interface | Terminal | Responsive web form |
| Business logic | CLI program | Reusable functions in `quote_service.py` |
| Testing | Manual scenarios | 31 automated tests and custom logs |
| Storage | Local text file | SQLite locally; PostgreSQL in production |
| Delivery | Container build and publication | Publish the image after tests pass and deploy automatically |
| Hosting | Local execution | Render web service |

The original `main.py` is retained as the original command-line version. Its additional notes, timestamp-based quote reference and local text storage are not features of the current web interface.

## 2. Application behaviour

The web form collects customer and job details, including service, surface, condition, finish, damage, photo availability and area. Server-side validation rejects missing required information, invalid basic contact details, numeric-only job descriptions and area values that are zero, negative, infinite or not valid numbers.

The base rate defaults to AUD 150 per square metre and is configurable through `BASE_RATE`. Damage adds 25% to the estimate. The lower and upper bounds are 90% and 110% of the adjusted amount, rounded to two decimal places.

Example: 50 m² of damaged marble requiring polishing:

```text
50 × 150 = 7,500
7,500 × 1.25 = 9,375
Minimum = 9,375 × 0.90 = 8,437.50
Maximum = 9,375 × 1.10 = 10,312.50
```

The program checks the classification rules in this order: damage produces High complexity and an inspection recommendation; missing photos produce Medium complexity and an inspection recommendation; poor, damaged or scratched conditions, or grinding, produce High complexity and an inspection recommendation; polishing, sealing (the keyword `sealer`) or a honed finish produce Medium complexity without an inspection recommendation. Otherwise, the result is Low complexity without an inspection recommendation.

## 3. System architecture

```mermaid
flowchart LR
    U[Browser] -->|HTTPS GET / POST| R[Render web service]
    subgraph Container[Docker container]
        G[Gunicorn] --> F[Flask app.py]
        F --> Q[quote_service.py]
        F --> T[Jinja HTML template]
        F --> D[database.py]
    end
    R --> G
    D -->|psycopg and internal DATABASE_URL| P[(Render PostgreSQL 18)]
    D -.->|Local fallback when URL is absent| S[(SQLite)]
    T -->|Rendered response| U
```

**Figure 1. Runtime architecture.** PostgreSQL is the configured production storage service; SQLite is used for local development and isolated tests. The two databases are alternative backends, not simultaneous destinations.

The browser submits form data to Flask. I use Gunicorn to serve the Flask application inside the container. Flask validates the input, calls the business logic and calls the database module before rendering the result. PostgreSQL is hosted separately from the web container, so replacing the application container does not delete saved quotes while the database remains available.

The `/health` endpoint returns application status, environment and version. It provides a simple check that the web application responds; it does not independently test database connectivity.

## 4. Technology selection and dependencies

| Technology | Why I chose it | Alternative and why I did not choose it |
|---|---|---|
| Git and GitHub | Version history, remote source repository and commit identifiers connecting releases to source code. | GitLab also integrates source control and CI/CD; GitHub avoids migrating the existing project. |
| GitHub Actions | Runs YAML-defined workflows on hosted Linux runners, integrates repository events, secrets and artifacts. | Jenkins offers extensive customisation but requires more server administration. GitLab CI is another integrated alternative. |
| Python 3.12 | Common runtime for CI and Docker; compatible with the existing Python business logic. | Rewriting in Node.js would introduce unnecessary migration work. Local development used Python 3.13.3. |
| Flask 3.1.2 | Lightweight HTTP routing, request handling and server-rendered templates for a small form-based application. | Django offers an ORM, administration and authentication but adds complexity not required by this prototype. |
| Jinja / HTML / CSS | Server-rendered responsive interface without a separate frontend build pipeline. | React could support richer client-side interactions but would add JavaScript dependencies and build steps. |
| pytest 8.4.2 | Assertions, tests with multiple input values, fixtures, custom hooks and JUnit XML output. | Python unittest is built in, but pytest provides concise fixtures and testing multiple input values for this suite. |
| Gunicorn 23.0.0 | Production WSGI server with two workers; avoids exposing Flask's development server in the cloud. | Waitress is another WSGI server; Gunicorn suits the Linux container runtime. |
| Docker / Buildx | Packages the runtime, dependencies and application into a repeatable image; supports build caching. | Direct source deployment is simpler but gives less explicit control over the runtime image. |
| GitHub Container Registry (GHCR) | Stores versioned images alongside the source repository and supports authentication with GITHUB_TOKEN. | Docker Hub is a suitable registry but introduces another service and authentication configuration. |
| Render | Managed container hosting, HTTPS endpoint, deploy hooks and deployment history, with a free option suitable for this assessment. | Google Cloud Run offers managed container hosting and scaling but requires a different registry/IAM setup; AWS EC2 offers more infrastructure control with more manual setup and maintenance. |
| SQLite | Embedded database requiring no separate server for local development or automated tests. | A local PostgreSQL instance would provide a setup more similar to production but require additional setup. |
| PostgreSQL 18 | Managed relational storage separate from the application container, that supports SQL queries and transactions. | MySQL is another relational option; SQLite alone would not provide durable storage on an temporary cloud filesystem. |
| psycopg 3.2.9 | Python PostgreSQL driver; parameterised SQL and connection context management. | SQLAlchemy could abstract database operations but adds another dependency and is unnecessary for the small schema. |
| Mermaid | Text-based architecture diagrams maintained alongside the code and rendered by GitHub. | Draw.io provides graphical editing but requires separate diagram files to be kept in sync. |

Python dependencies are pinned in `requirements.txt`. pip installs the same declared dependencies in CI and in the Docker build. The PostgreSQL driver connects the Python application to the managed database; it does not replace the database server. Docker provides the execution environment, GHCR distributes the image, and Render runs it. Each service has a different job (GitHub, n.d.-a; Docker, n.d.; Render, n.d.-a).

## 5. CI/CD architecture

```mermaid
flowchart TD
    A[Developer changes code] --> B[GitHub repository]
    B -->|Push or pull request to main| C[Continuous Integration]
    M[Manual dispatch or weekly schedule] --> C
    C --> D[Checkout and install dependencies]
    D --> E[Python syntax check]
    E --> F[Run pytest]
    F --> L[Upload test logs and XML reports]
    F --> G{Successful CI from push to main in same repository?}
    G -->|No| H[No deployment]
    G -->|Yes| I[Continuous Delivery]
    I --> J[Checkout exact tested commit]
    J --> K[Build and publish Docker image]
    K --> N[GHCR version and SHA tags]
    K --> W[Upload workflow configuration]
    W --> O[Secure Render deploy hook with SHA image tag]
    N --> P[Render pulls selected image]
    O --> P
    P --> R[Cloud application and PostgreSQL]
```

**Figure 2. CI/CD workflow and release gate.** If tests fail, the image is not published. Pull request, manual and scheduled checks do not deploy the application either. CD only runs its deployment job after successful CI from a push to main in the same repository.

I use CI to check changes and CD to package and publish the application. In this project, CD also starts the cloud deployment automatically. The workflow's successful hook request means Render accepted the deployment request, not that the application has necessarily finished starting. Render deployment status and a live application test are checked separately.

## 6. Continuous Integration

File: [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

## 6. Continuous Integration

File: [.github/workflows/ci.yml](.github/workflows/ci.yml)

I use GitHub Actions to automatically check and test my application.

The workflow runs on Ubuntu, which is provided by GitHub.

| Step | Purpose |
|---|---|
| Checkout | Downloads the project files. |
| Set up Python | Sets up Python 3.12 and caches dependencies. |
| Install dependencies | Installs the packages from `requirements.txt`. |
| Check Python syntax | Checks the Python files for syntax errors using `compileall`. |
| Run automated tests | Runs pytest and creates test reports. |
| Upload test reports | Saves the reports on GitHub for 30 days, even if tests fail, provided the reports exist. |

I use `compileall` to check the Python code before running the automated tests. This helps identify syntax errors early.

### Workflow triggers

| Trigger | Behaviour |
|---|---|
| `push` to `main` | Runs CI; successful eligible runs can start CD. |
| `pull_request` targeting `main` | Validates proposed changes without deploying them. |
| `workflow_dispatch` | Allows a developer to request a test run manually. |
| `schedule` | Runs a weekly check at `0 20 * * 1` (Monday 20:00 UTC, Tuesday 06:00 Queensland time). Scheduled runs may be delayed by GitHub. |
| `workflow_run` | Starts the dependent CD workflow when CI completes on `main`; its job condition determines whether deployment is permitted. |

I included two more advanced triggers: a weekly schedule and a workflow that depends on the result of another workflow. The schedule checks the application even when no new code is pushed. The dependent workflow prevents a failed test run from releasing an image (GitHub, n.d.-a).

### Automated testing and persistent reports

```bash
mkdir -p reports
python -m pytest -v --junitxml=reports/test-results.xml --log-file=reports/test.log --log-file-level=INFO
```

`tests/conftest.py` defines logging hooks that record the session start, individual test names, outcomes, durations and final exit status. I also added an automatic fixture that removes `DATABASE_URL` and assigns a unique temporary SQLite database path for each test. This avoids accidental writes to production and keeps the data from each test separate.

| Test file | Number | Coverage |
|---|---:|---|
| `tests/test_quote.py` | 21 | Pricing, configurable base rate, invalid area values, classification and input validation. |
| `tests/test_app.py` | 8 | Homepage, health endpoint, environment metadata, successful submission and invalid inputs. |
| `tests/test_database.py` | 2 | Saving a quote and preserving multiple records. |
| **Total** | **31** | **All passed in the verified local run.** |

Example test scenarios:

| Scenario | Expected result |
|---|---|
| 50 m² without damage | 6,750–8,250 at the default base rate |
| 50 m² with damage | 8,437.50–10,312.50 |
| Area is 0, negative, non-numeric, NaN or infinity | Rejected |
| Damage is present | High complexity; inspection Yes |
| Photos are unavailable without damage | Medium complexity; inspection Yes |
| Two quotes saved to SQLite | Two records remain in the table |

On 6 December 2026 the final local suite reported `31 passed in 0.30s`. GitHub CI run #3 completed successfully in 16 seconds. These were the actual times recorded during testing.

The workflow uploads `reports/test-results.xml` and `reports/test.log` under `test-reports-<run_id>`. To retrieve them, open GitHub Actions, select a CI run and download the artifact from its summary. The XML report can be read by other testing tools, while the text log makes it easier to investigate errors. Artifact retention is 30 days rather than permanent storage (GitHub, n.d.-b; pytest, n.d.).

## 7. Continuous Delivery and deployment

File: [`.github/workflows/docker-cd.yml`](.github/workflows/docker-cd.yml)

The workflow uses `workflow_run` to depend on CI. I added a condition to the deployment job that requires a successful conclusion, a push event and a matching source repository. It checks out the exact SHA that passed CI instead of checking out whichever commit happens to be latest when CD starts.

```yaml
if: >
  github.event.workflow_run.conclusion == 'success' &&
  github.event.workflow_run.event == 'push' &&
  github.event.workflow_run.head_repository.full_name == github.repository
```

| Step | Purpose |
|---|---|
| Checkout tested source | Uses `github.event.workflow_run.head_sha` to identify the tested commit. |
| Configure image name | Converts the repository name to lowercase and exports it to `GITHUB_ENV`. |
| Set up Docker Buildx | Configures the image builder. |
| Log in to GHCR | Uses the workflow's GitHub token rather than a hard-coded password. |
| Build and publish | Builds the Dockerfile with production arguments and pushes tagged images. |
| Export workflow configuration | Uploads the workflow YAML files as a downloadable artifact. |
| Trigger Render | Sends a deploy-hook request identifying the exact SHA-tagged image. |

The registry image is `ghcr.io/chisimo/dev1004-a3-smart-quote-assistant` with three tags: `latest`, `2.0.0` and the full tested commit SHA. The first two tags can point to newer images after another build. The SHA tag helps identify the commit used to build the image. It should not be reused for unrelated code. Render also records image digests and deployment history.

The workflow uses `curl --fail --silent --show-error --max-time 60` and URL-encodes the `imgURL` parameter. The deploy-hook URL comes from `RENDER_DEPLOY_HOOK_URL`, a GitHub Actions secret. The hook requests the SHA-tagged image rather than relying on the mutable `latest` tag (Render, n.d.-b).

### Optimisation and DRY principles

- A single dependency file and Dockerfile are reused instead of maintaining separate builds for every environment.
- I use shared workflow variables for the Python version, registry, application version and environment settings.
- The lowercase image name is generated once and reused across publication and deployment steps.
- pip caching and Buildx GitHub Actions caching reduce repeated dependency downloads and image build work.
- I reused existing GitHub and Docker actions for checkout, login and artifact upload instead of writing these steps from scratch.
- `workflow-configuration-<run_id>` exports `.github/workflows/` with hidden files included and 30-day retention. This provides a downloadable record of the automation configuration used by a delivery run.

## 8. Container architecture

```mermaid
flowchart LR
    A[Python 3.12 slim base] --> B[Install requirements.txt]
    B --> C[Create non-root appuser]
    C --> D[Copy application files]
    E[.dockerignore] --> D
    F[APP_VERSION and APP_ENV build arguments] --> D
    D --> G[Docker image]
    G --> H[Gunicorn on PORT]
    H --> I[HTTP health check]
```

**Figure 3. Container build and runtime.** The Dockerfile installs dependencies before copying application code, allowing the dependency layer to be reused when possible. The application runs as a non-root user with permission to write to its local working directory. The default port is 8080, also used by the Docker health check. Render is configured to use this port.

The `.dockerignore` file excludes unnecessary or sensitive local content, including Git metadata, local database files, environment files, virtual environments and reports. The image contains the application and its pinned dependencies, not production credentials.

## 9. Environment configuration and database integration

| Setting | Development | Testing | Production |
|---|---|---|---|
| `APP_ENV` | development | testing in CI | production |
| `APP_VERSION` | 2.0.0 default | 2.0.0 default | 2.0.0 |
| `BASE_RATE` | 150 default | 150 in CI; overridable in tests | 150 |
| `PORT` | 8080 default | 8080 for container checks | 8080 |
| `DATABASE_URL` | Unset | Removed by test fixture | Render internal PostgreSQL URL |
| `DATABASE_PATH` | quotes.db default | Unique temporary path | Not used when DATABASE_URL is set |

`APP_ENV` and `APP_VERSION` identify the environment and release in the health response. Database selection is based on the presence of `DATABASE_URL`, not on `APP_ENV` alone. The production configuration therefore depends on the correct database URL being supplied by Render.

```mermaid
flowchart TD
    A[save_quote] --> B{DATABASE_URL present?}
    B -->|Yes| C[psycopg connection]
    C --> D[(PostgreSQL)]
    B -->|No| E[sqlite3 connection]
    E --> F[(Local or temporary SQLite file)]
    D --> G[Create table if needed and insert summary]
    F --> G
    G --> H[Commit transaction]
```

**Figure 4. Database selection for different environments.** The database module creates the `quotes` table if necessary and inserts a summary using parameterised SQL. PostgreSQL uses `%s` placeholders and SQLite uses `?` placeholders. The PostgreSQL connection commits when its context exits successfully. For SQLite, the code calls commit explicitly.

| Column | Purpose |
|---|---|
| `id` | Database-generated primary key |
| `minimum`, `maximum` | Estimated price bounds |
| `complexity` | Low, Medium or High |
| `inspection` | Yes or No |
| `created_at` | Record creation timestamp |

The web application intentionally stores only the estimate summary, not the customer's name, email, phone number or address. The legacy CLI still writes its own local text file and must only be used with fictional data.

Render hosts the web service and PostgreSQL 18 database `smart-quote-db` in Singapore. The web service receives the internal database URL through its environment settings. The external database URL was used temporarily from the development computer for a read-only verification query. Neither URL belongs in source code or documentation (Render, n.d.-c; Psycopg, n.d.).

## 10. Security and operational controls

| Control | Implementation |
|---|---|
| Registry authentication | GitHub-provided `GITHUB_TOKEN`; CD has `packages: write`, CI uses `contents: read`. |
| Deployment authentication | `RENDER_DEPLOY_HOOK_URL` stored as a GitHub Actions secret. |
| Database credentials | `DATABASE_URL` stored in Render environment configuration, not GitHub source files. |
| Input handling | Server-side validation and parameterised SQL statements. |
| Container privileges | Gunicorn runs as non-root `appuser`. |
| Local data protection | `.gitignore` and `.dockerignore` exclude database files, legacy quote records and environment files. |
| Release control | Successful CI gate, exact tested SHA checkout and SHA-tagged deployment. |

Secrets must never be included in screenshots, logs, the submission ZIP or the public repository. If a credential is exposed, rotate it through the relevant service. The application is a public educational prototype, not a production-ready customer management system. Authentication, abuse protection, stricter validation, database error handling and a clear privacy policy and appropriate data protection would be required before real-world use.

## 11. Deployment history and rollback

On 6 December 2026, three successful Render deployments were completed:

| Time (AEST) | Revision / tag | Trigger |
|---|---|---|
| 11:04 am | `latest` | Initial deployment |
| 11:14 am | `405e9a2` | Deploy hook |
| 12:19 pm | `3a3c4c0` | Deploy hook |

GitHub Actions showed six successful workflow runs, including CI #3 (16 seconds) and Docker CD #3 (48 seconds). The latest Render deployment took 16.8 seconds and reached Live status. Render's Events view displayed previous revisions and rollback controls.

If a release causes problems, I can inspect the CI logs and Render logs, select a previously working deployment in Render and use its rollback control where available. Alternatively, revert the faulty source commit and push the correction through CI/CD. A rollback was available but was not executed during this assessment. Rolling back application code does not automatically roll back database contents or schema changes.

Render's built-in auto-deploy is disabled for this service because the GitHub Actions deploy hook controls releases after CI. This avoids an independent deployment bypassing the test gate.

## 12. Production verification

I opened the live application in a browser and submitted a quote using fictional data on 6 December 2026. The test used 50 m², damaged marble, polishing and available photos. The displayed result matched the expected estimate of AUD 8,437.50–10,312.50, High complexity and inspection Yes.

I then connected to PostgreSQL from my computer using psycopg and a temporary external connection URL. I ran this read-only query:

```sql
SELECT id, minimum, maximum, complexity, inspection, created_at
FROM quotes
ORDER BY id DESC
LIMIT 5;
```

Observed output (timestamp abbreviated):

```text
PostgreSQL connection successful!
Saved quote records:
(1, 8437.5, 10312.5, 'High', 'Yes', 2026-12-06 08:17:55...)
```

The matching record confirmed that the online application saved the quote summary in PostgreSQL. The automated database tests use SQLite; the PostgreSQL integration was verified separately through this live submission and read-only query.

## 13. Installation and usage

### Run locally

```bash
git clone https://github.com/ChiSimo/DEV1004-A3-Smart-Quote-Assistant.git
cd DEV1004-A3-Smart-Quote-Assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
unset DATABASE_URL
python app.py
```

Open `http://localhost:8080` in a browser. On Windows, activate the environment using the appropriate shell command (for PowerShell, `.venv\Scripts\Activate.ps1`). Use fictional data only. Local quote summaries are saved in `quotes.db` unless a different `DATABASE_PATH` is configured.

### Run automated tests

```bash
mkdir -p reports
python -m pytest -v --junitxml=reports/test-results.xml --log-file=reports/test.log --log-file-level=INFO
```

### Build and run with Docker

```bash
docker build --build-arg APP_ENV=development --build-arg APP_VERSION=2.0.0 -t smart-quote-assistant:a3 .
docker run --rm -p 127.0.0.1:8080:8080 -e APP_ENV=development smart-quote-assistant:a3
```

In another terminal:

```bash
curl http://127.0.0.1:8080/health
```

Expected response:

```json
{"environment":"development","status":"healthy","version":"2.0.0"}
```

Local container storage is temporary unless a persistent volume is configured. Stop the container with Ctrl+C. The earlier local Docker test verified a healthy container with `APP_ENV=testing` before the final database integration; the final image was subsequently built and deployed successfully by CD.

### Recreate the cloud configuration

1. Create a GitHub repository containing the application and both workflow files.
2. Allow the CD workflow to publish its image to GHCR using the configured token permissions.
3. Run CI/CD to publish the initial image (configure the deploy-hook step once the Render service exists).
4. Create a Render image-based web service using the accessible GHCR image and a PostgreSQL database in the same region.
5. Configure `APP_ENV=production`, `APP_VERSION=2.0.0`, `BASE_RATE=150`, `PORT=8080` and the internal `DATABASE_URL` on Render.
6. Store the Render deploy hook as the repository Actions secret `RENDER_DEPLOY_HOOK_URL` and disable independent Render auto-deployment.
7. Push a change to `main`, inspect the CI and CD results, verify Render reports Live and submit a fictional quote.

## 14. Project structure

```text
DEV1004-A3-Smart-Quote-Assistant/
├── .github/workflows/
│   ├── ci.yml
│   └── docker-cd.yml
├── templates/index.html
├── tests/
│   ├── conftest.py
│   ├── test_app.py
│   ├── test_database.py
│   └── test_quote.py
├── app.py
├── database.py
├── quote_service.py
├── main.py                 # Legacy CLI
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

Generated local reports and database files are excluded from source control. Any original Assessment 1 diagrams retained in `docs/` describe the earlier implementation; the Mermaid diagrams in this README describe Assessment 3.

## 15. Limitations and future improvements

### Current limitations

- The free Render service may take longer to start after a period of inactivity.
- The free PostgreSQL database expires on 5 January 2027.
- The price calculation is simplified and does not represent a formal quote.
- Job classification is based on rules and keywords.
- Email and phone validation are basic.
- The application does not support photo uploads.
- The application does not have a login system and should only be used with fictional customer information.
- The health check confirms that the application is running but does not check the database connection.
- If `DATABASE_URL` is missing, the application uses SQLite instead of PostgreSQL.
- PostgreSQL was tested manually, while the automated database tests use SQLite.

### Future improvements

- Improve the price calculation for different services and materials.
- Improve email and phone validation.
- Add photo uploads and secure user accounts.
- Add automated tests for PostgreSQL.
- Improve database error handling and add regular backups.
- Improve database configuration and health checks.
- Add automatic checks after each cloud deployment.
- Improve security by checking dependencies for known vulnerabilities.
- Prevent multiple deployments from running at the same time.

## 16. References and technical documentation

Official technical documentation for the tools and configuration described in this project.

- Docker (n.d.) *Docker build overview*. Available at: https://docs.docker.com/build/
- Flask (n.d.) *Flask documentation*. Available at: https://flask.palletsprojects.com/en/stable/
- GitHub (n.d.-a) *Events that trigger workflows*. Available at: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- GitHub (n.d.-b) *Store and share data with workflow artifacts*. Available at: https://docs.github.com/en/actions/tutorials/store-and-share-data
- GitHub (n.d.-c) *Working with the Container registry*. Available at: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
- Mermaid (n.d.) *Flowcharts*. Available at: https://mermaid.js.org/syntax/flowchart.html
- PostgreSQL Global Development Group (n.d.) *PostgreSQL documentation*. Available at: https://www.postgresql.org/docs/
- Psycopg (n.d.) *Psycopg 3 documentation*. Available at: https://www.psycopg.org/psycopg3/docs/
- pytest (n.d.) *pytest documentation*. Available at: https://docs.pytest.org/en/stable/
- Python Software Foundation (n.d.) *sqlite3 — DB-API 2.0 interface for SQLite databases*. Available at: https://docs.python.org/3/library/sqlite3.html
- Render (n.d.-a) *Web services*. Available at: https://render.com/docs/web-services
- Render (n.d.-b) *Deploy hooks*. Available at: https://render.com/docs/deploy-hooks
- Render (n.d.-c) *Render Postgres*. Available at: https://render.com/docs/postgresql

---

DEV1004 Assessment 3 | Smart Quote Request Assistant | Simona Chiapperino
