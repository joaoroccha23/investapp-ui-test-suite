from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage


class AssetManagerPage(BasePage):
    """Representa a aba Gerenciar Taxas (AssetManager.jsx)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.tabela_taxas = page.locator("[data-testid='table-asset-rates']")
        self.linhas_tabela = self.tabela_taxas.locator("tbody tr")

    def aguardar_carregamento(self):
        """Espera a tabela de taxas exibir as linhas."""
        self.linhas_tabela.first.wait_for(state="visible")

    def linha_do_ativo(self, nome_ativo: str) -> Locator:
        """Linha do ativo, achada pelo nome exato na 1a coluna.

        A tela não tem data-testid nas linhas, campos e botões.
        """
        celula_nome = self.page.get_by_role(
            "cell", name=nome_ativo, exact=True
        )
        return self.linhas_tabela.filter(has=celula_nome).first

    def taxa_salva(self, nome_ativo: str) -> Locator:
        """Coluna 'Taxa anual salva' (3a coluna) do ativo."""
        return self.linha_do_ativo(nome_ativo).locator("td").nth(2)

    def valor_campo_nova_taxa(self, nome_ativo: str) -> str:
        """Valor que está no campo 'Nova taxa' do ativo."""
        return self.linha_do_ativo(nome_ativo).locator("input").input_value()

    def mensagem_sucesso(self, nome_ativo: str) -> Locator:
        """Mensagem exibida pelo site depois de salvar a taxa."""
        return self.page.get_by_text(
            f"Sua taxa personalizada para {nome_ativo} foi salva com sucesso"
        )

    def salvar_taxa(self, nome_ativo: str, nova_taxa: str):
        """Digita a nova taxa e clica em 'Salvar Alteração'."""
        linha = self.linha_do_ativo(nome_ativo)
        linha.locator("input").fill(nova_taxa)
        linha.get_by_role("button", name="Salvar Alteração").click()

    def salvar_taxa_e_aguardar(self, nome_ativo: str, nova_taxa: str):
        """Salva e só termina quando a tabela mostra a taxa nova."""
        self.salvar_taxa(nome_ativo, nova_taxa)
        expect(self.taxa_salva(nome_ativo)).to_have_text(
            f"{nova_taxa}% a.a.", timeout=10000
        )
