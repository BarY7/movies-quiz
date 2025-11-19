#!/usr/bin/env python3
"""
Local Testing Script
Run this to test the quiz generator locally before deploying
"""
import os
import sys
from datetime import datetime

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generator import TMDBClient, QuestionBuilder


def main():
    """Test the quiz generator locally"""
    print("=" * 60)
    print("Movie/TV Quiz Generator - Local Test")
    print("=" * 60)
    print()

    # Check environment variables
    tmdb_api_key = os.environ.get("TMDB_API_KEY")
    if not tmdb_api_key:
        print("ERROR: TMDB_API_KEY environment variable not set")
        print()
        print("Please set it with:")
        print('  export TMDB_API_KEY="your-api-key-here"')
        print()
        print("Get your API key from:")
        print("  https://www.themoviedb.org/settings/api")
        return 1

    print(f"✓ TMDB API Key: {tmdb_api_key[:10]}...")
    print()

    # Initialize clients
    print("Initializing TMDB client...")
    tmdb_client = TMDBClient(api_key=tmdb_api_key)

    print("Initializing question builder...")
    question_builder = QuestionBuilder(tmdb_client)
    print()

    # Generate questions
    print("Generating questions (this may take 30-60 seconds)...")
    print()

    try:
        questions = question_builder.generate_all_questions(target_count=10)
    except Exception as e:
        print(f"ERROR: Failed to generate questions: {e}")
        return 1

    # Display results
    print(f"\n{'=' * 60}")
    print(f"Generated {len(questions)} questions")
    print(f"{'=' * 60}\n")

    # Show sample questions
    for i, question in enumerate(questions[:5], 1):
        print(f"Question {i}:")
        print(f"  Category: {question['category']}")
        print(f"  Q: {question['question']}")
        print(f"  Options:")
        for j, option in enumerate(question['options']):
            marker = "✓" if j == question['correct_index'] else " "
            print(f"    [{marker}] {j+1}. {option}")
        print()

    if len(questions) > 5:
        print(f"... and {len(questions) - 5} more questions")
        print()

    # Category breakdown
    print("Category Breakdown:")
    categories = {}
    for q in questions:
        cat = q['category']
        categories[cat] = categories.get(cat, 0) + 1

    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")
    print()

    print("=" * 60)
    print("✓ Test completed successfully!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Review the questions above")
    print("  2. If everything looks good, deploy to Google Cloud")
    print("  3. See README.md for deployment instructions")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
