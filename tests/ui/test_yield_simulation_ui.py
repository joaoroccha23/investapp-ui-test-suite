
import pytest
from playwright.sync_api import expect

from pages.yield_simulator_page import YieldSimulatorPage


@pytest.mark.parametrize("meses", [1, 12, 60])
def test_simulacao_rendimento_mensal(
    logged_page,
    navbar,
    meses,
):
    """Verifica a projeção mensal para diferentes períodos."""

    navbar.navegar_para_simulador()

    simulador = YieldSimulatorPage(logged_page)

    simulador.calcular_evolucao(meses)
    simulador.aguardar_resultado()

    # Verifica se a quantidade de meses foi respeitada.
    assert simulador.quantidade_linhas_projecao() == meses

    # Verifica se o resumo por tipo de ativo foi apresentado.
    assert simulador.quantidade_linhas_resumo() > 0

    # Confirma que as duas tabelas estão visíveis.
    expect(simulador.tabela_projecao).to_be_visible()
    expect(simulador.tabela_resumo_tipo).to_be_visible()
