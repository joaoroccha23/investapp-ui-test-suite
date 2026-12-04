import os

import pytest
from playwright.sync_api import Page, expect

from pages.asset_manager_page import AssetManagerPage
from pages.login_modal_page import LoginModalPage
from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage

UI_BASE_URL = os.getenv(
    "UI_BASE_URL",
    "http://investapp-frontend.s3-website-us-east-1.amazonaws.com",
)
TEST_USER = os.getenv("TEST_USER", "userXX")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "Senha")


@pytest.fixture(scope="session")
def base_url():
    return UI_BASE_URL


@pytest.fixture
def navbar(page: Page) -> NavbarComponent:
    return NavbarComponent(page)


@pytest.fixture
def login_modal(page: Page) -> LoginModalPage:
    return LoginModalPage(page)


@pytest.fixture
def portfolio_page(page: Page) -> PortfolioPage:
    return PortfolioPage(page)


@pytest.fixture
def asset_manager_page(page: Page) -> AssetManagerPage:
    return AssetManagerPage(page)


@pytest.fixture
def logged_page(
    page: Page,
    base_url: str,
    navbar: NavbarComponent,
    login_modal: LoginModalPage,
) -> Page:
    """Entrega o navegador já logado, usando os Page Objects."""
    page.goto(base_url)
    navbar.clicar_entrar()
    expect(login_modal.container_modal).to_be_visible()
    login_modal.realizar_login(TEST_USER, TEST_PASSWORD)
    expect(navbar.botao_sair).to_be_visible(timeout=10000)
    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Tira um print da tela ao final de cada teste."""
    outcome = yield
    report = outcome.get_result()
    extras = getattr(report, "extras", [])

    if report.when == "call":
        page = item.funcargs.get("page")
        if page:
            pasta = os.path.join("reports", "screenshots")
            os.makedirs(pasta, exist_ok=True)
            caminho = os.path.join(pasta, f"{item.name}.png")
            page.screenshot(path=caminho, full_page=True)

            plugin_html = item.config.pluginmanager.getplugin("html")
            if plugin_html:
                extras.append(plugin_html.extras.image(caminho))
            report.extras = extras
