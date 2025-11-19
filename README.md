# Movie/TV Quiz Generator - Automated Cloud Function

A serverless Python application that automatically generates movie and TV quiz questions using the TMDB API and stores them in Google Cloud Firestore.

## Features

- Fetches popular movies and TV shows from TMDB API
- Generates 5 types of quiz questions:
  - Movie Director questions
  - Movie Release Year questions
  - Movie Cast questions
  - TV First Air Date questions
  - TV Cast questions
- Automatically creates 4 multiple-choice options (1 correct + 3 distractors)
- Stores questions in Firestore with duplicate prevention
- Designed to run daily via Cloud Scheduler
- Production-ready with comprehensive logging and error handling

## Project Structure

```
.
├── main.py                    # Cloud Function entry point
├── firestore_client.py        # Firestore database operations
├── generator/
│   ├── __init__.py
│   ├── tmdb_client.py         # TMDB API client
│   ├── build_questions.py     # Question generation logic
│   └── utils.py               # Helper functions
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Prerequisites

1. **Google Cloud Project**
   - Active GCP project with billing enabled
   - Cloud Functions API enabled
   - Cloud Firestore API enabled
   - Cloud Scheduler API enabled

2. **TMDB API Key**
   - Sign up at https://www.themoviedb.org/
   - Get your API key from https://www.themoviedb.org/settings/api

3. **Local Development Tools** (optional)
   - Python 3.11+
   - gcloud CLI installed and configured

## Setup Instructions

### 1. Get TMDB API Key

1. Create account at https://www.themoviedb.org/
2. Navigate to Settings → API
3. Request an API key (free for non-commercial use)
4. Copy your API key (v3 auth)

### 2. Enable Google Cloud APIs

```bash
# Set your project ID
export PROJECT_ID="your-gcp-project-id"
gcloud config set project $PROJECT_ID

# Enable required APIs
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable firestore.googleapis.com
gcloud services enable cloudscheduler.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### 3. Initialize Firestore

```bash
# Create Firestore database (if not already created)
gcloud firestore databases create --location=us-central1
```

Or via Console:
1. Go to https://console.cloud.google.com/firestore
2. Click "Create Database"
3. Choose "Native Mode"
4. Select a region (e.g., us-central1)

### 4. Deploy Cloud Function

```bash
# Deploy the function
gcloud functions deploy generate-quiz-questions \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=generate_quiz_questions \
  --trigger-http \
  --allow-unauthenticated \
  --set-env-vars TMDB_API_KEY="your-tmdb-api-key-here",GCP_PROJECT="your-gcp-project-id" \
  --timeout=540s \
  --memory=512MB
```

**Important**: Replace `your-tmdb-api-key-here` and `your-gcp-project-id` with your actual values.

**For authenticated-only access** (recommended for production):

```bash
gcloud functions deploy generate-quiz-questions \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=generate_quiz_questions \
  --trigger-http \
  --no-allow-unauthenticated \
  --set-env-vars TMDB_API_KEY="your-tmdb-api-key-here",GCP_PROJECT="your-gcp-project-id" \
  --timeout=540s \
  --memory=512MB
```

### 5. Set Up Cloud Scheduler (Daily Trigger)

```bash
# Create a service account for the scheduler
gcloud iam service-accounts create quiz-scheduler \
  --display-name="Quiz Question Scheduler"

# Grant the service account permission to invoke the function
gcloud functions add-invoker-policy-binding generate-quiz-questions \
  --region=us-central1 \
  --member="serviceAccount:quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com"

# Create the scheduler job (runs daily at 2 AM UTC)
gcloud scheduler jobs create http generate-quiz-daily \
  --location=us-central1 \
  --schedule="0 2 * * *" \
  --uri="https://us-central1-${PROJECT_ID}.cloudfunctions.net/generate-quiz-questions" \
  --http-method=GET \
  --oidc-service-account-email="quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com" \
  --oidc-token-audience="https://us-central1-${PROJECT_ID}.cloudfunctions.net/generate-quiz-questions"
```

**Schedule Options:**
- `0 2 * * *` - Daily at 2 AM UTC
- `0 */6 * * *` - Every 6 hours
- `0 0 * * 0` - Weekly on Sunday at midnight

### 6. Configure Firestore IAM Permissions

The Cloud Function needs Firestore access:

```bash
# Get the Cloud Function's service account
FUNCTION_SA=$(gcloud functions describe generate-quiz-questions \
  --region=us-central1 \
  --gen2 \
  --format="value(serviceConfig.serviceAccountEmail)")

# Grant Firestore access
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$FUNCTION_SA" \
  --role="roles/datastore.user"
```

## Testing

### Manual Trigger via HTTP

```bash
# Get the function URL
FUNCTION_URL=$(gcloud functions describe generate-quiz-questions \
  --region=us-central1 \
  --gen2 \
  --format="value(serviceConfig.uri)")

# Trigger the function
curl "$FUNCTION_URL"

# With custom question count
curl "$FUNCTION_URL?count=50"
```

### Manual Trigger via gcloud

```bash
gcloud functions call generate-quiz-questions \
  --region=us-central1 \
  --gen2
```

### Local Testing

1. Install dependencies:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Set environment variables:

```bash
export TMDB_API_KEY="your-api-key"
export GCP_PROJECT="your-project-id"
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
```

3. Run locally:

```bash
python main.py
```

Or use Functions Framework:

