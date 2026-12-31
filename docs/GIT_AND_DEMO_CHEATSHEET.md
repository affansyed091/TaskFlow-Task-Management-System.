# Git and Demo Cheatsheet

Replace `OWNER`, `REPO`, and branch names with your actual repository values. Run commands in the Codespaces terminal.

## 1. Required Git commands

```bash
# Initialize a new local repository (only if you did not clone one)
git init

# Clone an existing GitHub repository (run outside the repository directory)
git clone https://github.com/OWNER/REPO.git
cd REPO

# Inspect working tree
git status

# Stage and commit work
git add README.md
git add .
git commit -m "Add TaskFlow application and DevOps pipelines"

# List local and remote branches
git branch
git branch -a

# Create/switch branches
git switch -c feature/task-filter
# Older equivalent:
git checkout -b feature/task-filter

# Push branch and set upstream
git push -u origin feature/task-filter

# Fetch remote refs without merging
git fetch origin

# Pull and integrate latest branch
git pull origin main

# Merge a feature branch into main
git switch main
git pull origin main
git merge feature/task-filter
git push origin main

# Inspect history
git log --oneline --graph --decorate --all
```

## 2. GitHub collaboration steps

1. Create Issues for app features, tests, Docker, Jenkins, GitHub Actions, and Azure.
2. Assign each issue to a real team member.
3. Each member creates a feature branch and makes meaningful commits.
4. Push the branch and open a Pull Request targeting `main`.
5. Ask another member to review; address comments and required checks.
6. Merge the approved PR and verify the `main` pipeline runs.
7. Track the issue/PR in a GitHub Project board.

## 3. Simulated merge conflict and resolution

Run this in a throwaway local repository or branch. It deliberately changes the same line on two branches.

```bash
mkdir git-conflict-demo && cd git-conflict-demo
git init -b main
git config user.name "Demo Student"
git config user.email "demo@example.com"
printf 'project=TaskFlow\n' > settings.txt
git add settings.txt && git commit -m "Add initial settings"

git switch -c feature/change-project-name
printf 'project=TaskFlow-Feature\n' > settings.txt
git commit -am "Change project name in feature branch"

git switch main
printf 'project=TaskFlow-Main\n' > settings.txt
git commit -am "Change project name in main"

# This merge is expected to report a conflict
git merge feature/change-project-name || true
cat settings.txt

# Resolve by editing the file to the agreed final value
printf 'project=TaskFlow-Resolved\n' > settings.txt
git add settings.txt
git commit -m "Resolve settings merge conflict"
git status
git log --oneline --graph --all
```

For a live GitHub demonstration, reproduce the same-line edits in two pushed branches and resolve the PR conflict in the Codespaces editor or GitHub UI.

## 4. Docker demonstration

```bash
docker build -t taskflow:demo .
docker run -d --name taskflow-demo -p 5000:5000 taskflow:demo
curl -i http://localhost:5000/health
docker ps
docker logs taskflow-demo
docker stop taskflow-demo
docker rm taskflow-demo
```

## 5. Scenario A — Successful deployment

1. Make a harmless change (for example, edit the page subtitle in `app/__init__.py`).
2. Run `pytest -q` locally.
3. Commit and push to `main` (or merge a reviewed PR).
4. Open GitHub → Actions → latest `TaskFlow CI-CD` run.
5. Confirm CI, Docker Hub push, Azure login/deploy, and health verification all pass.
6. Open `https://WEBAPP_NAME.azurewebsites.net` and `/health`.

```bash
git switch main
git pull origin main
# edit app/__init__.py
pytest -q
git add app/__init__.py && git commit -m "Update TaskFlow landing page"
git push origin main
curl -i https://WEBAPP_NAME.azurewebsites.net/health
```

## 6. Scenario B — Controlled failed build, logs, fix, rerun

Do this only on a temporary branch. Never merge the deliberately broken test.

```bash
git switch -c demo/intentional-test-failure
# Change one expected value in tests/test_tasks.py to an intentionally wrong value.
# Example: change expected status 201 to 299 in test_create_and_list_task.
pytest -q                         # must fail locally

git add tests/test_tasks.py
git commit -m "Demo: introduce controlled failing assertion"
git push -u origin demo/intentional-test-failure
```

