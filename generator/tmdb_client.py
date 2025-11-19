"""
TMDB API Client
Handles all interactions with The Movie Database API
"""
import os
import logging
from typing import Dict, List, Optional
import requests

logger = logging.getLogger(__name__)


class TMDBClient:
    """Client for interacting with TMDB API"""

    BASE_URL = "https://api.themoviedb.org/3"

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize TMDB client

        Args:
            api_key: TMDB API key (defaults to TMDB_API_KEY env var)
        """
        self.api_key = api_key or os.environ.get("TMDB_API_KEY")
        if not self.api_key:
            raise ValueError("TMDB API key is required")

        self.session = requests.Session()
        self.session.params = {"api_key": self.api_key}

    def _get(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Make GET request to TMDB API

        Args:
            endpoint: API endpoint path
            params: Additional query parameters

        Returns:
            JSON response as dictionary
        """
        url = f"{self.BASE_URL}{endpoint}"
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"TMDB API request failed for {endpoint}: {e}")
            return {}

    def get_popular_movies(self, page: int = 1) -> List[Dict]:
        """
        Fetch popular movies

        Args:
            page: Page number (default 1)

        Returns:
            List of movie dictionaries
        """
        data = self._get("/movie/popular", params={"page": page})
        return data.get("results", [])

    def get_popular_tv_shows(self, page: int = 1) -> List[Dict]:
        """
        Fetch popular TV shows

        Args:
            page: Page number (default 1)

        Returns:
            List of TV show dictionaries
        """
        data = self._get("/tv/popular", params={"page": page})
        return data.get("results", [])

    def get_movie_details(self, movie_id: int) -> Dict:
        """
        Fetch detailed information about a movie

        Args:
            movie_id: TMDB movie ID

        Returns:
            Movie details dictionary
        """
        return self._get(f"/movie/{movie_id}")

    def get_tv_details(self, tv_id: int) -> Dict:
        """
        Fetch detailed information about a TV show

        Args:
            tv_id: TMDB TV show ID

        Returns:
            TV show details dictionary
        """
        return self._get(f"/tv/{tv_id}")

    def get_movie_credits(self, movie_id: int) -> Dict:
        """
        Fetch cast and crew for a movie

        Args:
            movie_id: TMDB movie ID

        Returns:
            Credits dictionary with 'cast' and 'crew' lists
        """
        return self._get(f"/movie/{movie_id}/credits")

    def get_tv_credits(self, tv_id: int) -> Dict:
        """
        Fetch cast and crew for a TV show

        Args:
            tv_id: TMDB TV show ID

        Returns:
            Credits dictionary with 'cast' and 'crew' lists
        """
        return self._get(f"/tv/{tv_id}/credits")

    def get_movie_director(self, movie_id: int) -> Optional[str]:
        """
        Get the director of a movie

        Args:
            movie_id: TMDB movie ID

        Returns:
            Director name or None if not found
        """
        credits = self.get_movie_credits(movie_id)
        crew = credits.get("crew", [])

        for person in crew:
            if person.get("job") == "Director":
                return person.get("name")

        return None

    def get_movie_cast(self, movie_id: int, limit: int = 5) -> List[str]:
        """
        Get top cast members for a movie

        Args:
            movie_id: TMDB movie ID
            limit: Maximum number of cast members to return

        Returns:
            List of actor names
        """
        credits = self.get_movie_credits(movie_id)
        cast = credits.get("cast", [])

        return [person.get("name") for person in cast[:limit] if person.get("name")]

    def get_tv_cast(self, tv_id: int, limit: int = 5) -> List[str]:
        """
        Get top cast members for a TV show

        Args:
            tv_id: TMDB TV show ID
            limit: Maximum number of cast members to return

        Returns:
            List of actor names
        """
        credits = self.get_tv_credits(tv_id)
        cast = credits.get("cast", [])

        return [person.get("name") for person in cast[:limit] if person.get("name")]

    def get_movie_release_year(self, movie_id: int) -> Optional[int]:
        """
        Get the release year of a movie

        Args:
            movie_id: TMDB movie ID

        Returns:
            Release year or None if not found
        """
        details = self.get_movie_details(movie_id)
        release_date = details.get("release_date")

        if release_date and len(release_date) >= 4:
            try:
                return int(release_date[:4])
            except ValueError:
                return None

        return None

    def get_tv_first_air_year(self, tv_id: int) -> Optional[int]:
        """
        Get the first air year of a TV show

        Args:
            tv_id: TMDB TV show ID

        Returns:
            First air year or None if not found
        """
        details = self.get_tv_details(tv_id)
        first_air_date = details.get("first_air_date")

        if first_air_date and len(first_air_date) >= 4:
            try:
                return int(first_air_date[:4])
            except ValueError:
                return None

        return None
