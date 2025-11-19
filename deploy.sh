#!/bin/bash

# Movie/TV Quiz Generator Deployment Script
# This script helps you deploy the Cloud Function to Google Cloud Platform

set -e  # Exit on error

echo "========================================"
echo "Movie/TV Quiz Generator - Deployment"
echo "========================================"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "ERROR: gcloud CLI is not installed"
    echo "Please install it from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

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

# Get TMDB API Key
if [ -z "$TMDB_API_KEY" ]; then
    echo ""
    echo "Please enter your TMDB API Key:"
    echo "(Get it from: https://www.themoviedb.org/settings/api)"
    read -r TMDB_API_KEY
fi

if [ -z "$TMDB_API_KEY" ]; then
    echo "ERROR: TMDB API Key is required"
    exit 1
fi

echo "TMDB API Key: ${TMDB_API_KEY:0:10}..."

# Set default values
REGION=${REGION:-us-central1}
FUNCTION_NAME=${FUNCTION_NAME:-generate-quiz-questions}
RUNTIME=${RUNTIME:-python311}
MEMORY=${MEMORY:-512MB}
TIMEOUT=${TIMEOUT:-540s}

echo ""
echo "Deployment Configuration:"
echo "  Function Name: $FUNCTION_NAME"
echo "  Region: $REGION"
echo "  Runtime: $RUNTIME"
echo "  Memory: $MEMORY"
echo "  Timeout: $TIMEOUT"
echo ""

# Ask for confirmation
echo "Proceed with deployment? (y/n)"
read -r CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "Deployment cancelled"
    exit 0
fi

echo ""
echo "Step 1: Enabling required APIs..."
gcloud services enable cloudfunctions.googleapis.com \
    firestore.googleapis.com \
    cloudscheduler.googleapis.com \
    cloudbuild.googleapis.com \
    --project="$PROJECT_ID"

echo ""
echo "Step 2: Deploying Cloud Function..."
gcloud functions deploy "$FUNCTION_NAME" \
    --gen2 \
    --runtime="$RUNTIME" \
    --region="$REGION" \
    --source=. \
    --entry-point=generate_quiz_questions \
    --trigger-http \
    --allow-unauthenticated \
    --set-env-vars "TMDB_API_KEY=$TMDB_API_KEY,GCP_PROJECT=$PROJECT_ID" \
    --timeout="$TIMEOUT" \
    --memory="$MEMORY" \
    --project="$PROJECT_ID"

echo ""
echo "========================================"
echo "✓ Deployment Complete!"
echo "========================================"
echo ""

# Get function URL
FUNCTION_URL=$(gcloud functions describe "$FUNCTION_NAME" \
    --region="$REGION" \
    --gen2 \
    --format="value(serviceConfig.uri)" \
    --project="$PROJECT_ID")

echo "Function URL: $FUNCTION_URL"
echo ""
echo "Test the function with:"
echo "  curl \"$FUNCTION_URL\""
echo ""
echo "Next steps:"
echo "  1. Test the function using the URL above"
echo "  2. Set up Cloud Scheduler for daily runs (see README.md)"
echo "  3. Configure Firestore permissions if needed (see README.md)"
echo ""
