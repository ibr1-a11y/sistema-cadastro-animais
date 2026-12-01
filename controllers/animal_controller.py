from __future__ import annotations

from dataclasses import dataclass

from models.animal_model import Animal, AnimalModel


@dataclass(slots=True)
class ResultadoOperacao:
    """Resultado padronizado das ações executadas pelo Controller."""

    sucesso: bool
    mensagem: str
    animal: Animal | None = None


class AnimalController:
    """Camada Controller com validação e regras de negócio do cadastro de animais."""

    def __init__(self, model: AnimalModel) -> None:
        self.model = model

    @staticmethod
    def _normalizar_texto(valor: str) -> str:
        return " ".join(valor.strip().split())

    def _validar_dados(
        self,
        nome: str,
        categoria: str,
        habitat: str,
        observacoes: str,
        ignorar_id: int | None = None,
    ) -> tuple[bool, str, tuple[str, str, str, str]]:
        """Normaliza os campos e valida obrigatoriedade e unicidade."""
        nome_limpo = self._normalizar_texto(nome)
        categoria_limpa = self._normalizar_texto(categoria)
        habitat_limpo = self._normalizar_texto(habitat)
        obs_limpa = observacoes.strip()

        faltantes: list[str] = []
        if not nome_limpo:
            faltantes.append("Nome")
        if not categoria_limpa:
            faltantes.append("Categoria")
        if not habitat_limpo:
            faltantes.append("Habitat")

        if faltantes:
            campos = ", ".join(faltantes)
            return (
                False,
                f"Preencha os campos obrigatórios: {campos}.",
                (nome_limpo, categoria_limpa, habitat_limpo, obs_limpa),
            )

        if self.model.existe_nome(nome_limpo, ignorar_id=ignorar_id):
            return (
                False,
                f"Já existe um registro cadastrado com o nome '{nome_limpo}'.",
                (nome_limpo, categoria_limpa, habitat_limpo, obs_limpa),
            )

        return True, "", (nome_limpo, categoria_limpa, habitat_limpo, obs_limpa)

    def cadastrar_animal(
        self,
        nome: str,
        categoria: str,
        habitat: str,
        observacoes: str = "",
    ) -> ResultadoOperacao:
        """Valida os dados recebidos da View e solicita a gravação no Model."""
        valido, erro, (nome_l, cat_l, hab_l, obs_l) = self._validar_dados(
            nome, categoria, habitat, observacoes
        )
        if not valido:
            return ResultadoOperacao(sucesso=False, mensagem=erro)

        try:
            animal = self.model.inserir(nome_l, cat_l, hab_l, obs_l)
            return ResultadoOperacao(
                sucesso=True,
                mensagem=f"'{animal.nome}' cadastrado com sucesso!",
                animal=animal,
            )
        except Exception as exc:
            return ResultadoOperacao(
                sucesso=False,
                mensagem=f"Erro ao salvar no banco de dados: {exc}",
            )

    def atualizar_animal(
        self,
        animal_id: int,
        nome: str,
        categoria: str,
        habitat: str,
        observacoes: str = "",
    ) -> ResultadoOperacao:
        """Valida e atualiza um animal existente no banco."""
        valido, erro, (nome_l, cat_l, hab_l, obs_l) = self._validar_dados(
            nome, categoria, habitat, observacoes, ignorar_id=animal_id
        )
        if not valido:
            return ResultadoOperacao(sucesso=False, mensagem=erro)

        try:
            animal = self.model.atualizar(animal_id, nome_l, cat_l, hab_l, obs_l)
            if animal is None:
                return ResultadoOperacao(
                    sucesso=False,
                    mensagem="Registro não encontrado para atualização.",
                )
            return ResultadoOperacao(
                sucesso=True,
                mensagem=f"'{animal.nome}' atualizado com sucesso!",
                animal=animal,
            )
        except Exception as exc:
            return ResultadoOperacao(
                sucesso=False,
                mensagem=f"Erro ao atualizar registro: {exc}",
            )

    def listar_animais(self, termo_busca: str = "", categoria: str = "") -> list[Animal]:
        """Retorna os animais filtrados por termo de busca e/ou categoria."""
        return self.model.listar(termo_busca=termo_busca, categoria=categoria)

    def listar_categorias(self) -> list[str]:
        """Retorna as categorias distintas cadastradas."""
        return self.model.listar_categorias()

    def excluir_animal(self, animal_id: int) -> ResultadoOperacao:
        """Remove um animal pelo ID após localizar o registro."""
        try:
            animal = self.model.buscar_por_id(animal_id)
            if animal is None:
                return ResultadoOperacao(
                    sucesso=False,
                    mensagem="Registro não encontrado para exclusão.",
                )

            removido = self.model.excluir(animal_id)
            if not removido:
                return ResultadoOperacao(
                    sucesso=False,
                    mensagem="Não foi possível excluir o registro.",
                )

            return ResultadoOperacao(
                sucesso=True,
                mensagem=f"'{animal.nome}' excluído com sucesso.",
                animal=animal,
            )
        except Exception as exc:
            return ResultadoOperacao(
                sucesso=False,
                mensagem=f"Erro ao excluir registro: {exc}",
            )
