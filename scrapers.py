
import logging
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


def parse_page(html):
    if not html or not isinstance(html, str):
        raise ValueError("HTML-код сторінки не може бути порожнім")

    return BeautifulSoup(html, "html.parser")


def parse_deals(html):
    soup = parse_page(html)
    deals = []

    products = soup.select(".product")

    for product in products:
        try:
            name_element = product.select_one(".product-title")
            price_element = product.select_one(".price")
            old_price_element = product.select_one(".old-price")

            if not name_element or not price_element:
                logger.warning("Пропущено товар без назви або ціни")
                continue

            name = name_element.get_text(strip=True)
            price_text = price_element.get_text(strip=True)
            old_price_text = (
                old_price_element.get_text(strip=True)
                if old_price_element else None
            )

            price = float(
                price_text.replace("₴", "")
                .replace("грн", "")
                .replace(" ", "")
                .replace(",", ".")
            )

            old_price = None
            if old_price_text:
                old_price = float(
                    old_price_text.replace("₴", "")
                    .replace("грн", "")
                    .replace(" ", "")
                    .replace(",", ".")
                )

            deal = {
                "name": name,
                "price": price,
                "old_price": old_price
            }

            deals.append(deal)

        except (ValueError, TypeError) as error:
            logger.warning("Не вдалося обробити товар: %s", error)

    logger.info("Знайдено товарів: %d", len(deals))
    return deals


def scrape_page(url):
    try:
        response = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()

        logger.info("Сторінку успішно завантажено: %s", url)
        return response.text

    except requests.RequestException as error:
        logger.error("Помилка завантаження %s: %s", url, error)
        return None


def scrape_deals(url):
    html = scrape_page(url)

    if html is None:
        return []

    return parse_deals(html)
