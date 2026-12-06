
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class YieldSimulatorPage(BasePage):
    """Representa a tela de simulação de rendimento mensal."""

    def __init__(self, page: Page):
        super().__init__(page)

        self.campo_meses = page.locator(
            "[data-testid='input-sim-months']"
        )
        self.botao_calcular = page.locator(
            "[data-testid='btn-calc-monthly']"
        )
        self.tabela_projecao = page.locator(
            "[data-testid='table-monthly-projection']"
        )
        self.tabela_resumo_tipo = page.locator(
            "[data-testid='table-type-summary']"
        )

        self.linhas_projecao = self.tabela_projecao.locator("tbody tr")
        self.linhas_resumo = self.tabela_resumo_tipo.locator("tbody tr")

    def calcular_evolucao(self, meses: int):
        """Informa a quantidade de meses e calcula a projeção."""
        self.campo_meses.fill(str(meses))
        self.botao_calcular.click()

    def aguardar_resultado(self):
        """Aguarda as tabelas de resultado ficarem visíveis."""
        expect(self.tabela_projecao).to_be_visible()
        expect(self.tabela_resumo_tipo).to_be_visible()

    def quantidade_linhas_projecao(self) -> int:
        """Retorna a quantidade de linhas da projeção mensal."""
        return self.linhas_projecao.count()

    def quantidade_linhas_resumo(self) -> int:
        """Retorna a quantidade de linhas do resumo por tipo."""
        return self.linhas_resumo.count()
