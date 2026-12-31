#!/usr/bin/env bash
set -Eeuo pipefail

# Idempotent Azure setup. Set these before running; no credentials are stored here.
: "${AZURE_SUBSCRIPTION_ID:?Set AZURE_SUBSCRIPTION_ID}"
: "${AZURE_RESOURCE_GROUP:?Set AZURE_RESOURCE_GROUP}"
: "${AZURE_LOCATION:?Set AZURE_LOCATION, e.g. centralindia}"
: "${AZURE_WEBAPP_NAME:?Set globally unique AZURE_WEBAPP_NAME}"
: "${DOCKERHUB_USERNAME:?Set DOCKERHUB_USERNAME}"
: "${DOCKERHUB_TOKEN:?Set DOCKERHUB_TOKEN}"
PLAN_NAME="${AZURE_PLAN_NAME:-taskflow-linux-plan}"
SKU="${AZURE_PLAN_SKU:-F1}"
IMAGE="${DOCKERHUB_USERNAME}/taskflow:latest"

command -v az >/dev/null || { echo 'Azure CLI is required: https://learn.microsoft.com/cli/azure/install-azure-cli'; exit 1; }
az account set --subscription "$AZURE_SUBSCRIPTION_ID"
SUB=$(az account show --query id -o tsv)
echo "Using subscription: $SUB"

if ! az group exists --name "$AZURE_RESOURCE_GROUP" | grep -q true; then
  az group create --name "$AZURE_RESOURCE_GROUP" --location "$AZURE_LOCATION" --output none
fi
if ! az appservice plan show --resource-group "$AZURE_RESOURCE_GROUP" --name "$PLAN_NAME" >/dev/null 2>&1; then
  az appservice plan create --name "$PLAN_NAME" --resource-group "$AZURE_RESOURCE_GROUP" --location "$AZURE_LOCATION" --is-linux --sku "$SKU" --output none
fi
if ! az webapp show --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" >/dev/null 2>&1; then
  az webapp create --resource-group "$AZURE_RESOURCE_GROUP" --plan "$PLAN_NAME" --name "$AZURE_WEBAPP_NAME" --container-image-name "$IMAGE" --output none
fi
az webapp config appsettings set --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" --settings WEBSITES_PORT=5000 PORT=5000 WEBSITES_CONTAINER_START_TIME_LIMIT=600 DATABASE_PATH=/app/instance/taskflow.sqlite --output none
az webapp config container set --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" \
  --container-image-name "$IMAGE" --container-registry-url https://index.docker.io \
  --container-registry-user "$DOCKERHUB_USERNAME" --container-registry-password "$DOCKERHUB_TOKEN" --output none
if [[ "$SKU" != "F1" ]]; then
  az webapp config set --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" --always-on true --output none
fi
az webapp config set --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" --http20-enabled true --output none
az webapp log config --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME" --application-logging filesystem --level information --docker-container-logging filesystem --output none || true
az webapp restart --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_WEBAPP_NAME"
echo "App URL: https://${AZURE_WEBAPP_NAME}.azurewebsites.net"
echo "Health URL: https://${AZURE_WEBAPP_NAME}.azurewebsites.net/health"
echo 'Note: confirm the selected SKU and region are available in your Azure for Students subscription before incurring charges. F1 is a limited Linux tier; B1 is the default.'
