"""
Question Builder
Generates quiz questions from TMDB data
"""
import logging
from typing import List, Dict, Optional
from datetime import datetime

from .tmdb_client import TMDBClient
from .utils import shuffle_options, get_random_items, is_valid_question

logger = logging.getLogger(__name__)


class QuestionBuilder:
    """Builds quiz questions from TMDB movie and TV show data"""

    def __init__(self, tmdb_client: TMDBClient):
        """
        Initialize question builder

        Args:
            tmdb_client: Initialized TMDB client
        """
        self.tmdb = tmdb_client

    def generate_all_questions(self, target_count: int = 30) -> List[Dict]:
        """
        Generate a diverse set of questions

        Args:
            target_count: Minimum number of questions to generate

        Returns:
            List of question dictionaries
        """
        logger.info(f"Starting question generation, target: {target_count}")

        # Fetch data from TMDB
        movies = self._fetch_movies()
        tv_shows = self._fetch_tv_shows()

        logger.info(f"Fetched {len(movies)} movies and {len(tv_shows)} TV shows")

        # Collect all data for distractor generation
        all_directors = []
        all_actors = []
        all_movie_years = []
        all_tv_years = []

        # Enrich movie data
        for movie in movies:
            movie_id = movie.get("id")
            if not movie_id:
                continue

            director = self.tmdb.get_movie_director(movie_id)
            cast = self.tmdb.get_movie_cast(movie_id)
            year = self.tmdb.get_movie_release_year(movie_id)

            movie["director"] = director
            movie["cast"] = cast
            movie["year"] = year

            if director:
                all_directors.append(director)
            if cast:
                all_actors.extend(cast)
            if year:
                all_movie_years.append(year)

        # Enrich TV show data
        for show in tv_shows:
            tv_id = show.get("id")
            if not tv_id:
                continue

            cast = self.tmdb.get_tv_cast(tv_id)
            year = self.tmdb.get_tv_first_air_year(tv_id)

            show["cast"] = cast
            show["year"] = year

            if cast:
                all_actors.extend(cast)
            if year:
                all_tv_years.append(year)

        logger.info(
            f"Collected {len(all_directors)} directors, {len(all_actors)} actors, "
            f"{len(all_movie_years)} movie years, {len(all_tv_years)} TV years"
        )

        # Generate questions
        questions = []

        # Movie director questions
        questions.extend(
            self._generate_movie_director_questions(movies, all_directors)
        )

        # Movie release year questions
        questions.extend(
            self._generate_movie_year_questions(movies, all_movie_years)
        )

        # Movie cast questions
        questions.extend(
            self._generate_movie_cast_questions(movies, all_actors)
        )

        # TV first air date questions
        questions.extend(
            self._generate_tv_year_questions(tv_shows, all_tv_years)
        )

        # TV cast questions
        questions.extend(
            self._generate_tv_cast_questions(tv_shows, all_actors)
        )

        # Filter valid questions
        valid_questions = [q for q in questions if is_valid_question(q)]

        logger.info(
            f"Generated {len(questions)} total questions, {len(valid_questions)} valid"
        )

        return valid_questions[:target_count] if len(valid_questions) > target_count else valid_questions

    def _fetch_movies(self) -> List[Dict]:
        """Fetch popular movies from TMDB"""
        movies = []
        # Fetch first 2 pages to get ~40 movies
        for page in range(1, 3):
            movies.extend(self.tmdb.get_popular_movies(page))
        return movies

    def _fetch_tv_shows(self) -> List[Dict]:
        """Fetch popular TV shows from TMDB"""
        tv_shows = []
        # Fetch first 2 pages to get ~40 shows
        for page in range(1, 3):
            tv_shows.extend(self.tmdb.get_popular_tv_shows(page))
        return tv_shows

    def _generate_movie_director_questions(
        self, movies: List[Dict], all_directors: List[str]
    ) -> List[Dict]:
        """Generate 'Who directed X?' questions"""
        questions = []

        for movie in movies:
            title = movie.get("title")
            director = movie.get("director")

            if not title or not director:
                continue

            # Get 3 random directors as distractors
            distractors = get_random_items(all_directors, 3, exclude=director)

            if len(distractors) < 3:
                continue

            options, correct_index = shuffle_options(director, distractors)

            questions.append({
                "question": f"Who directed '{title}'?",
                "options": options,
                "correct_index": correct_index,
                "category": "MOVIE_DIRECTOR",
                "difficulty": "easy",
                "created_at": datetime.utcnow(),
            })

        return questions

    def _generate_movie_year_questions(
        self, movies: List[Dict], all_years: List[int]
    ) -> List[Dict]:
        """Generate 'In what year was X released?' questions"""
        questions = []

        for movie in movies:
            title = movie.get("title")
            year = movie.get("year")

            if not title or not year:
                continue

            # Get 3 random years as distractors
            distractors = get_random_items(all_years, 3, exclude=year)

            if len(distractors) < 3:
                continue

            # Convert to strings for display
            options, correct_index = shuffle_options(
                str(year), [str(y) for y in distractors]
            )

            questions.append({
                "question": f"In what year was '{title}' released?",
                "options": options,
                "correct_index": correct_index,
                "category": "MOVIE_RELEASE_YEAR",
                "difficulty": "easy",
                "created_at": datetime.utcnow(),
            })

        return questions

    def _generate_movie_cast_questions(
        self, movies: List[Dict], all_actors: List[str]
    ) -> List[Dict]:
        """Generate 'Which actor starred in X?' questions"""
        questions = []

        for movie in movies:
            title = movie.get("title")
            cast = movie.get("cast", [])

            if not title or not cast:
                continue

            # Use the first cast member as the correct answer
            correct_actor = cast[0]

            # Get 3 random actors as distractors
            distractors = get_random_items(all_actors, 3, exclude=correct_actor)

            if len(distractors) < 3:
                continue

            options, correct_index = shuffle_options(correct_actor, distractors)

            questions.append({
                "question": f"Which actor starred in '{title}'?",
                "options": options,
                "correct_index": correct_index,
                "category": "MOVIE_CAST",
                "difficulty": "easy",
                "created_at": datetime.utcnow(),
            })

        return questions

    def _generate_tv_year_questions(
        self, tv_shows: List[Dict], all_years: List[int]
    ) -> List[Dict]:
        """Generate 'In what year did X first air?' questions"""
        questions = []

        for show in tv_shows:
            title = show.get("name")
            year = show.get("year")

            if not title or not year:
                continue

            # Get 3 random years as distractors
            distractors = get_random_items(all_years, 3, exclude=year)

            if len(distractors) < 3:
                continue

            # Convert to strings for display
            options, correct_index = shuffle_options(
                str(year), [str(y) for y in distractors]
            )

            questions.append({
                "question": f"In what year did the TV series '{title}' first air?",
                "options": options,
                "correct_index": correct_index,
                "category": "TV_FIRST_AIR_DATE",
                "difficulty": "easy",
                "created_at": datetime.utcnow(),
            })

        return questions

    def _generate_tv_cast_questions(
        self, tv_shows: List[Dict], all_actors: List[str]
    ) -> List[Dict]:
        """Generate 'Who played in X?' questions"""
        questions = []

        for show in tv_shows:
            title = show.get("name")
            cast = show.get("cast", [])

            if not title or not cast:
                continue

            # Use the first cast member as the correct answer
            correct_actor = cast[0]

            # Get 3 random actors as distractors
            distractors = get_random_items(all_actors, 3, exclude=correct_actor)

            if len(distractors) < 3:
                continue

            options, correct_index = shuffle_options(correct_actor, distractors)

            questions.append({
                "question": f"Who played in the TV show '{title}'?",
                "options": options,
                "correct_index": correct_index,
                "category": "TV_CAST",
                "difficulty": "easy",
                "created_at": datetime.utcnow(),
            })

        return questions
