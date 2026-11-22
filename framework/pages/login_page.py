"""Page object for the login page (the site's home page, "/").

Selectors live in framework/locators/login.py. This class only
describes what a user can do on the login page; tests make the
assertions (where the user lands, which error appears).
"""

from playwright.sync_api import Page

from framework.locators import login


class LoginPage:
    """The login form: username, password, Login button and error message."""

    def __init__(self, page: Page):
        """Create Locators for every element on the login form.

        Locators don't search the page when they're created; Playwright
        finds the element only when it's used, and waits until it's ready.
        That's why `error` can be created before any error is shown.

        Args:
            page: the browser tab from the pytest-playwright fixture.
        """
        self.page = page

        self.username = page.locator(login.USERNAME)          # Username text box
        self.password = page.locator(login.PASSWORD)          # Password text box
        self.login_button = page.locator(login.LOGIN_BUTTON)  # Login button

        # Red error box; appears only after a failed login
        self.error = page.locator(login.ERROR)

        # X button inside the error box; closes the error
        self.error_close_button = page.locator(login.ERROR_CLOSE_BUTTON)

    def open(self):
        """Go to the login page.

        "/" is joined with base_url from pytest.ini, so this opens
        https://www.saucedemo.com/.
        """
        self.page.goto("/")

    def login(self, username: str, password: str):
        """Fill in the login form and click Login.

        Works for every case: valid user, wrong password, locked-out
        user, or empty fields (pass ""). Does not check the result;
        tests assert where the user lands or which error appears.

        Note: this uses the standard Playwright style (Locator objects
        created in __init__). The older style, self.page.fill(selector, text),
        does the same thing but is discouraged.
        """

        #Different ways to fill in the username and password
        #self.page.fill(login.USERNAME, username)
        #self.page.fill(login.PASSWORD, password)
        # self.page.click(login.LOGIN_BUTTON)

        # Below 2 lines are equivalent. 
        # The second just spells out the steps: make a locator, then call fill on it.
        #self.page.fill(login.USERNAME, username)
        #self.page.locator(login.USERNAME).fill(username)

        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()

    def login_with_enter(self, username: str, password: str):
        """Fill in the login form and submit it by pressing Enter.

        Same as login(), but presses Enter in the password field instead
        of clicking the Login button. Does not check the result.
        """
        self.username.fill(username)
        self.password.fill(password)
        self.password.press("Enter")

    def dismiss_error(self):
        """Close the error message by clicking its X button.

        Does not check the result; tests assert that the error is gone
        and where the user is.
        """
        self.error_close_button.click()
