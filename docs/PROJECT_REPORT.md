# TaskFlow — Technical Project Report

**Course:** Cloud Computing
**Project:** Practical Project — End-to-End Web Application Deployment Using DevOps and Microsoft Azure
**Team size:** 3–4 students
**Submission date:** [DD Month YYYY]

## 1. Project overview and objectives

TaskFlow is a small task-management web application. The project demonstrates how an application is version-controlled, tested, packaged as a container, published to a registry, deployed through two independent CI/CD systems, and monitored on Microsoft Azure. Application complexity is intentionally limited so the main focus remains the DevOps lifecycle.

**Repository URL:** [PASTE GITHUB REPOSITORY URL]
**Docker Hub image:** [PASTE DOCKER HUB REPOSITORY URL]
**Azure public URL:** [PASTE HTTPS://APP-NAME.AZUREWEBSITES.NET]
**Azure health URL:** [PASTE HTTPS://APP-NAME.AZUREWEBSITES.NET/health]

## 2. Functional requirements and application modules

1. **Task listing:** browser page and `GET /api/tasks` return persisted tasks.
2. **Task creation:** `POST /api/tasks` validates and stores a task title and description.
3. **Task lifecycle:** `PATCH /api/tasks/<id>` updates completion state; `DELETE /api/tasks/<id>` removes it.
4. **Health monitoring:** `GET /health` returns JSON and HTTP 200 when the service and database respond.

## 3. Technology stack

| Area | Technology | Purpose |
|---|---|---|
| Application | Python 3.12, Flask | HTTP routes and UI |
| Persistence | SQLite | Simple task storage |
| Tests | pytest | Automated endpoint and CRUD tests |
| Runtime | Gunicorn | Production WSGI server |
| Container | Docker | Reproducible application image |
| Registry | Docker Hub | Image storage and distribution |
| Version control | Git, GitHub | Source history and collaboration |
| CI/CD 1 | Jenkins | Eight-stage pipeline |
| CI/CD 2 | GitHub Actions | Hosted CI and OIDC deployment |
| Cloud | Azure App Service for Linux | Public container hosting |
| Monitoring | App Service logs and health endpoint | Basic availability verification |

## 4. System architecture

```mermaid
flowchart LR
  Dev[Team members] --> Git[GitHub repository]
  Git --> PR[Issues, branches and Pull Requests]
  Git --> GH[GitHub Actions]
  Git --> JK[Jenkins]
  GH --> Tests1[pytest and build]
  JK --> Tests2[pytest and build]
  Tests1 --> Hub[Docker Hub taskflow image]
  Tests2 --> Hub
  Hub --> Web[Azure App Service for Linux]
  GH -->|OIDC deploy| Web
  JK -->|Service principal deploy| Web
  Web --> App[TaskFlow Flask container]
  App --> DB[(SQLite file storage)]
  Monitor[Health check and App Service logs] --> Web
```

## 5. Git and collaboration

The team uses `main` as the protected integration branch. Work is performed on feature branches and merged through reviewed Pull Requests. GitHub Issues assign tasks; GitHub Projects tracks their status. A controlled merge conflict is resolved and documented in the demonstration evidence.

**Repository URL:** [PASTE URL]
**Issues board URL:** [PASTE URL]
**GitHub Project URL:** [PASTE URL]
**Pull Request examples:** [PASTE PR URLS]

## 6. Docker implementation

The Dockerfile uses a slim Python base image, installs pinned dependencies, runs Gunicorn as a non-root user, exposes port 5000, and defines a container health check. `.dockerignore` keeps tests, local databases, and development files out of the production image. The image is tagged with the Git commit SHA for traceability and `latest` for convenience.

**Docker Hub image URL:** [PASTE URL]
**Build screenshot:** [INSERT SCREENSHOT: Docker image build]
**Container run/log screenshot:** [INSERT SCREENSHOT: running container and logs]

## 7. Automated tests

The pytest suite covers the health endpoint, create/list behavior, completion update and deletion, and invalid input. CI runs tests before Docker publication or deployment. A deliberately failing test is introduced only on a temporary demonstration branch and is reverted/fixed before merging.

**Test command:** `pytest -q`
**Passing test output screenshot:** [INSERT SCREENSHOT]
**Controlled failing pipeline screenshot:** [INSERT SCREENSHOT]

## 8. Jenkins CI/CD pipeline

Jenkins checks out source, installs dependencies, validates the build, runs pytest, builds the image, publishes it to Docker Hub, deploys the image to the Azure Web App, and verifies `/health`. Jenkins credentials are stored in the Jenkins credential store and referenced by IDs; secrets are not committed to Git.

```mermaid
flowchart TD
  A[GitHub webhook / manual trigger] --> B[Source Code Checkout]
  B --> C[Dependency Installation]
  C --> D[Build validation]
  D --> E[Testing: pytest]
  E --> F[Docker Build]
  F --> G[Image Publishing: Docker Hub]
  G --> H[Deployment: Azure App Service]
  H --> I[Verification: curl /health]
  I --> J{Healthy?}
  J -->|Yes| K[Pipeline success]
  J -->|No| L[Fail pipeline and inspect logs]
```

**Jenkins URL:** [PASTE JENKINS DASHBOARD URL]
**Pipeline job URL:** [PASTE JOB URL]
**Successful run screenshot:** [INSERT SCREENSHOT]
**Failed run screenshot:** [INSERT SCREENSHOT]

### Jenkins credential IDs

| Jenkins credential ID | Type | Stored value |
|---|---|---|
| `dockerhub-creds` | Username/password | Docker Hub username and access token |
| `azure-sp` | Username/password | Azure service-principal client ID / client secret |
| `azure-tenant-id` | Secret text | Azure tenant ID |
| `azure-subscription-id` | Secret text | Azure subscription ID |
| `azure-resource-group` | Secret text | Exact Azure resource group name |
| `azure-webapp-name` | Secret text | Exact Azure Web App name |
| `dockerhub-username` | Secret text | Docker Hub username |
| `dockerhub-token` | Secret text | Docker Hub access token |

The pipeline expects a Jenkins agent with Python 3, Docker CLI, Docker daemon access, curl, and a working outbound network connection. For Codespaces, Docker-in-Docker/socket behavior may be restricted; run Jenkins on a Docker-capable VM if the Codespaces environment does not permit it.

## 9. GitHub Actions CI/CD pipeline

The `ci` job runs on GitHub-hosted Ubuntu runners for pushes and pull requests. It installs Python dependencies, runs tests, validates Python compilation, and builds the container. The `publish-deploy` job runs only after successful CI on a push to `main`; it pushes an immutable SHA tag and `latest` to Docker Hub, authenticates to Azure through OIDC, updates the same App Service, and checks `/health`.

```mermaid
flowchart TD
  A[Push or Pull Request to main] --> B[GitHub-hosted Ubuntu runner]
  B --> C[Checkout and Python setup]
  C --> D[Install dependencies]
  D --> E[pytest and compile validation]
  E --> F[Docker build]
  F --> G{Push to main?}
  G -->|No: PR| H[CI result; no publish/deploy]
  G -->|Yes| I[Docker Hub login and push SHA tag]
  I --> J[Azure OIDC login]
  J --> K[Deploy same Azure Web App]
  K --> L[Verify /health]
```

**Workflow URL:** [PASTE GITHUB ACTIONS RUN URL]
**Successful workflow screenshot:** [INSERT SCREENSHOT]
**PR checks screenshot:** [INSERT SCREENSHOT]

### GitHub repository secrets

| Secret name | Value |
|---|---|
| `DOCKERHUB_USERNAME` | Docker Hub username |
| `DOCKERHUB_TOKEN` | Docker Hub access token (Read & Write; image publishing) |
| `DOCKERHUB_READ_TOKEN` | Docker Hub access token (Read-only; App Service image pulls) |
| `AZURE_CLIENT_ID` | Azure app registration / service principal client ID |
| `AZURE_TENANT_ID` | Microsoft Entra tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Azure subscription ID |
| `AZURE_RESOURCE_GROUP` | Resource group containing the app |
| `AZURE_WEBAPP_NAME` | Exact existing Azure Web App name |

Configure a federated credential on the Azure app registration with issuer `https://token.actions.githubusercontent.com`, subject `repo:OWNER/REPOSITORY:ref:refs/heads/main`, and audience `api://AzureADTokenExchange`. Grant the service principal the minimum required deployment role on the target resource group or web app. If deployments are also required from GitHub Environments, configure the matching environment subject separately.

## 10. Jenkins vs GitHub Actions

| Comparison | Jenkins | GitHub Actions |
|---|---|---|
| Hosting | Self-managed controller/agents | GitHub-hosted or self-hosted runners |
| Configuration | Jenkinsfile (Pipeline as Code) | YAML workflow |
| Maintenance | Team maintains controller, plugins, agents | GitHub manages hosted runner platform |
| Extensibility | Large plugin ecosystem | Marketplace actions and native integrations |
| Secrets | Jenkins Credentials Store | GitHub Actions Secrets / OIDC |
| Azure auth here | Service principal credential | OIDC federated credential |
| Trigger | GitHub webhook or manual | Push and Pull Request events |
| Cost factors | VM/compute and administration | Included runner minutes / usage limits |
| Best fit | Custom, self-hosted workflows | Repository-native automation |

## 11. Azure infrastructure and deployment

**Subscription:** Azure for Students
**Resource group:** [PASTE RESOURCE GROUP]
**Region:** [PASTE REGION]
**App Service plan:** [PASTE PLAN NAME AND SKU]
**Web App name:** [PASTE WEB APP NAME]
**Public URL:** [PASTE URL]

The Azure setup script creates a resource group, Linux App Service plan, and Web App for Containers, configures Docker Hub access and runtime settings, enables basic application/container logs, and restarts the app. Microsoft documents Linux custom-container use on F1 in supported configurations, but F1 has strict limits and is not available in every subscription/region combination. F1 is the script default to minimize cost; B1 is the fallback if F1 is unavailable or unsuitable. Verify student subscription quota and credit consumption before creation.

**Azure resource overview screenshot:** [INSERT SCREENSHOT]
**Container configuration screenshot:** [INSERT SCREENSHOT]
**Public TaskFlow browser screenshot:** [INSERT SCREENSHOT]

## 12. Monitoring and troubleshooting

- Availability probe: `curl -i https://APP.azurewebsites.net/health`.
- App Service container logs: `az webapp log tail --resource-group RESOURCE_GROUP --name WEBAPP_NAME`.
- App Service diagnostics: Azure Portal → Web App → Monitoring → Log stream / Diagnose and solve problems.
- A non-200 health response should fail the pipeline and trigger investigation of container startup logs, port configuration, image pull permissions, and app settings.
- SQLite on App Service local container storage is not a production-grade durable database. This project uses it for a simple demonstration; production deployment should use Azure Database or mounted persistent storage with backup strategy.

**Log stream screenshot:** [INSERT SCREENSHOT]
**Health check screenshot:** [INSERT SCREENSHOT]

## 13. Mandatory deployment scenarios and evidence

| Scenario | Procedure | Evidence to capture |
|---|---|---|
| A — Successful deployment | Commit a safe UI/API change, push to `main`, watch pipeline, open Azure URL | Passing pipeline and updated public app |
| B — Failed build | On a temporary branch, intentionally change one test assertion to fail, push/PR, inspect pytest logs, restore assertion, rerun | Red failed test job and subsequent green run |
| C — New feature release | Create feature branch, implement feature, push, open PR, review, merge to `main`, verify deployment | PR review/merge, successful pipeline, live feature |
| D — Deployment recovery | Deploy a known-good SHA image tag using the rollback command in cheatsheet; verify `/health` | Before/after image tag and healthy URL |

**Scenario A screenshot:** [INSERT]
**Scenario B failed build screenshot:** [INSERT]
**Scenario B fixed build screenshot:** [INSERT]
**Scenario C PR and release screenshots:** [INSERT]
**Scenario D rollback and verification screenshots:** [INSERT]

## 14. Team member contributions

Replace sample role descriptions with actual names and verifiable work. Each member should make commits using their own GitHub identity.

| Team member | Assigned responsibility | Actual contributions / commit or PR links |
|---|---|---|
| Student 1: [FULL NAME] | Application design, Flask routes, database | [DETAILS + LINKS] |
| Student 2: [FULL NAME] | Tests, Dockerfile, Docker Hub | [DETAILS + LINKS] |
| Student 3: [FULL NAME] | Jenkins pipeline, credentials, webhook | [DETAILS + LINKS] |
| Student 4: [FULL NAME or N/A] | GitHub Actions, Azure, monitoring, report | [DETAILS + LINKS] |

## 15. Conclusion

TaskFlow demonstrates the required journey from source code to a publicly accessible Azure container application using two independent automated pipelines. The final submission must include the actual repository, image and app URLs; pipeline execution evidence; Git collaboration evidence; screenshots for all four scenarios; and accurate individual contribution records.
