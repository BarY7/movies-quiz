#!/bin/bash

# Cloud Scheduler Setup Script
# This script sets up a daily cron job to trigger the quiz generator

set -e  # Exit on error

echo "========================================"
echo "Cloud Scheduler Setup"
echo "========================================"
echo ""

# Get project ID
if [ -z "$PROJECT_ID" ]; then
    PROJECT_ID=$(gcloud config get-value project 2>/dev/null)
fi

if [ -z "$PROJECT_ID" ]; then
    echo "ERROR: No GCP project configured"
    echo "Please run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi

echo "Project ID: $PROJECT_ID"

# Set default values
REGION=${REGION:-us-central1}
FUNCTION_NAME=${FUNCTION_NAME:-generate-quiz-questions}
JOB_NAME=${JOB_NAME:-generate-quiz-daily}
SCHEDULE=${SCHEDULE:-"0 2 * * *"}  # Daily at 2 AM UTC

echo ""
echo "Scheduler Configuration:"
echo "  Job Name: $JOB_NAME"
echo "  Function: $FUNCTION_NAME"
echo "  Region: $REGION"
echo "  Schedule: $SCHEDULE (Daily at 2 AM UTC)"
echo ""

# Ask for confirmation
echo "Proceed with scheduler setup? (y/n)"
read -r CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "Setup cancelled"
    exit 0
fi

echo ""
echo "Step 1: Creating service account for scheduler..."

# Check if service account exists
if gcloud iam service-accounts describe "quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com" &>/dev/null; then
    echo "Service account already exists, skipping creation"
else
    gcloud iam service-accounts create quiz-scheduler \
        --display-name="Quiz Question Scheduler" \
        --project="$PROJECT_ID"
    echo "✓ Service account created"
fi

echo ""
echo "Step 2: Granting function invoke permissions..."
gcloud functions add-invoker-policy-binding "$FUNCTION_NAME" \
    --region="$REGION" \
    --member="serviceAccount:quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com" \
    --project="$PROJECT_ID"

echo ""
echo "Step 3: Getting function URL..."
FUNCTION_URL=$(gcloud functions describe "$FUNCTION_NAME" \
    --region="$REGION" \
    --gen2 \
    --format="value(serviceConfig.uri)" \
    --project="$PROJECT_ID")

if [ -z "$FUNCTION_URL" ]; then
    echo "ERROR: Could not get function URL. Make sure the function is deployed."
    exit 1
fi

echo "Function URL: $FUNCTION_URL"

echo ""
echo "Step 4: Creating Cloud Scheduler job..."

# Check if job exists
if gcloud scheduler jobs describe "$JOB_NAME" --location="$REGION" &>/dev/null; then
    echo "Job already exists, updating..."
    gcloud scheduler jobs update http "$JOB_NAME" \
        --location="$REGION" \
        --schedule="$SCHEDULE" \
        --uri="$FUNCTION_URL" \
        --http-method=GET \
        --oidc-service-account-email="quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com" \
        --oidc-token-audience="$FUNCTION_URL" \
        --project="$PROJECT_ID"
else
    gcloud scheduler jobs create http "$JOB_NAME" \
        --location="$REGION" \
        --schedule="$SCHEDULE" \
        --uri="$FUNCTION_URL" \
        --http-method=GET \
        --oidc-service-account-email="quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com" \
        --oidc-token-audience="$FUNCTION_URL" \
        --project="$PROJECT_ID"
fi

echo ""
echo "========================================"
echo "✓ Scheduler Setup Complete!"
echo "========================================"
echo ""
echo "Scheduler Details:"
echo "  Job Name: $JOB_NAME"
echo "  Schedule: $SCHEDULE (Daily at 2 AM UTC)"
echo "  Target: $FUNCTION_URL"
echo ""
echo "Test the scheduler job manually:"
echo "  gcloud scheduler jobs run $JOB_NAME --location=$REGION"
echo ""
echo "View scheduler jobs:"
echo "  gcloud scheduler jobs list --location=$REGION"
echo ""
echo "View job logs:"
echo "  gcloud scheduler jobs describe $JOB_NAME --location=$REGION"
echo ""
