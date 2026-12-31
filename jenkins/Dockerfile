FROM jenkins/jenkins:lts-jdk21

USER root

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-venv python3-pip curl docker.io docker-cli ca-certificates \
    && rm -rf /var/lib/apt/lists/*

USER jenkinsgit add jenkins/Dockerfile
git commit -m "Install Docker CLI in Jenkins image"
git push origin main