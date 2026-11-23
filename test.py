
import pytest
from bs4 import BeautifulSoup

from scrapers import parse_page, parse_deals


def test_parse_page():
    html = "<html><body><h1>Тест</h1></body></html>"
    soup = parse_page(html)

    assert isinstance(soup, BeautifulSoup)
    assert soup.h1.text == "Тест"


def test_parse_page_empty():
    with pytest.raises(ValueError):
        parse_page("")


def test_parse_page_none():
    with pytest.raises(ValueError):
        parse_page(None)


def test_parse_page_invalid_type():
    with pytest.raises(ValueError):
        parse_page(123)


def test_parse_one_product():
    html = """
    <div class="product">
        <div class="product-title">Навушники</div>
        <div class="price">1500 грн</div>
        <div class="old-price">2000 грн</div>
    </div>
    """

    deals = parse_deals(html)

    assert len(deals) == 1
    assert deals[0]["name"] == "Навушники"
    assert deals[0]["price"] == 1500.0


def test_parse_multiple_products():
    html = """
    <div class="product">
        <div class="product-title">Телефон</div>
        <div class="price">10000 грн</div>
    </div>
    <div class="product">
        <div class="product-title">Ноутбук</div>
        <div class="price">20000 грн</div>
    </div>
    """

    deals = parse_deals(html)

    assert len(deals) == 2


def test_product_without_name():
    html = """
    <div class="product">
        <div class="price">1500 грн</div>
    </div>
    """

    deals = parse_deals(html)

    assert deals == []


def test_product_without_price():
    html = """
    <div class="product">
        <div class="product-title">Навушники</div>
    </div>
    """

    deals = parse_deals(html)

    assert deals == []


def test_product_without_old_price():
    html = """
    <div class="product">
        <div class="product-title">Телефон</div>
        <div class="price">5000 грн</div>
    </div>
    """

    deals = parse_deals(html)

    assert deals[0]["old_price"] is None


def test_parse_decimal_price():
    html = """
    <div class="product">
        <div class="product-title">Телефон</div>
        <div class="price">1 299,50 грн</div>
    </div>
    """

    deals = parse_deals(html)

    assert deals[0]["price"] == 1299.50


def test_invalid_price():
    html = """
    <div class="product">
        <div class="product-title">Телефон</div>
        <div class="price">невідома ціна</div>
    </div>
    """

    deals = parse_deals(html)

    assert deals == []


def test_invalid_old_price():
    html = """
    <div class="product">
        <div class="product-title">Телефон</div>
        <div class="price">5000 грн</div>
        <div class="old-price">невідома ціна</div>
    </div>
    """

    deals = parse_deals(html)

    assert deals == []
