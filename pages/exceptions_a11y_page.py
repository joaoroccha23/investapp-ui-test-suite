from playwright.sync_api import Page

from pages.base_page import BasePage


class ExceptionsA11yPage(BasePage):
    """Representa os elementos usados nos testes negativos e de acessibilidade."""

    def __init__(self, page: Page):
        super().__init__(page)

        # Formulário da carteira
        self.campo_quantidade = page.locator(
            "[data-testid='input-asset-amount']"
        )
        self.campo_preco = page.locator(
            "[data-testid='input-asset-price']"
        )
        self.botao_adicionar = page.locator(
            "[data-testid='btn-add-asset']"
        )

        # Elementos de acessibilidade
        self.imagens = page.locator("img")
        self.controles = page.locator(
            "input, select, textarea, button"
        )

    def enviar_formulario_vazio(self):
        self.botao_adicionar.click()

    def verificar_campo_valido(self, campo) -> bool:
        return campo.evaluate("elemento => elemento.checkValidity()")

    def obter_mensagem_validacao(self, campo) -> str:
        return campo.evaluate("elemento => elemento.validationMessage")

    def obter_imagens_sem_alt(self) -> int:
        return self.page.locator(
            "img:not([alt]), img[alt='']"
        ).count()

    def obter_controles_desabilitados(self):
        return self.page.locator(
            "input:disabled, select:disabled, textarea:disabled"
        )

    def obter_contraste(self, seletor: str) -> float:
        elemento = self.page.locator(seletor).first

        return elemento.evaluate("""el => {
            function luminancia(cor) {
                const valores = cor.match(/[\\d.]+/g).map(Number);

                const rgb = valores.slice(0, 3).map(valor => {
                    valor /= 255;
                    return valor <= 0.04045
                        ? valor / 12.92
                        : Math.pow((valor + 0.055) / 1.055, 2.4);
                });

                return (
                    0.2126 * rgb[0] +
                    0.7152 * rgb[1] +
                    0.0722 * rgb[2]
                );
            }

            const estilo = getComputedStyle(el);
            const corTexto = estilo.color;

            let fundo = estilo.backgroundColor;

            if (fundo === "rgba(0, 0, 0, 0)") {
                fundo = getComputedStyle(document.body).backgroundColor;
            }

            const l1 = luminancia(corTexto);
            const l2 = luminancia(fundo);

            const maior = Math.max(l1, l2);
            const menor = Math.min(l1, l2);

            return (maior + 0.05) / (menor + 0.05);
        }""")