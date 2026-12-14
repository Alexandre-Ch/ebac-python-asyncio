import asyncio
import csv
import time
from dataclasses import dataclass
from urllib.parse import urljoin

import aiohttp
from bs4 import BeautifulSoup, Tag

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

CATALOG_URL = "https://havokkmorands.github.io/movie-catalog/"
MAX_CONCURRENT_REQUESTS = 10
REQUEST_TIMEOUT_SECONDS = 20
FIELD_LABELS = {
    "movie-release": "Lançamento:",
    "movie-rating": "Nota:",
    "movie-synopsis": "Sinopse:",
}


@dataclass(frozen=True)
class Movie:
    title: str
    release_year: int
    rating: float
    synopsis: str


def extract_movie_links(page_html: str, page_url: str = CATALOG_URL) -> list[str]:
    soup = BeautifulSoup(page_html, "html.parser")
    container = soup.find("section", attrs={"data-testid": "movies-list"})
    if container is None:
        raise ValueError("Container principal do catálogo não encontrado.")

    links = []
    for movie in container.find_all("article", attrs={"data-testid": "movie-item"}):
        link = movie.find("a", attrs={"data-testid": "movie-link"}, href=True)
        if link:
            links.append(urljoin(page_url, link["href"]))

    if not links:
        raise ValueError("Nenhum link de filme foi encontrado no catálogo.")
    return links


def _get_field_text(container: Tag, test_id: str) -> str:
    tag = container.find(attrs={"data-testid": test_id})
    if tag is None:
        raise ValueError(f"Campo obrigatório não encontrado: {test_id}")

    text = tag.get_text(" ", strip=True)
    label = FIELD_LABELS.get(test_id)
    if label and text.startswith(label):
        text = text[len(label):].strip()
    if not text:
        raise ValueError(f"Campo obrigatório vazio: {test_id}")
    return text


def parse_movie_details(page_html: str) -> Movie:
    soup = BeautifulSoup(page_html, "html.parser")
    container = soup.find("section", attrs={"data-testid": "movie-detail"})
    if container is None:
        raise ValueError("Detalhes do filme não encontrados na página.")

    title = _get_field_text(container, "movie-title")
    release_year = int(_get_field_text(container, "movie-release"))
    rating = float(_get_field_text(container, "movie-rating"))
    synopsis = _get_field_text(container, "movie-synopsis")
    return Movie(title, release_year, rating, synopsis)


def summarize_movies(movies: list[Movie]) -> tuple[float, Movie]:
    if not movies:
        raise ValueError("Não há filmes para analisar.")
    average_rating = sum(movie.rating for movie in movies) / len(movies)
    highest_rated = max(movies, key=lambda movie: movie.rating)
    return average_rating, highest_rated


def save_movies(movies: list[Movie], filename: str = "movies.csv") -> None:
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Título", "Ano de lançamento", "Nota", "Sinopse"])
        for movie in movies:
            writer.writerow(
                [movie.title, movie.release_year, movie.rating, movie.synopsis]
            )


async def fetch_html(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url) as response:
        response.raise_for_status()
        return await response.text()


async def fetch_movie(
    session: aiohttp.ClientSession,
    url: str,
    semaphore: asyncio.Semaphore,
) -> Movie:
    async with semaphore:
        page_html = await fetch_html(session, url)
    return parse_movie_details(page_html)


async def main() -> None:
    start_time = time.perf_counter()
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT_SECONDS)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async with aiohttp.ClientSession(headers=HEADERS, timeout=timeout) as session:
        catalog_html = await fetch_html(session, CATALOG_URL)
        movie_links = extract_movie_links(catalog_html, CATALOG_URL)
        print(f"Filmes encontrados: {len(movie_links)}")
        movies = await asyncio.gather(
            *(fetch_movie(session, url, semaphore) for url in movie_links)
        )

    save_movies(movies)
    average_rating, highest_rated = summarize_movies(movies)
    print(f"Filmes analisados: {len(movies)}")
    print(f"Nota média: {average_rating:.2f}")
    print(f"Maior nota: {highest_rated.title} ({highest_rated.rating:.1f})")
    print("Arquivo salvo: movies.csv")
    print(f"Tempo total: {time.perf_counter() - start_time:.2f} segundos")


if __name__ == "__main__":
    asyncio.run(main())
