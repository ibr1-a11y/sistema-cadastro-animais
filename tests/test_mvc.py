import unittest

from controllers.animal_controller import AnimalController
from models.animal_model import AnimalModel


class TestAnimalMVC(unittest.TestCase):
    def setUp(self) -> None:
        self.model = AnimalModel(":memory:")
        self.controller = AnimalController(self.model)

    def tearDown(self) -> None:
        self.model.fechar()

    def test_cadastrar_e_listar_animal(self) -> None:
        res = self.controller.cadastrar_animal(
            "  Onça-pintada ", " Mamífero ", " Mata Atlântica e Pantanal ", "Maior felino das Américas."
        )
        self.assertTrue(res.sucesso)
        self.assertIsNotNone(res.animal)
        self.assertEqual(res.animal.nome, "Onça-pintada")
        self.assertEqual(res.animal.categoria, "Mamífero")
        self.assertEqual(res.animal.habitat, "Mata Atlântica e Pantanal")

        lista = self.controller.listar_animais()
        self.assertEqual(len(lista), 1)
        self.assertEqual(lista[0].nome, "Onça-pintada")

    def test_validacao_campos_obrigatorios_vazios(self) -> None:
        res = self.controller.cadastrar_animal("", "Ave", "")
        self.assertFalse(res.sucesso)
        self.assertIn("Nome", res.mensagem)
        self.assertIn("Habitat", res.mensagem)
        self.assertEqual(len(self.controller.listar_animais()), 0)

    def test_bloqueio_nome_duplicado_case_insensitive(self) -> None:
        self.controller.cadastrar_animal("Arara-azul", "Ave", "Pantanal")
        res_dup = self.controller.cadastrar_animal("  arara-azul ", "Ave", "Cerrado")
        self.assertFalse(res_dup.sucesso)
        self.assertIn("Já existe", res_dup.mensagem)
        self.assertEqual(len(self.controller.listar_animais()), 1)

    def test_busca_e_filtro_por_categoria(self) -> None:
        self.controller.cadastrar_animal("Capivara", "Mamífero", "Rios e lagos")
        self.controller.cadastrar_animal("Tucano-toco", "Ave", "Florestas tropicais")
        self.controller.cadastrar_animal("Jacaré-açu", "Réptil", "Amazônia")

        por_texto = self.controller.listar_animais(termo_busca="amazônia")
        self.assertEqual([a.nome for a in por_texto], ["Jacaré-açu"])

        por_categoria = self.controller.listar_animais(categoria="Ave")
        self.assertEqual([a.nome for a in por_categoria], ["Tucano-toco"])

        categorias = self.controller.listar_categorias()
        self.assertEqual(categorias, ["Ave", "Mamífero", "Réptil"])

    def test_atualizar_animal_e_evitar_conflito_com_outro(self) -> None:
        r1 = self.controller.cadastrar_animal("Boto-cor-de-rosa", "Mamífero", "Rios amazônicos")
        r2 = self.controller.cadastrar_animal("Lobo-guará", "Mamífero", "Cerrado")
        assert r1.animal is not None and r1.animal.id is not None
        assert r2.animal is not None and r2.animal.id is not None

        # Atualizar mantendo o próprio nome deve funcionar
        res_ok = self.controller.atualizar_animal(
            r1.animal.id, "Boto-cor-de-rosa", "Mamífero", "Bacia Amazônica", "Golfinho de água doce."
        )
        self.assertTrue(res_ok.sucesso)
        assert res_ok.animal is not None
        self.assertEqual(res_ok.animal.habitat, "Bacia Amazônica")

        # Tentar renomear para um nome já existente deve falhar
        res_conflito = self.controller.atualizar_animal(
            r1.animal.id, "lobo-guará", "Mamífero", "Bacia Amazônica"
        )
        self.assertFalse(res_conflito.sucesso)

    def test_excluir_animal(self) -> None:
        res = self.controller.cadastrar_animal("Tamanduá-bandeira", "Mamífero", "Cerrado")
        assert res.animal is not None and res.animal.id is not None

        res_del = self.controller.excluir_animal(res.animal.id)
        self.assertTrue(res_del.sucesso)
        self.assertEqual(len(self.controller.listar_animais()), 0)

        res_inexistente = self.controller.excluir_animal(res.animal.id)
        self.assertFalse(res_inexistente.sucesso)


if __name__ == "__main__":
    unittest.main()
