"""Login tests for the store.

Jira stories covered:
    DEMO-4: User can log in to the store
    DEMO-5: Locked-out user cannot log in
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


@pytest.mark.story("DEMO-5")
@pytest.mark.case("DEMO-TC-1")
def test_locked_out_user_sees_error(page: Page, base_url: str):
    """DEMO-5 AC 1: a locked-out user sees the locked-out error."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: log in as the locked-out user with the correct password
    login_page.login(users.LOCKED_OUT_USER, users.PASSWORD)

    # Assert: the locked-out error shows and the user stays on the login page
    # AIO DEMO-TC-1, step 2 expected results:

    # Error “Sorry, this user has been locked out.” shows
    expect(login_page.error).to_contain_text("Sorry, this user has been locked out.")

    # The user stays on the login page.
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.story("DEMO-5")
@pytest.mark.case("DEMO-TC-6")
def test_locked_out_user_stays_on_login_page(page: Page, base_url: str):
    """DEMO-5 AC 2: after a login attempt, a locked-out user stays on the login page."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: log in as the locked-out user with the correct password
    login_page.login(users.LOCKED_OUT_USER, users.PASSWORD)

    # Assert: still on the login page, form still shown, locked-out error shown
    # AIO DEMO-TC-6, step 2 expected results:

    # URL is still https://www.saucedemo.com/ (not /inventory.html)
    expect(page).to_have_url(f"{base_url}/")

    # username field, password field and Login button are still visible
    expect(login_page.username).to_be_visible()
    expect(login_page.password).to_be_visible()
    expect(login_page.login_button).to_be_visible()

    # Error 'Epic sadface: Sorry, this user has been locked out.' is shown
    expect(login_page.error).to_contain_text(
        "Epic sadface: Sorry, this user has been locked out."
    )


@pytest.mark.story("DEMO-5")
@pytest.mark.case("DEMO-TC-7")
def test_locked_out_user_cannot_open_products_page_by_url(page: Page):
    """DEMO-5 AC 2: after a locked-out login attempt, the Products page URL does not let the user in."""
    # Arrange: open the login page and try to log in as the locked-out user
    login_page = LoginPage(page)
    inventory = InventoryPage(page)
    login_page.open()
    login_page.login(users.LOCKED_OUT_USER, users.PASSWORD)

    # Step 1's result is checked because this case is about a locked-out user:
    # it proves the login attempt was the locked-out one before the direct URL.
    # AIO DEMO-TC-7, step 1 expected results:

    # Error 'Epic sadface: Sorry, this user has been locked out.' is shown
    expect(login_page.error).to_contain_text(
        "Epic sadface: Sorry, this user has been locked out."
    )

    # Act: go straight to the Products page by URL
    inventory.open()

    # Assert: sent back to the login form with the logged-in-only error, no products
    # AIO DEMO-TC-7, step 2 expected results:

    # The login form is shown (Login button visible)
    expect(login_page.login_button).to_be_visible()

    # No product list is shown
    expect(inventory.product_list).to_have_count(0)

    # error 'Epic sadface: You can only access '/inventory.html' when you are logged in.' is shown
    expect(login_page.error).to_contain_text(
        "Epic sadface: You can only access '/inventory.html' when you are logged in."
    )


@pytest.mark.story("DEMO-5")
@pytest.mark.case("DEMO-TC-8")
def test_locked_out_user_with_wrong_password_sees_credentials_error(page: Page, base_url: str):
    """DEMO-5 S-1: a locked-out user with a wrong password sees the credentials error."""
    # Arrange: open the login page
    login_page = LoginPage(page)
    login_page.open()

    # Act: locked-out username, wrong password (inline: it's the value under test)
    login_page.login(users.LOCKED_OUT_USER, "wrong_password")

    # Assert: the credentials error (not the locked-out one), still on the login page
    # AIO DEMO-TC-8, step 2 expected results:

    # Error 'Epic sadface: Username and password do not match any user in this service' is shown;
    expect(login_page.error).to_contain_text(
        "Epic sadface: Username and password do not match any user in this service"
    )

    # URL is still the login page (/), e.g. https://www.saucedemo.com/
    expect(page).to_have_url(f"{base_url}/")


@pytest.mark.story("DEMO-5")
@pytest.mark.case("DEMO-TC-9")
def test_dismissing_locked_out_error_keeps_user_on_login_page(page: Page, base_url: str):
    """DEMO-5 S-2: closing the locked-out error keeps the user on the login page."""
    # Arrange: open the login page and try to log in as the locked-out user
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(users.LOCKED_OUT_USER, users.PASSWORD)

    # Step 1's result is checked because this case is about that error:
    # without it, "no longer visible" below would pass even if it never appeared.
    # AIO DEMO-TC-9, step 1 expected results:

    # Error 'Epic sadface: Sorry, this user has been locked out.' is shown
    expect(login_page.error).to_contain_text(
        "Epic sadface: Sorry, this user has been locked out."
    )

    # Act: close the error with its X button
    login_page.dismiss_error()

    # Assert: the error is gone and the user is still on the login page
    # AIO DEMO-TC-9, step 2 expected results:

    # The error message is no longer visible
    expect(login_page.error).to_be_hidden()

    # URL is still the login page (/), e.g. https://www.saucedemo.com/
    expect(page).to_have_url(f"{base_url}/")

    # The Login button is visible
    expect(login_page.login_button).to_be_visible()
