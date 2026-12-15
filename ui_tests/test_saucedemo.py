"""Playwright UI tests against Sauce Demo (https://www.saucedemo.com),
a public practice shop. The demo credentials below are published on its
login page for exactly this purpose.

Uses the `page` fixture from pytest-playwright.
"""
import pytest
from playwright.sync_api import Page, expect

BASE_URL = "https://www.saucedemo.com"
VALID_USER = "standard_user"
LOCKED_USER = "locked_out_user"
PASSWORD = "secret_sauce"

pytestmark = pytest.mark.ui


def login(page: Page, username: str, password: str) -> None:
    page.goto(BASE_URL)
    page.locator('[data-test="username"]').fill(username)
    page.locator('[data-test="password"]').fill(password)
    page.locator('[data-test="login-button"]').click()


def test_valid_login_shows_inventory(page: Page):
    login(page, VALID_USER, PASSWORD)
    expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    expect(page.locator(".inventory_item")).to_have_count(6)


def test_locked_out_user_sees_error(page: Page):
    login(page, LOCKED_USER, PASSWORD)
    expect(page.locator('[data-test="error"]')).to_contain_text("locked out")


def test_wrong_password_sees_error(page: Page):
    login(page, VALID_USER, "not-the-password")
    expect(page.locator('[data-test="error"]')).to_contain_text(
        "Username and password do not match"
    )


def test_empty_username_is_rejected(page: Page):
    login(page, "", PASSWORD)
    expect(page.locator('[data-test="error"]')).to_contain_text("Username is required")


def test_add_to_cart_updates_badge(page: Page):
    login(page, VALID_USER, PASSWORD)
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")


def test_sort_by_price_low_to_high(page: Page):
    login(page, VALID_USER, PASSWORD)
    page.locator('[data-test="product-sort-container"]').select_option("lohi")
    prices = [
        float(text.replace("$", ""))
        for text in page.locator(".inventory_item_price").all_inner_texts()
    ]
    assert prices == sorted(prices)


def test_checkout_happy_path(page: Page):
    login(page, VALID_USER, PASSWORD)
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    page.locator('[data-test="shopping-cart-link"]').click()
    page.locator('[data-test="checkout"]').click()
    page.locator('[data-test="firstName"]').fill("Test")
    page.locator('[data-test="lastName"]').fill("User")
    page.locator('[data-test="postalCode"]').fill("110001")
    page.locator('[data-test="continue"]').click()
    page.locator('[data-test="finish"]').click()
    expect(page.locator('[data-test="complete-header"]')).to_have_text(
        "Thank you for your order!"
    )


def test_checkout_requires_first_name(page: Page):
    login(page, VALID_USER, PASSWORD)
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    page.locator('[data-test="shopping-cart-link"]').click()
    page.locator('[data-test="checkout"]').click()
    page.locator('[data-test="continue"]').click()
    expect(page.locator('[data-test="error"]')).to_contain_text("First Name is required")