Open the PR and inspect Actions → failed CI job → `Run automated tests` logs. Capture the failure. Then restore the correct assertion (201), rerun `pytest -q`, commit the fix, push, and capture the green check.

```bash
# After fixing the assertion
git add tests/test_tasks.py
git commit -m "Fix demonstration test assertion"
git push
pytest -q
```

Close the demonstration PR without merging if the branch history would leave an intentionally failing commit on `main`; alternatively squash only the corrected final state after confirming all checks pass.

## 7. Scenario C — New feature release through branch and PR

```bash
git switch main
git pull origin main
git switch -c feature/task-api-enhancement
# Implement and test a small feature; update tests and README.
pytest -q
git add .
git commit -m "Add task API enhancement"
git push -u origin feature/task-api-enhancement
```

1. Open GitHub → Pull requests → New pull request.
2. Base: `main`; compare: `feature/task-api-enhancement`.
3. Request a teammate review and wait for CI checks.
4. Merge the approved PR.
5. Confirm the push-to-main workflow publishes and deploys.
6. Verify the new feature on the public Azure URL.

## 8. Scenario D — Roll back to a known-good image

Before a release, record the known-good commit SHA shown in GitHub Actions and confirm that its Docker Hub tag exists. Rollback redeploys that immutable image tag to the same App Service; it does not change the Git branch.

```bash
# Authenticate first: az login
az account set --subscription "$AZURE_SUBSCRIPTION_ID"

# Set values from your Azure and Docker Hub setup
export RG='your-resource-group'
export WEBAPP='your-webapp-name'
export DOCKERHUB_USERNAME='your-dockerhub-user'
export KNOWN_GOOD_SHA='paste-known-good-40-character-commit-sha'
export DOCKERHUB_TOKEN='your-dockerhub-access-token'

az webapp config container set \
  --resource-group "$RG" --name "$WEBAPP" \
  --container-image-name "$DOCKERHUB_USERNAME/taskflow:$KNOWN_GOOD_SHA" \
  --container-registry-url https://index.docker.io \
  --container-registry-user "$DOCKERHUB_USERNAME" \
  --container-registry-password "$DOCKERHUB_TOKEN"
az webapp restart --resource-group "$RG" --name "$WEBAPP"

# Verify availability
curl --retry 30 --retry-delay 10 --retry-connrefused --fail \
  "https://${WEBAPP}.azurewebsites.net/health"
```

Do not commit the token or paste it into shell history in a shared environment. Prefer a short-lived shell session, prompt-based secret input, or a secure secret manager. After the demo, rotate the Docker Hub token if it was exposed.

## 9. Jenkins demonstration

1. Start Jenkins on a Docker-capable VM or host using `docker compose -f docker-compose.jenkins.yml up -d`.
2. Open `http://localhost:8080` (in Codespaces, use the forwarded port 8080 URL).
3. Complete the initial unlock and install suggested plugins plus Pipeline, Git, Credentials Binding, and Workspace Cleanup if not present.
4. Add the eight credential IDs documented in `PROJECT_REPORT.md`. Use the Docker Hub Read & Write token for `dockerhub-creds` and the Read-only token for `dockerhub-token`.
5. Create a Pipeline job → Pipeline script from SCM → Git → repository URL → branch `*/main` → script path `Jenkinsfile`.
6. Configure GitHub webhook to `https://YOUR-JENKINS-URL/github-webhook/` if publicly reachable; otherwise use periodic/manual polling for the demonstration.
7. Run Build Now and capture all eight stages.

Jenkins in a Codespace may not be able to access the Docker daemon due to nested-container restrictions. If `/var/run/docker.sock` is unavailable or denied, run Jenkins on an Azure/Linux VM or another Docker-enabled host and keep the repository/pipeline unchanged.

## 10. Monitoring commands

```bash
az webapp log config --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" --application-logging filesystem --level information --docker-container-logging filesystem
az webapp log tail --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME"
curl -i "https://${AZURE_WEBAPP_NAME}.azurewebsites.net/health"
```
