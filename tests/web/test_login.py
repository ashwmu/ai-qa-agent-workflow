"""Login tests for Jira story DEMO-4: User can log in to the store.

Acceptance criteria:
    AC 1: valid username and password -> user lands on the Products page (covered)
    AC 2: wrong password -> error message, user stays on the login page (covered)

Tests use page objects only; selectors live in framework/locators/.
"""

import pytest
from playwright.sync_api import Page, expect

from framework.data import users
from framework.pages.inventory_page import InventoryPage
from framework.pages.login_page import LoginPage


@pytest.mark.story("DEMO-4")
def test_valid_user_lands_on_products_page(page: Page, base_url: str):
    """AC 1: a valid user logs in and lands on the Products page.

    `page` is a fresh browser tab from the pytest-playwright fixture;
    `base_url` comes from pytest.ini, so the host isn't hard-coded.
    """
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: log in with the standard demo user
    login_page.login(users.STANDARD_USER, users.PASSWORD)

    # Assert: two proofs of success -- the right URL, and the page rendered
    inventory = InventoryPage(page)
    expect(page).to_have_url(f"{base_url}/inventory.html")
    expect(inventory.title).to_have_text("Products")


@pytest.mark.story("DEMO-4")
def test_wrong_password_shows_error(page: Page, base_url: str):
    """AC 2: a wrong password shows an error and the user stays on the login page."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: valid username, wrong password (typed here because it is
    # the thing being tested, not reusable test data)
    login_page.login(users.STANDARD_USER, "wrong_password")

    # Assert: the error appears (contains-match ignores the "Epic sadface:" prefix)
    expect(login_page.error).to_contain_text(
        "Username and password do not match any user in this service"
    )
    # ...and the user was NOT logged in: still on the login page
    expect(page).to_have_url(f"{base_url}/")
    # OLD, do not copy: hard-coded host. Use base_url (see line above).
    # expect(page).to_have_url("https://www.saucedemo.com/")