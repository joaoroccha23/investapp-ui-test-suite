from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage

# Integrante 3: cadastro de novo aporte (US02)
ATIVO = "Poupança"
DIAS_INV = "0"
DIAS_PLAN = "365"


def test_cadastrar_novo_aporte_carteira(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Valida a criação de aporte e a renderização exata na tabela."""
    navbar.navegar_para_carteira()
    total_inicial = portfolio_page.total_de_ativos_listados()

    portfolio_page.cadastrar_aporte(
        ativo=ATIVO,
        quantidade="2500.00",
        preco="1.00",
        dias_inv=DIAS_INV,
        dias_plan=DIAS_PLAN,
    )
    try:
        expect(portfolio_page.linhas_tabela_carteira).to_have_count(
            total_inicial + 1, timeout=10000
        )
        linha_aporte = portfolio_page.obter_linha_por_ativo_e_prazo(
            ATIVO, DIAS_INV, DIAS_PLAN
        )
        expect(linha_aporte).to_be_visible()
        expect(linha_aporte).to_contain_text(ATIVO)
    finally:
        portfolio_page.excluir_aporte(ATIVO, DIAS_INV, DIAS_PLAN)
