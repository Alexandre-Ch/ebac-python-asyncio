import unittest

from async_scraper import (
    Movie,
    extract_movie_links,
    parse_movie_details,
    summarize_movies,
)


class AsyncScraperTests(unittest.TestCase):
    def test_extract_movie_links_resolves_catalog_paths(self):
        page_html = """
        <section data-testid="movies-list">
          <article data-testid="movie-item">
            <a data-testid="movie-link" href="/movie-catalog/movies/1/">Filme</a>
          </article>
        </section>
        """

        self.assertEqual(
            extract_movie_links(page_html),
            ["https://havokkmorands.github.io/movie-catalog/movies/1/"],
        )

    def test_parse_movie_details_extracts_all_fields(self):
        page_html = """
        <section data-testid="movie-detail">
          <h1 data-testid="movie-title">Filme: Uma história</h1>
          <p data-testid="movie-release"><strong>Lançamento:</strong> 2024</p>
          <p data-testid="movie-rating"><strong>Nota:</strong> 8.7</p>
          <p data-testid="movie-synopsis"><strong>Sinopse:</strong> Uma história.</p>
        </section>
        """

        self.assertEqual(
            parse_movie_details(page_html),
            Movie("Filme: Uma história", 2024, 8.7, "Uma história."),
        )

    def test_summarize_movies_calculates_average_and_highest_rating(self):
        movies = [
            Movie("Filme A", 2020, 7.0, "Sinopse A"),
            Movie("Filme B", 2021, 9.0, "Sinopse B"),
        ]

        self.assertEqual(summarize_movies(movies), (8.0, movies[1]))

    def test_summarize_movies_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            summarize_movies([])


if __name__ == "__main__":
    unittest.main()
