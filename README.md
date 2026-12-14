# 🎬 Web Scraper assíncrono (asyncio)

Este projeto demonstra como usar **asyncio** para coletar dados de várias
páginas simultaneamente e analisar os resultados.

## Objetivo

O scraper coleta título, ano de lançamento, nota e sinopse de cada filme.
Ao final, salva os dados em `movies.csv` e exibe a quantidade de filmes,
a nota média e o filme com a maior nota.

## Fonte dos dados

O catálogo fictício está hospedado em
<https://havokkmorands.github.io/movie-catalog/>. Ele fornece HTML estático,
que pode ser analisado com `BeautifulSoup`.

## Tecnologias

- Python 3.9+
- `asyncio` e `aiohttp` para requisições concorrentes
- `BeautifulSoup` (`beautifulsoup4`) para analisar HTML

## Como executar

Instale as dependências e execute:

```bash
python -m pip install -r requirements.txt
python async_scraper.py
```

O número máximo de requisições concorrentes é controlado por
`MAX_CONCURRENT_REQUESTS` em `async_scraper.py`.

## Testes

Os testes de parsing e análise não acessam a internet:

```bash
python -m unittest
```
