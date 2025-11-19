# Quick Start Guide

Get your Movie/TV Quiz Generator up and running in 5 minutes!

## Prerequisites

1. Google Cloud account with billing enabled
2. TMDB API key (get it from https://www.themoviedb.org/settings/api)
3. gcloud CLI installed (https://cloud.google.com/sdk/docs/install)

## Step-by-Step Setup

### 1. Get Your TMDB API Key

```bash
# Visit: https://www.themoviedb.org/signup
# Then go to: Settings > API > Request API Key
# Copy your API key (v3 auth)
```

### 2. Configure Google Cloud

```bash
# Login to Google Cloud
gcloud auth login

# Set your project
export PROJECT_ID="your-project-id-here"
gcloud config set project $PROJECT_ID

# Enable billing (required for Cloud Functions)
# Visit: https://console.cloud.google.com/billing
```

### 3. Initialize Firestore

```bash
# Create Firestore database
gcloud firestore databases create --location=us-central1
```

### 4. Deploy the Function

```bash
# Option A: Use the deployment script (recommended)
export TMDB_API_KEY="your-tmdb-api-key-here"
./deploy.sh

# Option B: Manual deployment
gcloud functions deploy generate-quiz-questions \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=generate_quiz_questions \
  --trigger-http \
  --allow-unauthenticated \
  --set-env-vars TMDB_API_KEY="your-key",GCP_PROJECT="$PROJECT_ID" \
  --timeout=540s \
  --memory=512MB
```

### 5. Test the Function

```bash
# Get the function URL
FUNCTION_URL=$(gcloud functions describe generate-quiz-questions \
  --region=us-central1 \
  --gen2 \
  --format="value(serviceConfig.uri)")

# Trigger the function
curl "$FUNCTION_URL"

# You should see: "Successfully generated X questions, saved Y new questions..."
```

### 6. Set Up Daily Scheduler (Optional)

```bash
# Option A: Use the setup script
./setup_scheduler.sh

# Option B: Manual setup (see README.md)
```

### 7. Verify Data in Firestore

```bash
# Visit Firestore Console
# https://console.cloud.google.com/firestore

# Or query via Python
python -c "
from google.cloud import firestore
db = firestore.Client(project='$PROJECT_ID')
count = sum(1 for _ in db.collection('movie_quiz_questions').stream())
print(f'Total questions: {count}')
"
```

## Local Testing (Before Deployment)

```bash
# Install dependencies
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export TMDB_API_KEY="your-key"
export GCP_PROJECT="your-project-id"
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"

# Run local test
python local_test.py

# Or use Functions Framework
functions-framework --target=generate_quiz_questions --debug
# Then visit: http://localhost:8080
```

## Troubleshooting

### "Permission denied" errors
```bash
# Ensure you have the right permissions
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="user:your-email@gmail.com" \
  --role="roles/cloudfunctions.developer"
```

### "TMDB API key invalid"
```bash
# Test your API key
curl "https://api.themoviedb.org/3/movie/popular?api_key=YOUR_KEY"
# Should return JSON with popular movies
```

### "Firestore permission denied"
```bash
# Grant Firestore access to Cloud Function
FUNCTION_SA=$(gcloud functions describe generate-quiz-questions \
  --region=us-central1 \
  --gen2 \
  --format="value(serviceConfig.serviceAccountEmail)")

gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$FUNCTION_SA" \
  --role="roles/datastore.user"
```

## What's Next?

- **View logs**: `gcloud functions logs read generate-quiz-questions --gen2 --region=us-central1 --limit=50`
- **Update function**: Modify code and run `./deploy.sh` again
- **Monitor costs**: Visit https://console.cloud.google.com/billing
- **Read full docs**: See [README.md](README.md) for detailed information

## Common Commands

```bash
# Trigger function manually
curl "$FUNCTION_URL"

# With custom count
curl "$FUNCTION_URL?count=50"

# View logs
gcloud functions logs read generate-quiz-questions --gen2 --region=us-central1

# Trigger scheduler manually
gcloud scheduler jobs run generate-quiz-daily --location=us-central1

# Delete everything
gcloud functions delete generate-quiz-questions --region=us-central1 --gen2
gcloud scheduler jobs delete generate-quiz-daily --location=us-central1
```

## Cost Estimate

**Expected monthly cost**: $0 (within free tier)

- Cloud Functions: First 2M invocations free
- Firestore: First 50K reads, 20K writes free/day
- Cloud Scheduler: First 3 jobs free

Daily runs (~30 questions/day) stay well within all free tiers!

## Support

For issues, check:
- [README.md](README.md) - Full documentation
- [TMDB API Docs](https://developer.themoviedb.org/reference/intro/getting-started)
- [Cloud Functions Docs](https://cloud.google.com/functions/docs)
