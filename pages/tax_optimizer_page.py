from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class TaxOptimizerPage(BasePage):
    """Representa a tela do otimizador fiscal."""

    def __init__(self, page: Page):
        super().__init__(page)

        self.campo_valor_resgate = page.locator(
            "[data-testid='input-withdraw-amount']"
        )
        self.botao_simular = page.locator(
            "[data-testid='btn-calc-withdrawal']"
        )
        self.tabela_otimizacao = page.locator(
            "[data-testid='table-tax-optimization']"
        )
        self.melhor_opcao = page.locator(".badge-best-option")

    def simular_resgate(self, valor: float):
        """Informa o valor desejado e solicita a otimização."""
        self.campo_valor_resgate.fill(str(valor))
        self.botao_simular.click()

    def aguardar_resultado(self):
        """Aguarda a tabela e a melhor opção serem exibidas."""
        expect(self.tabela_otimizacao).to_be_visible()
        expect(self.melhor_opcao).to_be_visible()

    def obter_texto_melhor_opcao(self) -> str:
        """Retorna o texto da melhor opção recomendada."""
        return self.melhor_opcao.inner_text()