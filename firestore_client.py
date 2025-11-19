"""
Firestore Client
Handles all Firestore database operations
"""
import os
import logging
from typing import List, Dict, Optional
from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter

logger = logging.getLogger(__name__)


class FirestoreClient:
    """Client for managing quiz questions in Firestore"""

    COLLECTION_NAME = "movie_quiz_questions"

    def __init__(self, project_id: Optional[str] = None):
        """
        Initialize Firestore client

        Args:
            project_id: GCP project ID (defaults to GCP_PROJECT env var)
        """
        self.project_id = project_id or os.environ.get("GCP_PROJECT")
        if not self.project_id:
            raise ValueError("GCP project ID is required")

        self.db = firestore.Client(project=self.project_id)
        self.collection = self.db.collection(self.COLLECTION_NAME)

    def save_questions(self, questions: List[Dict]) -> int:
        """
        Save questions to Firestore, avoiding duplicates

        Args:
            questions: List of question dictionaries

        Returns:
            Number of new questions saved
        """
        saved_count = 0

        for question in questions:
            question_text = question.get("question")

            if not question_text:
                logger.warning("Skipping question without text")
                continue

            # Check if question already exists
            if self._question_exists(question_text):
                logger.debug(f"Question already exists: {question_text}")
                continue

            # Add to Firestore
            try:
                self.collection.add(question)
                saved_count += 1
                logger.info(f"Saved new question: {question_text}")
            except Exception as e:
                logger.error(f"Failed to save question: {e}")

        logger.info(f"Saved {saved_count} new questions out of {len(questions)}")
        return saved_count

    def _question_exists(self, question_text: str) -> bool:
        """
        Check if a question already exists in Firestore

        Args:
            question_text: The question text to check

        Returns:
            True if question exists, False otherwise
        """
        try:
            query = self.collection.where(
                filter=FieldFilter("question", "==", question_text)
            ).limit(1)

            results = list(query.stream())
            return len(results) > 0
        except Exception as e:
            logger.error(f"Error checking question existence: {e}")
            return False

    def get_questions_count(self) -> int:
        """
        Get total number of questions in database

        Returns:
            Total count of questions
        """
        try:
            # Note: This is not efficient for large collections
            # For production, consider using aggregation queries
            docs = self.collection.stream()
            return sum(1 for _ in docs)
        except Exception as e:
            logger.error(f"Error counting questions: {e}")
            return 0

    def get_questions_by_category(self, category: str, limit: int = 10) -> List[Dict]:
        """
        Retrieve questions by category

        Args:
            category: Question category
            limit: Maximum number of questions to return

        Returns:
            List of question dictionaries
        """
        try:
            query = self.collection.where(
                filter=FieldFilter("category", "==", category)
            ).limit(limit)

            questions = []
            for doc in query.stream():
                question_data = doc.to_dict()
                question_data["id"] = doc.id
                questions.append(question_data)

            return questions
        except Exception as e:
            logger.error(f"Error fetching questions by category: {e}")
            return []

    def delete_all_questions(self):
        """
        Delete all questions from the collection
        WARNING: Use with caution!
        """
        logger.warning("Deleting all questions from Firestore")

        try:
            docs = self.collection.stream()
            for doc in docs:
                doc.reference.delete()
            logger.info("All questions deleted")
        except Exception as e:
            logger.error(f"Error deleting questions: {e}")
