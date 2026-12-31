pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds() }
  environment {
    DOCKERHUB_USERNAME = credentials('dockerhub-username')
    IMAGE_NAME = "${DOCKERHUB_USERNAME}/taskflow"
    IMAGE_TAG = "${BUILD_NUMBER}"
    AZURE_RESOURCE_GROUP = credentials('azure-resource-group')
    AZURE_WEBAPP_NAME = credentials('azure-webapp-name')
  }
  stages {
    stage('Source Code Checkout') {
      steps { checkout scm }
    }
    stage('Dependency Installation') {
      steps { sh 'python3 -m venv .venv && . .venv/bin/activate && pip install --upgrade pip && pip install -r requirements-dev.txt' }
    }
    stage('Build') {
      steps { sh '. .venv/bin/activate && python -m compileall -q app run.py && test -f Dockerfile' }
    }
    stage('Testing') {
      steps { sh '. .venv/bin/activate && PYTHONPATH=. pytest -q --junitxml=junit.xml' }
    }
    stage('Docker Build') {
      steps { sh 'docker build -t "$IMAGE_NAME:$IMAGE_TAG" -t "$IMAGE_NAME:latest" .' }
    }
    stage('Image Publishing') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh 'echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin && docker push "$IMAGE_NAME:$IMAGE_TAG" && docker push "$IMAGE_NAME:latest" && docker logout'
        }
      }
    }
    stage('Deployment') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'azure-sp', usernameVariable: 'AZURE_CLIENT_ID', passwordVariable: 'AZURE_CLIENT_SECRET')]) {
          withCredentials([string(credentialsId: 'azure-tenant-id', variable: 'AZURE_TENANT_ID'), string(credentialsId: 'azure-subscription-id', variable: 'AZURE_SUBSCRIPTION_ID'), string(credentialsId: 'dockerhub-username', variable: 'DOCKERHUB_USER'), string(credentialsId: 'dockerhub-token', variable: 'DOCKERHUB_TOKEN')]) {
            sh '''
              docker run --rm \
                -e AZURE_CLIENT_ID -e AZURE_CLIENT_SECRET -e AZURE_TENANT_ID -e AZURE_SUBSCRIPTION_ID \
                -e AZURE_RESOURCE_GROUP -e AZURE_WEBAPP_NAME -e IMAGE_NAME -e IMAGE_TAG \
                -e DOCKERHUB_USER -e DOCKERHUB_TOKEN \
                mcr.microsoft.com/azure-cli:latest sh -c '
                  az login --service-principal -u "$AZURE_CLIENT_ID" -p "$AZURE_CLIENT_SECRET" --tenant "$AZURE_TENANT_ID" >/dev/null &&
                  az account set --subscription "$AZURE_SUBSCRIPTION_ID" &&
                  az webapp config container set --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" --container-image-name "$IMAGE_NAME:$IMAGE_TAG" --container-registry-url https://index.docker.io --container-registry-user "$DOCKERHUB_USER" --container-registry-password "$DOCKERHUB_TOKEN" &&
                  az webapp restart --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME"
                '
            '''
          }
        }
      }
    }
    stage('Verification') {
      steps {
        sh '''
          URL="https://${AZURE_WEBAPP_NAME}.azurewebsites.net/health"
          for i in $(seq 1 24); do
            if curl --fail --silent --show-error "$URL"; then exit 0; fi
            sleep 10
          done
          echo "Health check failed: $URL"; exit 1
        '''
      }
    }
  }
  post { always { junit allowEmptyResults: true, testResults: 'junit.xml'; cleanWs() } }
}
