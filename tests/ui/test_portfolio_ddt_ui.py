import csv
from pathlib import Path

import pytest
from playwright.sync_api import expect


CAMINHO_CSV = Path(__file__).parents[1] / "data" / "dados_investimentos_ui.csv"


def carregar_dados_csv():
    with CAMINHO_CSV.open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


@pytest.mark.parametrize("dados", carregar_dados_csv())
def test_cadastrar_investimentos_ddt(
    logged_page, navbar, portfolio_page, dados
):
    navbar.navegar_para_carteira()

    ativo = dados["ativo"]
    quantidade = dados["quantidade"]
    preco = dados["preco"]
    dias_inv = dados["dias_inv"]
    dias_plan = dados["dias_plan"]

    portfolio_page.cadastrar_aporte(
        ativo=ativo,
        quantidade=quantidade,
        preco=preco,
        dias_inv=dias_inv,
        dias_plan=dias_plan,
    )

    try:
        linha_aporte = portfolio_page.obter_linha_por_ativo_e_prazo(
            ativo, dias_inv, dias_plan
        )
        expect(linha_aporte).to_be_visible(timeout=10000)
        expect(linha_aporte).to_contain_text(ativo)
    finally:
        portfolio_page.excluir_aporte(ativo, dias_inv, dias_plan)