# TaskFlow — Cloud Computing DevOps Project

TaskFlow is a lightweight Flask task manager built to demonstrate the complete software delivery lifecycle: Git collaboration, automated tests, Docker packaging, Docker Hub publishing, and two independent deployment pipelines to one Azure App Service.

## Features

- View all tasks in a simple browser interface (`GET /`).
- Create tasks with a title and optional description (`POST /tasks` or `POST /api/tasks`).
- Mark tasks complete/reopen (`PATCH /api/tasks/<id>` or browser toggle).
- Delete tasks (`DELETE /api/tasks/<id>` or browser delete).
- Health endpoint (`GET /health`) for container and Azure verification.
- SQLite persistence; configurable database path.

## Technology stack

Python 3.12, Flask, SQLite, pytest, Gunicorn, Docker, Docker Hub, Jenkins, GitHub Actions, Azure App Service (Linux custom container).

## Run locally in GitHub Codespaces

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python run.py
```

Open port **5000** from the Codespaces Ports tab. Test the health endpoint:

```bash
curl http://127.0.0.1:5000/health
```

Run automated tests and build validation:

```bash
pytest -q
python -m compileall -q app run.py
```

## Docker

```bash
docker build -t taskflow:local .
docker run --rm -d --name taskflow -p 5000:5000 -e PORT=5000 taskflow:local
curl http://localhost:5000/health
docker logs taskflow
docker stop taskflow
```

For durable local data, mount a volume and set `DATABASE_PATH=/data/taskflow.sqlite`.

## Required repository configuration

Create a Docker Hub repository named `taskflow`. Configure GitHub repository secrets listed in `docs/PROJECT_REPORT.md`. Set GitHub Actions workflow permissions to allow OIDC token issuance (the workflow requests `id-token: write`). Add the repository's `main` branch as the federated credential subject on the Azure app registration.

Both workflows publish `DOCKERHUB_USERNAME/taskflow` and deploy the immutable commit-SHA tag to the same `AZURE_WEBAPP_NAME` in `AZURE_RESOURCE_GROUP`. Jenkins uses a Jenkins credential-backed service principal; GitHub Actions uses Azure OIDC.

## Azure setup

After `az login`, export the required variables and run:

```bash
export AZURE_SUBSCRIPTION_ID='your-subscription-id'
export AZURE_RESOURCE_GROUP='rg-taskflow-student'
export AZURE_LOCATION='centralindia'
export AZURE_WEBAPP_NAME='taskflow-youruniqueid'
export DOCKERHUB_USERNAME='your-dockerhub-user'
export DOCKERHUB_TOKEN='your-dockerhub-access-token'
export AZURE_PLAN_SKU='F1' # use B1 if F1 is unavailable or too restrictive
bash scripts/azure-setup.sh
```

The script is idempotent for the resource group, plan, and app. F1 is the default to minimize student costs; Microsoft documents Linux custom-container use on F1 in supported configurations. F1 has strict limits and does not support Always On. If F1 is unavailable or unsuitable in your subscription/region, set `AZURE_PLAN_SKU=B1`. Confirm quota, container support, pricing, and student-credit eligibility before creation. The script enables Always On only for non-F1 plans.

## Team collaboration

Use GitHub Issues to assign work, feature branches for changes, Pull Requests for review, and GitHub Projects to track progress. Each student should author meaningful commits under their own Git identity and contribute to code, tests, pipeline configuration, documentation, or deployment validation. See `docs/GIT_AND_DEMO_CHEATSHEET.md`.

## CI/CD files

- `Jenkinsfile`: required eight-stage Jenkins pipeline.
- `.github/workflows/ci-cd.yml`: pull-request CI and main-branch Docker Hub/Azure CD.
- `docker-compose.jenkins.yml`: Jenkins controller container for a Docker-capable host.
- `scripts/azure-setup.sh`: repeatable Azure resource setup.

## Team contribution record

Complete the contribution table in `docs/PROJECT_REPORT.md` with actual names, work, commits, and evidence. Do not invent contributions or screenshots.
