from playwright.sync_api import Page
from framework.locators import login


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.error = page.locator(login.ERROR)

    def open(self):
        self.page.goto("/")

    def login(self, username: str, password: str):
        self.page.fill(login.USERNAME, username)
        self.page.fill(login.PASSWORD, password)
        self.page.click(login.LOGIN_BUTTON)
