
import pytest
from playwright.sync_api import Page, expect

from pages.asset_manager_page import AssetManagerPage
from pages.navbar_component import NavbarComponent


ATIVO_TESTE = "ATIVO_TESTE_UPSERT_QA"


def test_visualizar_tabela_de_taxas(
    logged_page: Page,
    navbar: NavbarComponent,
    asset_manager_page: AssetManagerPage,
):
    """Verifica se a tabela de taxas está disponível."""
    navbar.navegar_para_gerenciar_taxas()
    asset_manager_page.aguardar_carregamento()

    expect(asset_manager_page.tabela_taxas).to_be_visible()

    expect(
        asset_manager_page.linha_do_ativo("Poupança")
    ).to_be_visible()

    expect(
        asset_manager_page.taxa_salva("Poupança")
    ).to_contain_text("% a.a.")


@pytest.mark.xfail(
    reason=(
        "A API aceita a alteração, mas a interface continua exibindo "
        "a taxa anterior após o recarregamento."
    ),
    strict=False,
)
def test_alterar_taxa_e_verificar_persistencia(
    logged_page: Page,
    navbar: NavbarComponent,
    asset_manager_page: AssetManagerPage,
):
    """Altera a taxa, verifica a persistência e restaura o valor original."""

    navbar.navegar_para_gerenciar_taxas()
    asset_manager_page.aguardar_carregamento()

    taxa_original = asset_manager_page.valor_campo_nova_taxa(
        ATIVO_TESTE
    )

    nova_taxa = "7.77" if taxa_original != "7.77" else "7.78"

    try:
        # Realiza a alteração.
        asset_manager_page.salvar_taxa(
            ATIVO_TESTE,
            nova_taxa
        )

        # Confirma que a aplicação apresentou a mensagem de sucesso.
        expect(
            asset_manager_page.mensagem_sucesso(ATIVO_TESTE)
        ).to_be_visible(timeout=10000)

        # Recarrega a página para verificar a persistência.
        asset_manager_page.recarregar()

        navbar.navegar_para_gerenciar_taxas()
        asset_manager_page.aguardar_carregamento()

        # Verifica se a taxa nova aparece depois do recarregamento.
        expect(
            asset_manager_page.taxa_salva(ATIVO_TESTE)
        ).to_have_text(
            f"{nova_taxa}% a.a.",
            timeout=10000
        )

    finally:
        # Restaura a taxa original, mesmo se a verificação falhar.
        navbar.navegar_para_gerenciar_taxas()
        asset_manager_page.aguardar_carregamento()

        asset_manager_page.salvar_taxa(
            ATIVO_TESTE,
            taxa_original
        )

        expect(
            asset_manager_page.mensagem_sucesso(ATIVO_TESTE)
        ).to_be_visible(timeout=10000)
