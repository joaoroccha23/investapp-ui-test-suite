from playwright.sync_api import expect

from pages.tax_optimizer_page import TaxOptimizerPage


def test_otimizacao_resgate_menor_imposto(
    logged_page,
    navbar,
):
    """Verifica se o sistema recomenda a melhor opção de resgate."""

    navbar.navegar_para_otimizador_fiscal()

    otimizador = TaxOptimizerPage(logged_page)

    # Informa o valor pretendido para resgate.
    otimizador.simular_resgate(1000)

    # Aguarda a apresentação dos resultados.
    otimizador.aguardar_resultado()

    # Verifica se a melhor opção foi identificada.
    expect(otimizador.melhor_opcao).to_contain_text(
        "MELHOR OPÇÃO"
    )

    # Confirma que a tabela de otimização está visível.
    expect(otimizador.tabela_otimizacao).to_be_visible()