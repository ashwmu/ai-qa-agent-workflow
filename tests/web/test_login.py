import pytest
from playwright.sync_api import Page, expect

from framework.data import users
from framework.pages.inventory_page import InventoryPage
from framework.pages.login_page import LoginPage


@pytest.mark.story("DEMO-4")
def test_valid_user_lands_on_products_page(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(users.STANDARD_USER, users.PASSWORD)

    inventory = InventoryPage(page)
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(inventory.title).to_have_text("Products")
