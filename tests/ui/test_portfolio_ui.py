
import pytest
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
    """Valida a criação de aporte e a renderização na tabela."""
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
        portfolio_page.excluir_aporte(
            ATIVO, DIAS_INV, DIAS_PLAN
        )


# Integrante 4: exclusão de ativos e card de Patrimônio Total (US02)
ATIVO_I4 = "Poupança"
DIAS_INV_I4 = "7"
PRAZO_EXCLUSAO = "77"
PRAZO_RECALCULO = "76"


def test_remover_ativo_atualiza_tabela(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Cadastra um aporte, exclui e confere a tabela."""
    navbar.navegar_para_carteira()

    total_inicial = portfolio_page.total_de_ativos_listados()

    portfolio_page.cadastrar_aporte(
        ativo=ATIVO_I4,
        quantidade="10",
        preco="100.00",
        dias_inv=DIAS_INV_I4,
        dias_plan=PRAZO_EXCLUSAO,
    )

    linha = portfolio_page.obter_linha_por_ativo_e_prazo(
        ATIVO_I4, DIAS_INV_I4, PRAZO_EXCLUSAO
    )

    expect(linha).to_be_visible(timeout=10000)

    portfolio_page.excluir_aporte(
        ATIVO_I4, DIAS_INV_I4, PRAZO_EXCLUSAO
    )

    expect(linha).to_have_count(0)

    expect(portfolio_page.linhas_tabela_carteira).to_have_count(
        total_inicial, timeout=10000
    )


@pytest.mark.xfail(
    reason=(
        "Defeito na aplicação: o card de patrimônio não é atualizado "
        "corretamente após o cadastro de um novo investimento."
    ),
    strict=False,
)
def test_patrimonio_total_recalcula_apos_novo_aporte(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Verifica se o patrimônio aumenta após um novo aporte."""
    navbar.navegar_para_carteira()

    portfolio_page.aguardar_carregamento()

    texto_antes = portfolio_page.texto_patrimonio_total()
    valor_antes = portfolio_page.valor_patrimonio_total()

    portfolio_page.cadastrar_aporte(
        ativo=ATIVO_I4,
        quantidade="10",
        preco="100.00",
        dias_inv=DIAS_INV_I4,
        dias_plan=PRAZO_RECALCULO,
    )

    try:
        linha = portfolio_page.obter_linha_por_ativo_e_prazo(
            ATIVO_I4, DIAS_INV_I4, PRAZO_RECALCULO
        )

        expect(linha).to_be_visible(timeout=10000)

        valor_aporte = portfolio_page.valor_atual_da_linha(linha)

        expect(portfolio_page.card_patrimonio_total).not_to_have_text(
            texto_antes, timeout=10000
        )

        assert portfolio_page.valor_patrimonio_total() == pytest.approx(
            valor_antes + valor_aporte, abs=0.05
        )

    finally:
        portfolio_page.excluir_aporte(
            ATIVO_I4, DIAS_INV_I4, PRAZO_RECALCULO
        )


@pytest.mark.xfail(
    reason=(
        "Defeito na aplicação: o card de patrimônio não corresponde "
        "à soma dos valores atuais dos investimentos."
    ),
    strict=False,
)
def test_patrimonio_total_igual_soma_da_tabela(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Verifica se o patrimônio corresponde à soma da tabela."""
    navbar.navegar_para_carteira()

    soma_da_tabela = portfolio_page.soma_valores_atuais()

    assert portfolio_page.valor_patrimonio_total() == pytest.approx(
        soma_da_tabela, abs=0.05
    )