```bash
functions-framework --target=generate_quiz_questions --debug
```

Then trigger via:
```bash
curl http://localhost:8080
```

## Firestore Data Structure

Questions are stored in the `movie_quiz_questions` collection:

```json
{
  "question": "Who directed 'Inception'?",
  "options": [
    "Christopher Nolan",
    "Steven Spielberg",
    "Martin Scorsese",
    "Quentin Tarantino"
  ],
  "correct_index": 0,
  "category": "MOVIE_DIRECTOR",
  "difficulty": "easy",
  "created_at": "2025-01-15T10:30:00Z"
}
```

### Question Categories

- `MOVIE_DIRECTOR` - "Who directed X?"
- `MOVIE_RELEASE_YEAR` - "In what year was X released?"
- `MOVIE_CAST` - "Which actor starred in X?"
- `TV_FIRST_AIR_DATE` - "In what year did X first air?"
- `TV_CAST` - "Who played in X?"

## Monitoring and Logs

### View Logs

```bash
# View function logs
gcloud functions logs read generate-quiz-questions \
  --region=us-central1 \
  --gen2 \
  --limit=50

# View scheduler logs
gcloud scheduler jobs describe generate-quiz-daily \
  --location=us-central1
```

### View in Console

- Functions: https://console.cloud.google.com/functions
- Firestore: https://console.cloud.google.com/firestore
- Scheduler: https://console.cloud.google.com/cloudscheduler
- Logs: https://console.cloud.google.com/logs

## Query Firestore Data

### Using gcloud

```bash
# Install firestore emulator
gcloud components install cloud-firestore-emulator

# Query via Python
python -c "
from google.cloud import firestore
db = firestore.Client(project='$PROJECT_ID')
questions = db.collection('movie_quiz_questions').limit(5).stream()
for q in questions:
    print(q.to_dict())
"
```

### Using Console

1. Go to https://console.cloud.google.com/firestore
2. Navigate to `movie_quiz_questions` collection
3. Browse or query documents

## Troubleshooting

### Function Fails to Deploy

**Error**: "Permission denied"
- Ensure Cloud Functions API is enabled
- Check your IAM permissions (needs `cloudfunctions.developer` role)

**Error**: "Build failed"
- Verify `requirements.txt` is present
- Check Python syntax in all files

### Function Times Out

- Increase timeout: Add `--timeout=540s` to deploy command
- Reduce question count in the request

### No Questions Generated

- Check TMDB API key is valid
- Verify API key environment variable is set correctly
- Check function logs for TMDB API errors

### Duplicate Questions

- The system automatically checks for duplicates by question text
- If duplicates appear, they may have slightly different wording

### Firestore Permission Errors

```bash
# Grant Firestore permissions to the function's service account
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:$FUNCTION_SA" \
  --role="roles/datastore.user"
```

## Cost Estimation

**Cloud Functions:**
- First 2 million invocations free per month
- ~$0.0000004 per invocation after free tier
- Daily runs ≈ 30 invocations/month (negligible cost)

**Firestore:**
- First 50K reads, 20K writes free per day
- ~30-50 writes per function run
- Daily runs well within free tier

**Cloud Scheduler:**
- First 3 jobs free per month
- 1 job = FREE

**Estimated monthly cost**: $0 (within free tier)

## Security Best Practices

1. **Use Secret Manager for API Keys** (recommended for production):

```bash
# Store API key in Secret Manager
echo -n "your-api-key" | gcloud secrets create tmdb-api-key --data-file=-

# Grant access to function's service account
gcloud secrets add-iam-policy-binding tmdb-api-key \
  --member="serviceAccount:$FUNCTION_SA" \
  --role="roles/secretmanager.secretAccessor"

# Update function to use secret
gcloud functions deploy generate-quiz-questions \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=generate_quiz_questions \
  --trigger-http \
  --set-secrets="TMDB_API_KEY=tmdb-api-key:latest" \
  --set-env-vars GCP_PROJECT="your-project-id"
```

2. **Restrict Function Access**:
   - Use `--no-allow-unauthenticated` flag
   - Use Cloud Scheduler with OIDC authentication

3. **Enable VPC Connector** (optional):
   - For additional network isolation

## Updating the Function

```bash
# Redeploy with changes
gcloud functions deploy generate-quiz-questions \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=generate_quiz_questions \
  --trigger-http
```

## Deleting Resources

```bash
# Delete Cloud Function
gcloud functions delete generate-quiz-questions \
  --region=us-central1 \
  --gen2

# Delete Cloud Scheduler job
gcloud scheduler jobs delete generate-quiz-daily \
  --location=us-central1

# Delete service account
gcloud iam service-accounts delete quiz-scheduler@${PROJECT_ID}.iam.gserviceaccount.com
```

## License

MIT License - Free to use and modify

## Support

For issues with:
- **TMDB API**: https://www.themoviedb.org/talk
- **Google Cloud**: https://cloud.google.com/support
- **This code**: Create an issue in the repository

## API Rate Limits

**TMDB API:**
- 40 requests per 10 seconds
- This implementation stays well within limits
- Fetches ~2 pages of movies + ~2 pages of TV shows
- Plus individual detail calls (total ~50-100 requests per run)

## Future Enhancements

- Add more question categories (genres, production companies, etc.)
- Implement difficulty levels (easy, medium, hard)
- Add trivia about movie quotes or soundtracks
- Support for multiple languages
- Analytics dashboard
- Question validation and quality scoring
