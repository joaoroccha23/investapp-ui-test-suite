from playwright.sync_api import Page, expect

from pages.asset_manager_page import AssetManagerPage
from pages.navbar_component import NavbarComponent

# Integrante 2: aba Gerenciar Taxas (US05)
# Usa um ativo de teste (e não a Poupança) e sempre devolve a taxa
# original no final, porque a conta é compartilhada.
ATIVO_TESTE = "ATIVO_TESTE_UPSERT_QA"


def test_visualizar_tabela_de_taxas(
    logged_page: Page,
    navbar: NavbarComponent,
    asset_manager_page: AssetManagerPage,
):
    """A tabela pública de taxas aparece com as taxas anuais."""
    navbar.navegar_para_gerenciar_taxas()
    asset_manager_page.aguardar_carregamento()

    expect(asset_manager_page.tabela_taxas).to_be_visible()
    expect(asset_manager_page.linha_do_ativo("Poupança")).to_be_visible()
    expect(asset_manager_page.taxa_salva("Poupança")).to_contain_text(
        "% a.a."
    )


def test_alterar_taxa_e_verificar_persistencia(
    logged_page: Page,
    navbar: NavbarComponent,
    asset_manager_page: AssetManagerPage,
):
    """Altera a taxa, confere o aviso e se continua salva após F5."""
    navbar.navegar_para_gerenciar_taxas()
    asset_manager_page.aguardar_carregamento()
    taxa_original = asset_manager_page.valor_campo_nova_taxa(ATIVO_TESTE)
    nova_taxa = "7.77" if taxa_original != "7.77" else "7.78"

    try:
        asset_manager_page.salvar_taxa(ATIVO_TESTE, nova_taxa)
        expect(asset_manager_page.mensagem_sucesso(ATIVO_TESTE)).to_be_visible(
            timeout=10000
        )
        expect(asset_manager_page.taxa_salva(ATIVO_TESTE)).to_have_text(
            f"{nova_taxa}% a.a.", timeout=10000
        )

        asset_manager_page.recarregar()
        navbar.navegar_para_gerenciar_taxas()
        asset_manager_page.aguardar_carregamento()
        expect(asset_manager_page.taxa_salva(ATIVO_TESTE)).to_have_text(
            f"{nova_taxa}% a.a.", timeout=10000
        )
    finally:
        navbar.navegar_para_gerenciar_taxas()
        asset_manager_page.aguardar_carregamento()
        asset_manager_page.salvar_taxa_e_aguardar(ATIVO_TESTE, taxa_original)
