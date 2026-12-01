import unittest
from types import SimpleNamespace

import flet as ft

from controllers.animal_controller import AnimalController
from models.animal_model import AnimalModel
from views.animal_view import AnimalView


class FakePage:
    """Stub mínimo de ft.Page para validar construção e fluxos da View sem abrir janela."""

    def __init__(self) -> None:
        self.title = ""
        self.theme_mode = ft.ThemeMode.LIGHT
        self.theme = None
        self.dark_theme = None
        self.padding = 0
        self.window = SimpleNamespace(width=0, height=0, min_width=0, min_height=0)
        self.controls: list[ft.Control] = []
        self.dialogs: list[ft.DialogControl] = []
        self.update_calls = 0

    def add(self, *controls: ft.Control) -> None:
        self.controls.extend(controls)

    def update(self) -> None:
        self.update_calls += 1

    def show_dialog(self, dialog: ft.DialogControl) -> None:
        self.dialogs.append(dialog)

    def pop_dialog(self) -> None:
        if self.dialogs:
            self.dialogs.pop()


class TestAnimalViewSmoke(unittest.TestCase):
    def setUp(self) -> None:
        self.model = AnimalModel(":memory:")
        self.controller = AnimalController(self.model)
        self.page = FakePage()
        self.view = AnimalView(self.page, self.controller)  # type: ignore[arg-type]

    def tearDown(self) -> None:
        self.model.fechar()

    def test_fluxo_completo_view(self) -> None:
        # Estado inicial limpo
        self.assertEqual(len(self.controller.listar_animais()), 0)
        self.assertEqual(len(self.view.lista_animais.controls), 1)  # card de estado vazio

        # Cadastrar via formulário da View
        self.view.campo_nome.value = "Ararinha-azul"
        self.view.campo_categoria.value = "Ave"
        self.view.campo_habitat.value = "Caatinga"
        self.view.campo_observacoes.value = "Espécie endêmica do Brasil."
        self.view._salvar_ou_atualizar()

        animais = self.controller.listar_animais()
        self.assertEqual(len(animais), 1)
        self.assertEqual(animais[0].nome, "Ararinha-azul")
        self.assertIsInstance(self.page.dialogs[-1], ft.SnackBar)

        # Editar via View
        self.view._iniciar_edicao(animais[0])
        self.view.campo_habitat.value = "Caatinga (Bahia)"
        self.view._salvar_ou_atualizar()
        self.assertEqual(self.controller.listar_animais()[0].habitat, "Caatinga (Bahia)")

        # Filtrar por busca
        self.view.campo_busca.value = "inexistente"
        self.view._atualizar_lista()
        self.assertIn("0 registros", self.view.texto_contagem_lista.value)

        self.view.campo_busca.value = ""
        self.view._atualizar_lista()
        self.assertIn("1 registro", self.view.texto_contagem_lista.value)

        # Abrir diálogo de exclusão e confirmar
        animal = self.controller.listar_animais()[0]
        self.view._confirmar_exclusao(animal)
        dialogo = self.page.dialogs[-1]
        self.assertIsInstance(dialogo, ft.AlertDialog)
        assert isinstance(dialogo, ft.AlertDialog)
        # Simula clique no botão Excluir (segundo botão de actions)
        botao_confirmar = dialogo.actions[1]
        assert isinstance(botao_confirmar, ft.FilledButton) and botao_confirmar.on_click is not None
        botao_confirmar.on_click(None)  # type: ignore[arg-type]

        self.assertEqual(len(self.controller.listar_animais()), 0)


if __name__ == "__main__":
    unittest.main()
