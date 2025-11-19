"""
Movie/TV Quiz Generator - Google Cloud Function
Entry point for scheduled question generation
"""
import logging
import os
from typing import Any
import functions_framework
from flask import Request

from generator import TMDBClient, QuestionBuilder
from firestore_client import FirestoreClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@functions_framework.http
def generate_quiz_questions(request: Request) -> tuple[str, int]:
    """
    HTTP Cloud Function entry point
    Generates movie/TV quiz questions and saves to Firestore

    Args:
        request: Flask request object

    Returns:
        Tuple of (response_message, status_code)
    """
    logger.info("Starting quiz question generation")

    try:
        # Validate environment variables
        tmdb_api_key = os.environ.get("TMDB_API_KEY")
        gcp_project = os.environ.get("GCP_PROJECT")

        if not tmdb_api_key:
            logger.error("TMDB_API_KEY environment variable not set")
            return "Missing TMDB_API_KEY", 500

        if not gcp_project:
            logger.error("GCP_PROJECT environment variable not set")
            return "Missing GCP_PROJECT", 500

        # Get target count from request or use default
        target_count = 30
        if request.args:
            target_count = int(request.args.get("count", 30))

        logger.info(f"Target question count: {target_count}")

        # Initialize clients
        tmdb_client = TMDBClient(api_key=tmdb_api_key)
        firestore_client = FirestoreClient(project_id=gcp_project)
        question_builder = QuestionBuilder(tmdb_client)

        # Generate questions
        logger.info("Generating questions from TMDB data")
        questions = question_builder.generate_all_questions(target_count=target_count)

        if not questions:
            logger.warning("No questions were generated")
            return "No questions generated", 200

        logger.info(f"Generated {len(questions)} questions")

        # Save to Firestore
        logger.info("Saving questions to Firestore")
        saved_count = firestore_client.save_questions(questions)

        # Get total count
        total_count = firestore_client.get_questions_count()

        # Build response
        response = {
            "status": "success",
            "questions_generated": len(questions),
            "questions_saved": saved_count,
            "total_questions_in_db": total_count,
        }

        logger.info(f"Question generation complete: {response}")

        return (
            f"Successfully generated {len(questions)} questions, "
            f"saved {saved_count} new questions. "
            f"Total questions in database: {total_count}",
            200
        )

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return f"Configuration error: {str(e)}", 500

    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return f"Error generating questions: {str(e)}", 500


# For local testing
if __name__ == "__main__":
    """
    Local testing entry point
    Run with: python main.py
    """
    print("Running local test...")

    # Create a mock request object
    class MockRequest:
        args = {}

    result, status = generate_quiz_questions(MockRequest())
    print(f"\nResult ({status}): {result}")
