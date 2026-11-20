from playwright.sync_api import Page
from framework.locators import inventory


class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator(inventory.TITLE)