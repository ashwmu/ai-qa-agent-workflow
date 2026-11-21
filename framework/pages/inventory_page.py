"""Page object for the Products page (inventory.html).

This is the page a user lands on after logging in. It lists the
products and links to the cart.

Selectors live in framework/locators/inventory.py. This class only
describes what is on the page and what a user can do there; tests
make the assertions.
"""

from playwright.sync_api import Page

from framework.locators import inventory


class InventoryPage:
    """The Products page: the product list and the page heading."""

    def __init__(self, page: Page):
        """Create Locators for the elements tests use on this page.

        Locators don't search the page when they're created; Playwright
        finds the element only when a test uses it.

        Args:
            page: the browser tab from the pytest-playwright fixture.
        """
        self.page = page

        # Page heading; the text should be "Products"
        self.title = page.locator(inventory.TITLE)

        # The list of products; present only when the user is logged in
        self.product_list = page.locator(inventory.INVENTORY_LIST)

    def open(self):
        """Go straight to the Products page by URL.

        "/inventory.html" is joined with base_url from pytest.ini. If the
        user isn't logged in, the site redirects back to the login page;
        tests assert where the user ends up.
        """
        self.page.goto("/inventory.html")