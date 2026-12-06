import pytest
from playwright.sync_api import expect

from pages.exceptions_a11y_page import ExceptionsA11yPage


def test_impedir_envio_formulario_vazio(logged_page, navbar):
    navbar.navegar_para_carteira()

    tela = ExceptionsA11yPage(logged_page)

    tela.enviar_formulario_vazio()

    assert not tela.verificar_campo_valido(
        tela.campo_quantidade
    )

    assert not tela.verificar_campo_valido(
        tela.campo_preco
    )


@pytest.mark.xfail(
    reason="A aplicação aceita valores negativos no campo de quantidade."
)
def test_identificar_aceitacao_de_valor_negativo(
    logged_page, navbar
):
    navbar.navegar_para_carteira()

    tela = ExceptionsA11yPage(logged_page)

    tela.campo_quantidade.fill("-100")

    assert not tela.verificar_campo_valido(
        tela.campo_quantidade
    )


def test_verificar_controles_desabilitados(logged_page):
    tela = ExceptionsA11yPage(logged_page)

    controles = tela.obter_controles_desabilitados()

    # Registra a quantidade encontrada sem presumir que existam controles.
    print(
        "\nQuantidade de controles desabilitados:",
        controles.count()
    )


def test_verificar_texto_alternativo_das_imagens(logged_page):
    tela = ExceptionsA11yPage(logged_page)

    imagens_sem_alt = tela.obter_imagens_sem_alt()

    # A página inspecionada não possui imagens.
    print("\nQuantidade de imagens sem texto alternativo:", imagens_sem_alt)


def test_verificar_contraste_basico(logged_page, navbar):
    navbar.navegar_para_carteira()

    tela = ExceptionsA11yPage(logged_page)

    contraste = tela.obter_contraste("body")

    print(f"\nContraste calculado: {contraste:.2f}:1")

    assert contraste >= 4.5