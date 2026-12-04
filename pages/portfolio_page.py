import re

from playwright.sync_api import Dialog, Locator, Page

from pages.base_page import BasePage


def _para_numero(texto: str) -> float:
    """Converte 'R$ 1.001,15' em 1001.15."""
    limpo = re.sub(r"[^\d,-]", "", texto)
    return float(limpo.replace(",", "."))


def _aceitar_confirmacao(dialogo: Dialog):
    """Confirma janelas do tipo 'Tem certeza?' durante a exclusão."""
    dialogo.accept()


class PortfolioPage(BasePage):
    """Representa a aba da Carteira de Investimentos (Portfolio.jsx)."""

    def __init__(self, page: Page):
        super().__init__(page)
        # Formulário de cadastro
        self.select_ativo = page.locator("[data-testid='select-asset-name']")
        self.input_quantidade = page.locator(
            "[data-testid='input-asset-amount']"
        )
        self.input_preco_compra = page.locator(
            "[data-testid='input-asset-price']"
        )
        self.input_dias_investidos = page.locator(
            "[data-testid='input-asset-days-invested']"
        )
        self.input_dias_planejados = page.locator(
            "[data-testid='input-asset-planned-days']"
        )
        self.botao_adicionar = page.locator("[data-testid='btn-add-asset']")
        # Indicadores e tabela
        self.card_patrimonio_total = page.locator(
            "[data-testid='summary-current-val']"
        )
        self.linhas_tabela_carteira = page.locator(
            "[data-testid='table-portfolio'] tbody tr"
        )
        self.alerta_erro = page.locator("[data-testid='portfolio-error']")

    def aguardar_carregamento(self):
        """Espera a tabela carregar: o número de linhas parar de mudar."""
        self.linhas_tabela_carteira.first.wait_for(state="visible")
        anterior = -1
        atual = self.linhas_tabela_carteira.count()
        while atual != anterior:
            self.page.wait_for_timeout(1500)
            anterior, atual = atual, self.linhas_tabela_carteira.count()

    def cadastrar_aporte(
        self,
        ativo: str,
        quantidade: str,
        preco: str,
        dias_inv: str,
        dias_plan: str,
    ):
        """Preenche todos os campos do formulário e submete o aporte."""
        self.select_ativo.wait_for(state="visible")
        self.select_ativo.select_option(value=ativo)
        self.input_quantidade.fill(quantidade)
        self.input_preco_compra.fill(preco)
        self.input_dias_investidos.fill(dias_inv)
        self.input_dias_planejados.fill(dias_plan)
        self.botao_adicionar.click()

    def obter_linha_por_ativo_e_prazo(
        self, nome_ativo: str, dias_inv: str, dias_plan: str
    ) -> Locator:
        """Localiza a linha do ativo com o prazo cadastrado."""
        texto_prazo = f"{dias_inv} / {dias_plan} dias"
        return (
            self.linhas_tabela_carteira.filter(has_text=nome_ativo)
            .filter(has_text=texto_prazo)
            .first
        )

    def excluir_aporte(self, nome_ativo: str, dias_inv: str, dias_plan: str):
        """Exclui a linha do ativo com o prazo informado (limpeza)."""
        linha = self.obter_linha_por_ativo_e_prazo(
            nome_ativo, dias_inv, dias_plan
        )
        if linha.count() == 0:
            return
        id_linha = linha.get_attribute("data-testid")
        # Se o site pedir confirmação, ela é aceita (hoje ele não pede).
        self.page.on("dialog", _aceitar_confirmacao)
        try:
            linha.locator("[data-testid^='btn-delete-asset-']").click()
            # Só termina quando a linha some: a exclusão ocorreu.
            self.page.locator(f"[data-testid='{id_linha}']").wait_for(
                state="detached", timeout=15000
            )
        finally:
            self.page.remove_listener("dialog", _aceitar_confirmacao)

    def total_de_ativos_listados(self) -> int:
        """Conta as linhas da tabela, ignorando a mensagem de vazio."""
        self.aguardar_carregamento()
        vazia = self.linhas_tabela_carteira.filter(
            has_text="Nenhum ativo cadastrado"
        )
        if vazia.count() > 0:
            return 0
        return self.linhas_tabela_carteira.count()

    def texto_patrimonio_total(self) -> str:
        """Lê o card de Patrimônio Total como aparece na tela."""
        return self.card_patrimonio_total.inner_text()

    def valor_patrimonio_total(self) -> float:
        """Lê o card de Patrimônio Total como número."""
        return _para_numero(self.texto_patrimonio_total())

    def valor_atual_da_linha(self, linha: Locator) -> float:
        """Lê a coluna 'Valor Atual' (4a coluna) de uma linha."""
        return _para_numero(linha.locator("td").nth(3).inner_text())

    def soma_valores_atuais(self) -> float:
        """Soma a coluna 'Valor Atual' de todas as linhas da tabela."""
        total = 0.0
        for indice in range(self.total_de_ativos_listados()):
            linha = self.linhas_tabela_carteira.nth(indice)
            total += self.valor_atual_da_linha(linha)
        return round(total, 2)
