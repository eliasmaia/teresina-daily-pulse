from concurrent.futures import ThreadPoolExecutor
import re
from bs4 import BeautifulSoup
from curl_cffi import requests

PAGE_TIMEOUT = 15
ARTICLE_TIMEOUT = 10
MAX_WORKERS = 5
MIN_PARAGRAPH_LENGTH = 45
MAX_PARAGRAPHS = 4
MAX_SUMMARY_LENGTH = 900
MIN_TITLE_LENGTH = 25
NEWS_PER_SOURCE = 8

IGNORED_PREFIXES = (
    "foto:",
    "crédito:",
    "leia também",
    "sigam",
    "veja também",
    "assista",
)

CV_URL_PATTERN = re.compile(r"cidadeverde\.com/(?:ultimas|noticias|economia|esportes|cidades|politica)/\d+/")
G1_URL_PATTERN = re.compile(r"g1\.globo\.com/pi/piaui/noticia/\d{4}/\d{2}/\d{2}/")
CLUBE_NEWS_URL_PATTERN = re.compile(r"(?:portalclubenews|clubenews)\.(?:com|com\.br)/[^\"'?\s#]+/\d+/")


def _normalize_url(href: str, base_url: str) -> str:
    href = href.strip()
    if not href or href.startswith(("#", "javascript:", "mailto:")):
        return ""
    if href.startswith("//"):
        return f"https:{href}"
    if href.startswith("/"):
        return f"{base_url.rstrip('/')}{href}"
    return href


def _fetch_article_body(url: str) -> str:
    """Acessa a página da matéria e extrai os primeiros parágrafos com o contexto completo."""
    try:
        resp = requests.get(url, impersonate="chrome", timeout=ARTICLE_TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        content_div = (
            soup.find("div", class_="texto-noticia")       # Cidade Verde
            or soup.find("div", class_="mc-article-body")  # G1 Piauí
            or soup.find("div", class_="entry-content")    # Portal Clube News
            or soup.find("article")
            or soup.body
        )
        if not content_div:
            return ""

        paragraphs = []
        for p in content_div.find_all("p"):
            text = p.get_text(" ", strip=True)
            if len(text) > MIN_PARAGRAPH_LENGTH and not text.lower().startswith(IGNORED_PREFIXES):
                paragraphs.append(text)
            if len(paragraphs) >= MAX_PARAGRAPHS:
                break

        return " ".join(paragraphs)[:MAX_SUMMARY_LENGTH]
    except Exception as exc:
        print(f"   [Aviso] Falha ao ler corpo de {url}: {exc}")
        return ""


def _enrich_candidates(candidates: list[dict[str, str]], source_name: str) -> list[dict[str, str]]:
    if not candidates:
        return []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        bodies = list(executor.map(lambda candidate: _fetch_article_body(candidate["link"]), candidates))

    return [
        {
            "source": source_name,
            "title": item["title"],
            "link": item["link"],
            "summary": body if body else item.get("headline_summary", ""),
        }
        for item, body in zip(candidates, bodies)
    ]


def _scrape_by_pattern(source_name: str, page_url: str, base_url: str, pattern: re.Pattern[str], limit: int) -> list[dict[str, str]]:
    try:
        resp = requests.get(page_url, impersonate="chrome", timeout=PAGE_TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        candidates, seen = [], set()
        for a_tag in soup.find_all("a", href=True):
            link = _normalize_url(a_tag["href"], base_url)
            title = a_tag.get_text(" ", strip=True)

            if link and link not in seen and len(title) >= MIN_TITLE_LENGTH and pattern.search(link):
                seen.add(link)
                candidates.append({"title": title, "link": link, "headline_summary": ""})
                if len(candidates) >= limit:
                    break

        return _enrich_candidates(candidates, source_name)
    except Exception as exc:
        print(f"   [Aviso] {source_name} indisponível ({exc}); seguindo com os demais portais.")
        return []

def _build_raw_item(a_tag, base_url: str) -> dict[str, str]:
    return {
        "title": a_tag.get_text(" ", strip=True),
        "link": _normalize_url(a_tag["href"], base_url),
        "headline_summary": a_tag.get("title", "").strip(),
    }

def get_cidade_verde_news(limit: int = NEWS_PER_SOURCE) -> list[dict[str, str]]:
    page_url = "https://cidadeverde.com/"
    try:
        resp = requests.get(page_url, impersonate="chrome", timeout=PAGE_TIMEOUT)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        raw_items: list[dict[str, str]] = []

        for h2 in soup.find_all("h2", class_="manchete"):
            if a_tag := h2.find("a", href=True):
                raw_items.append(_build_raw_item(a_tag, page_url))

        for li in soup.find_all("li"):
            caption = li.find("div", class_="caption")
            if caption and (a_tag := caption.find("a", href=True)):
                raw_items.append(_build_raw_item(a_tag, page_url))

        for a_tag in soup.find_all("a", href=True):
            item = _build_raw_item(a_tag, page_url)
            if CV_URL_PATTERN.search(item["link"]) and len(item["title"]) >= MIN_TITLE_LENGTH:
                raw_items.append(item)

        candidates, seen = [], set()
        for item in raw_items:
            link = item["link"]
            if link and link not in seen and len(item["title"]) >= MIN_TITLE_LENGTH and CV_URL_PATTERN.search(link):
                seen.add(link)
                candidates.append(item)
                if len(candidates) >= limit:
                    break

        return _enrich_candidates(candidates, "Cidade Verde")
    except Exception as exc:
        print(f"   [Erro] Cidade Verde: {exc}")
        return []


def get_g1_piaui_news(limit: int = NEWS_PER_SOURCE) -> list[dict[str, str]]:
    return _scrape_by_pattern(
        source_name="G1 Piauí", 
        page_url="https://g1.globo.com/pi/piaui/", 
        base_url="https://g1.globo.com", 
        pattern=G1_URL_PATTERN, 
        limit=limit
    )


def get_clube_news(limit: int = NEWS_PER_SOURCE) -> list[dict[str, str]]:
    return _scrape_by_pattern(
        source_name="Portal Clube News", 
        page_url="https://www.portalclubenews.com/", 
        base_url="https://www.portalclubenews.com", 
        pattern=CLUBE_NEWS_URL_PATTERN, 
        limit=limit
    )


def get_all_teresina_news() -> list[dict[str, str]]:
    """Coleta notícias de Cidade Verde, G1 Piauí e Portal Clube News."""
    print("   -> Coletando Cidade Verde...")
    cv = get_cidade_verde_news(limit=NEWS_PER_SOURCE)
    print("   -> Coletando G1 Piauí...")
    g1 = get_g1_piaui_news(limit=NEWS_PER_SOURCE)
    print("   -> Coletando Portal Clube News...")
    clube = get_clube_news(limit=NEWS_PER_SOURCE)
    return cv + g1 + clube