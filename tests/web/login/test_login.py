"""Login tests for the store.

Jira stories covered:
    DEMO-4: User can log in to the store
"""

import pytest
from playwright.sync_api import Page, expect

from framework.data import users
from framework.pages.inventory_page import InventoryPage
from framework.pages.login_page import LoginPage


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-32")
def test_valid_user_lands_on_products_page(page: Page, base_url: str):
    """DEMO-4 AC 1: a valid user logs in and lands on the Products page.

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
@pytest.mark.case("DEMO-TC-35")
def test_wrong_password_shows_error(page: Page, base_url: str):
    """DEMO-4 AC 2: a wrong password shows an error and the user stays on the login page."""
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

@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-34")
def test_enter_key_in_password_field_logs_in(page: Page, base_url: str):
    """DEMO-4 AC 1: pressing Enter in the password field logs in, like clicking Login."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: fill in valid credentials and submit with Enter
    login_page.login_with_enter(users.STANDARD_USER, users.PASSWORD)

    # Assert: the user lands on the Products page
    inventory = InventoryPage(page)
    expect(page).to_have_url(f"{base_url}/inventory.html")
    expect(inventory.title).to_have_text("Products")


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-36")
def test_password_in_wrong_case_shows_error(page: Page, base_url: str):
    """DEMO-4 AC 2: the correct password in capitals shows the credentials error."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: valid username, the right password in the wrong letter case
    login_page.login(users.STANDARD_USER, "SECRET_SAUCE")

    # Assert: credentials error, and the user stays on the login page
    expect(login_page.error).to_contain_text(
        "Username and password do not match any user in this service"
    )
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-37")
def test_empty_username_shows_username_required(page: Page, base_url: str):
    """DEMO-4 AC 3: an empty username shows 'Username is required'."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: leave the username empty, enter a valid password
    login_page.login("", users.PASSWORD)

    # Assert: the username error, and the user stays on the login page
    expect(login_page.error).to_contain_text("Username is required")
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-40")
def test_empty_password_shows_password_required(page: Page, base_url: str):
    """DEMO-4 S-1: an empty password shows 'Password is required'."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: valid username, leave the password empty
    login_page.login(users.STANDARD_USER, "")

    # Assert: the password error, and the user stays on the login page
    expect(login_page.error).to_contain_text("Password is required")
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-41")
def test_products_page_requires_login(page: Page, base_url: str):
    """DEMO-4 S-2: opening the Products page without logging in returns to the login page."""
    # Arrange: a fresh session that has not logged in
    inventory = InventoryPage(page)
    login_page = LoginPage(page)

    # Act: go straight to the Products page by URL
    inventory.open()

    # Assert: redirected to the login form with an error, and no products shown
    expect(page).to_have_url(f"{base_url}/")
    expect(login_page.login_button).to_be_visible()
    expect(login_page.error).to_contain_text(
        "You can only access '/inventory.html' when you are logged in."
    )
    expect(inventory.product_list).to_have_count(0)


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-33")
def test_username_in_wrong_case_does_not_log_in(page: Page, base_url: str):
    """DEMO-4 S-3: a username in the wrong letter case does not log in."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: the valid username with capitals, and the valid password
    login_page.login("Standard_User", users.PASSWORD)

    # Assert: credentials error, still on the login page, no products shown
    expect(login_page.error).to_contain_text(
        "Username and password do not match any user in this service"
    )
    expect(page).to_have_url(f"{base_url}/")
    expect(InventoryPage(page).product_list).to_have_count(0)


@pytest.mark.story("DEMO-4")
@pytest.mark.case("DEMO-TC-38")
def test_username_of_only_spaces_is_not_treated_as_empty(page: Page, base_url: str):
    """DEMO-4 S-4: a username of only spaces gives the credentials error, not 'Username is required'."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: three spaces as the username, and the valid password
    login_page.login("   ", users.PASSWORD)

    # Assert: credentials error (not the empty-username error), still on the login page
    expect(login_page.error).to_contain_text(
        "Username and password do not match any user in this service"
    )
    expect(login_page.error).not_to_contain_text("Username is required")
    expect(page).to_have_url(f"{base_url}/")
