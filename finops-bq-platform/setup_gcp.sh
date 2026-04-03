#!/bin/bash
# setup_gcp.sh — One-time GCP provisioning
set -euo pipefail

PROJECT="${GCP_FINOPS_PROJECT:-my-finops-project}"
ORG_ID="${GCP_ORG_ID:-887234123456}"
DATASET="${BQ_FINOPS_DATASET:-finops}"
REGION="${GCP_REGION:-us-central1}"
SA_NAME="finops-sa"
SA_EMAIL="${SA_NAME}@${PROJECT}.iam.gserviceaccount.com"

echo "▶ Setting project: $PROJECT"
gcloud config set project $PROJECT

echo "▶ Enabling APIs..."
gcloud services enable \
  bigquery.googleapis.com \
  cloudresourcemanager.googleapis.com \
  pubsub.googleapis.com \
  run.googleapis.com \
  cloudscheduler.googleapis.com \
  monitoring.googleapis.com \
  --project=$PROJECT

echo "▶ Creating service account..."
gcloud iam service-accounts create $SA_NAME \
  --display-name="FinOps Platform SA" --project=$PROJECT || true

echo "▶ Granting org-level roles..."
gcloud organizations add-iam-policy-binding $ORG_ID \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/bigquery.resourceViewer"

gcloud organizations add-iam-policy-binding $ORG_ID \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/bigquery.jobUser"

echo "▶ Granting project-level roles..."
for ROLE in roles/bigquery.dataEditor roles/pubsub.publisher roles/pubsub.subscriber; do
  gcloud projects add-iam-policy-binding $PROJECT \
    --member="serviceAccount:${SA_EMAIL}" --role=$ROLE
done

echo "▶ Creating BQ dataset..."
bq mk --dataset --location=US --project=$PROJECT $DATASET || true

echo "▶ Creating BQ tables..."
bq mk --table --project=$PROJECT \
  --time_partitioning_field=captured_at \
  --clustering_fields=project_id,user_email \
  ${DATASET}.sessions infra/schemas/sessions.json

bq mk --table --project=$PROJECT \
  --time_partitioning_field=fired_at \
  ${DATASET}.alert_log infra/schemas/alert_log.json

bq mk --table --project=$PROJECT \
  --time_partitioning_field=created_at \
  ${DATASET}.optimization_runs infra/schemas/optimization_runs.json

bq mk --table --project=$PROJECT \
  ${DATASET}.metadata_catalog infra/schemas/metadata_catalog.json

echo "▶ Creating Pub/Sub topics..."
gcloud pubsub topics create finops-sessions --project=$PROJECT || true
gcloud pubsub topics create finops-alerts   --project=$PROJECT || true
gcloud pubsub subscriptions create finops-sessions-sub \
  --topic=finops-sessions --project=$PROJECT || true

echo "▶ Downloading SA key..."
mkdir -p secrets
gcloud iam service-accounts keys create secrets/sa.json \
  --iam-account=$SA_EMAIL

echo ""
echo "✅ Done! Next steps:"
echo "   cp .env.example .env"
echo "   # Fill in GCP_ORG_ID, GCP_FINOPS_PROJECT, GEMINI_API_KEY, SLACK_WEBHOOK_URL"
echo "   pip install -r requirements.txt"
echo "   uvicorn backend.api.main:app --reload"
