from __future__ import annotations

import flet as ft

from controllers.animal_controller import AnimalController
from models.animal_model import Animal


class AnimalView:
    """Camada View em Flet para o sistema de cadastro de animais e espécies."""

    SUGESTOES_CATEGORIA = ("Mamífero", "Ave", "Réptil", "Anfíbio", "Peixe", "Inseto")

    def __init__(self, page: ft.Page, controller: AnimalController) -> None:
        self.page = page
        self.controller = controller
        self._id_em_edicao: int | None = None

        self._configurar_pagina()
        self._criar_controles()
        self._montar_layout()
        self._atualizar_lista()

    def _configurar_pagina(self) -> None:
        """Configura propriedades da janela, tema e paleta natural."""
        self.page.title = "Registro de Animais e Espécies — MVC"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL, use_material3=True)
        self.page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL, use_material3=True)
        self.page.padding = 20
        self.page.window.width = 1120
        self.page.window.height = 720
        self.page.window.min_width = 860
        self.page.window.min_height = 600

    def _criar_controles(self) -> None:
        """Instancia os campos de texto, botões, filtros e lista da interface."""
        self.botao_tema = ft.IconButton(
            icon=ft.Icons.DARK_MODE_OUTLINED,
            tooltip="Alternar tema claro/escuro",
            on_click=self._alternar_tema,
        )
        self.badge_total = ft.Container(
            content=ft.Text("0 espécies", size=12, weight=ft.FontWeight.W_600),
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            border_radius=ft.BorderRadius.all(20),
            bgcolor=ft.Colors.PRIMARY_CONTAINER,
        )

        # Formulário (4 campos de texto: 3 obrigatórios + 1 opcional)
        self.titulo_formulario = ft.Text(
            "Nova Espécie",
            size=19,
            weight=ft.FontWeight.BOLD,
        )
        self.subtitulo_formulario = ft.Text(
            "Preencha os dados para registrar no banco SQLite.",
            size=12,
            color=ft.Colors.ON_SURFACE_VARIANT,
        )

        self.campo_nome = ft.TextField(
            label="Nome da espécie *",
            hint_text="Ex.: Onça-pintada",
            prefix_icon=ft.Icons.PETS_OUTLINED,
            border_radius=10,
            on_change=lambda _: self._limpar_erro_campo(self.campo_nome),
            on_submit=lambda _: self._salvar_ou_atualizar(),
        )
        self.campo_categoria = ft.TextField(
            label="Categoria *",
            hint_text="Ex.: Mamífero, Ave, Réptil...",
            prefix_icon=ft.Icons.CATEGORY_OUTLINED,
            border_radius=10,
            on_change=lambda _: self._limpar_erro_campo(self.campo_categoria),
            on_submit=lambda _: self._salvar_ou_atualizar(),
        )
        self.chips_categoria = ft.Row(
            wrap=True,
            spacing=6,
            run_spacing=6,
            controls=[
                ft.Chip(
                    label=ft.Text(cat, size=11),
                    on_click=lambda e, c=cat: self._selecionar_sugestao_categoria(c),
                )
                for cat in self.SUGESTOES_CATEGORIA
            ],
        )
        self.campo_habitat = ft.TextField(
            label="Habitat *",
            hint_text="Ex.: Pantanal e Floresta Amazônica",
            prefix_icon=ft.Icons.FOREST_OUTLINED,
            border_radius=10,
            on_change=lambda _: self._limpar_erro_campo(self.campo_habitat),
            on_submit=lambda _: self._salvar_ou_atualizar(),
        )
        self.campo_observacoes = ft.TextField(
            label="Observações (opcional)",
            hint_text="Características, alimentação ou curiosidades...",
            prefix_icon=ft.Icons.NOTES_OUTLINED,
            multiline=True,
            min_lines=3,
            max_lines=4,
            border_radius=10,
        )

        self.botao_salvar = ft.FilledButton(
            content="Cadastrar",
            icon=ft.Icons.SAVE_OUTLINED,
            expand=True,
            on_click=lambda _: self._salvar_ou_atualizar(),
        )
        self.botao_limpar = ft.OutlinedButton(
            content="Limpar",
            icon=ft.Icons.CLEAR,
            on_click=lambda _: self._limpar_formulario(),
        )

        # Busca, filtro e listagem
        self.campo_busca = ft.TextField(
            hint_text="Buscar por nome, categoria, habitat...",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=10,
            expand=True,
            on_change=lambda _: self._atualizar_lista(),
        )
        self.filtro_categoria = ft.Dropdown(
            label="Categoria",
            value="todas",
            width=180,
            border_radius=10,
            options=[ft.DropdownOption(key="todas", text="Todas")],
            on_select=lambda _: self._atualizar_lista(),
        )
        self.texto_contagem_lista = ft.Text(
            "0 registros exibidos",
            size=12,
            color=ft.Colors.ON_SURFACE_VARIANT,
        )
        self.lista_animais = ft.ListView(
            expand=True,
            spacing=10,
            padding=ft.Padding.only(right=4),
        )

    def _montar_layout(self) -> None:
        """Organiza o cabeçalho e os dois painéis principais na janela."""
        cabecalho = ft.Container(
            padding=ft.Padding.symmetric(horizontal=18, vertical=12),
            border_radius=ft.BorderRadius.all(14),
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                padding=10,
                                border_radius=ft.BorderRadius.all(12),
                                bgcolor=ft.Colors.PRIMARY_CONTAINER,
                                content=ft.Icon(
                                    ft.Icons.PETS,
                                    size=26,
                                    color=ft.Colors.ON_PRIMARY_CONTAINER,
                                ),
                            ),
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text(
                                        "Registro de Animais e Espécies",
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Cadastro completo com Python, Flet, SQLite e padrão MVC",
                                        size=12,
                                        color=ft.Colors.ON_SURFACE_VARIANT,
                                    ),
                                ],
                            ),
                        ],
                    ),
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[self.badge_total, self.botao_tema],
                    ),
                ],
            ),
        )

        painel_formulario = ft.Container(
            width=390,
            padding=20,
            border_radius=ft.BorderRadius.all(14),
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            content=ft.Column(
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[self.titulo_formulario, self.subtitulo_formulario],
                    ),
                    ft.Divider(height=6),
                    self.campo_nome,
                    self.campo_categoria,
                    ft.Text(
                        "Sugestões rápidas:",
                        size=11,
                        color=ft.Colors.ON_SURFACE_VARIANT,
                    ),
                    self.chips_categoria,
                    self.campo_habitat,
                    self.campo_observacoes,
                    ft.Row(
                        spacing=10,
                        controls=[self.botao_salvar, self.botao_limpar],
                    ),
                ],
            ),
        )

        painel_lista = ft.Container(
            expand=True,
            padding=20,
            border_radius=ft.BorderRadius.all(14),
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            content=ft.Column(
                expand=True,
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(
                                "Espécies Cadastradas",
                                size=18,
                                weight=ft.FontWeight.BOLD,
                            ),
                            self.texto_contagem_lista,
                        ],
                    ),
                    ft.Row(
                        spacing=10,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[self.campo_busca, self.filtro_categoria],
                    ),
                    ft.Divider(height=4),
                    self.lista_animais,
                ],
            ),
        )

        self.page.add(
            ft.Column(
                expand=True,
                spacing=16,
                controls=[
                    cabecalho,
                    ft.Row(
                        expand=True,
                        spacing=16,
                        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                        controls=[painel_formulario, painel_lista],
                    ),
                ],
            )
        )

    def _alternar_tema(self, _: ft.ControlEvent) -> None:
        """Alterna entre modo claro e escuro."""
        escuro = self.page.theme_mode == ft.ThemeMode.DARK
        self.page.theme_mode = ft.ThemeMode.LIGHT if escuro else ft.ThemeMode.DARK
        self.botao_tema.icon = (
            ft.Icons.DARK_MODE_OUTLINED if escuro else ft.Icons.LIGHT_MODE_OUTLINED
        )
        self.page.update()

    def _limpar_erro_campo(self, campo: ft.TextField) -> None:
        if campo.error is not None:
            campo.error = None
            campo.update()

    def _selecionar_sugestao_categoria(self, categoria: str) -> None:
        self.campo_categoria.value = categoria
        self.campo_categoria.error = None
        self.page.update()

    def _validar_visual_campos_obrigatorios(self) -> None:
        """Destaca visualmente os campos obrigatórios que estiverem vazios."""
        obrigatorios = (self.campo_nome, self.campo_categoria, self.campo_habitat)
        for campo in obrigatorios:
            campo.error = (
                "Campo obrigatório" if not (campo.value or "").strip() else None
            )

    def _salvar_ou_atualizar(self) -> None:
        """Envia os dados do formulário ao Controller para cadastro ou atualização."""
        nome = self.campo_nome.value or ""
        categoria = self.campo_categoria.value or ""
        habitat = self.campo_habitat.value or ""
        observacoes = self.campo_observacoes.value or ""

        self._validar_visual_campos_obrigatorios()

        if self._id_em_edicao is None:
            resultado = self.controller.cadastrar_animal(
                nome=nome,
                categoria=categoria,
                habitat=habitat,
                observacoes=observacoes,
            )
        else:
            resultado = self.controller.atualizar_animal(
                animal_id=self._id_em_edicao,
                nome=nome,
                categoria=categoria,
                habitat=habitat,
                observacoes=observacoes,
            )

        if resultado.sucesso:
            self._limpar_formulario(atualizar_pagina=False)
            self._atualizar_lista(atualizar_pagina=False)
            self._mostrar_aviso(resultado.mensagem, sucesso=True)
        else:
            self._mostrar_aviso(resultado.mensagem, sucesso=False)

        self.page.update()

    def _iniciar_edicao(self, animal: Animal) -> None:
        """Preenche o formulário com os dados do item selecionado para edição."""
        self._id_em_edicao = animal.id
        self.campo_nome.value = animal.nome
        self.campo_categoria.value = animal.categoria
        self.campo_habitat.value = animal.habitat
        self.campo_observacoes.value = animal.observacoes

        for campo in (self.campo_nome, self.campo_categoria, self.campo_habitat):
            campo.error = None

        self.titulo_formulario.value = f"Editando: {animal.nome}"
        self.subtitulo_formulario.value = "Altere os campos desejados e salve."
        self.botao_salvar.content = "Salvar Alterações"
        self.botao_limpar.content = "Cancelar"
        self.page.update()

    def _limpar_formulario(self, atualizar_pagina: bool = True) -> None:
        """Limpa os campos de texto e sai do modo de edição."""
        self._id_em_edicao = None
        self.campo_nome.value = ""
        self.campo_categoria.value = ""
        self.campo_habitat.value = ""
        self.campo_observacoes.value = ""

        for campo in (self.campo_nome, self.campo_categoria, self.campo_habitat):
            campo.error = None

        self.titulo_formulario.value = "Nova Espécie"
        self.subtitulo_formulario.value = (
            "Preencha os dados para registrar no banco SQLite."
        )
        self.botao_salvar.content = "Cadastrar"
        self.botao_limpar.content = "Limpar"

        if atualizar_pagina:
            self.page.update()

    def _confirmar_exclusao(self, animal: Animal) -> None:
        """Exibe diálogo de confirmação antes de excluir um registro."""
        if animal.id is None:
            return

        def cancelar(_: ft.ControlEvent) -> None:
            self.page.pop_dialog()

        def confirmar(_: ft.ControlEvent) -> None:
            self.page.pop_dialog()
            assert animal.id is not None
            resultado = self.controller.excluir_animal(animal.id)
            if resultado.sucesso:
                if self._id_em_edicao == animal.id:
                    self._limpar_formulario(atualizar_pagina=False)
                self._atualizar_lista(atualizar_pagina=False)
                self._mostrar_aviso(resultado.mensagem, sucesso=True)
            else:
                self._mostrar_aviso(resultado.mensagem, sucesso=False)
            self.page.update()

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar exclusão"),
            content=ft.Text(
                f"Tem certeza que deseja excluir '{animal.nome}'? Esta ação não pode ser desfeita."
            ),
            actions=[
                ft.TextButton(content="Cancelar", on_click=cancelar),
                ft.FilledButton(
                    content="Excluir",
                    icon=ft.Icons.DELETE_OUTLINE,
                    bgcolor=ft.Colors.ERROR,
                    color=ft.Colors.ON_ERROR,
                    on_click=confirmar,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.show_dialog(dialogo)

    def _atualizar_opcoes_categoria(self) -> None:
        """Mantém o dropdown de filtro sincronizado com as categorias do banco."""
        categorias = self.controller.listar_categorias()
        selecionada = self.filtro_categoria.value or "todas"

        opcoes = [ft.DropdownOption(key="todas", text="Todas")]
        opcoes.extend(ft.DropdownOption(key=cat, text=cat) for cat in categorias)
        self.filtro_categoria.options = opcoes

        chaves_validas = {opt.key for opt in opcoes}
        if selecionada not in chaves_validas:
            self.filtro_categoria.value = "todas"

    def _atualizar_lista(self, atualizar_pagina: bool = True) -> None:
        """Consulta o Controller e renderiza os cards na área de listagem."""
        self._atualizar_opcoes_categoria()

        termo = self.campo_busca.value or ""
        categoria = self.filtro_categoria.value or "todas"

        total_geral = len(self.controller.listar_animais())
        animais = self.controller.listar_animais(termo_busca=termo, categoria=categoria)

        sufixo_total = "espécie" if total_geral == 1 else "espécies"
        self.badge_total.content = ft.Text(
            f"{total_geral} {sufixo_total}",
            size=12,
            weight=ft.FontWeight.W_600,
        )

        sufixo_exibido = "registro exibido" if len(animais) == 1 else "registros exibidos"
        self.texto_contagem_lista.value = f"{len(animais)} {sufixo_exibido}"

        self.lista_animais.controls.clear()
        if not animais:
            mensagem_vazia = (
                "Nenhuma espécie cadastrada ainda.\nUse o formulário ao lado para adicionar a primeira!"
                if total_geral == 0
                else "Nenhuma espécie corresponde aos filtros informados."
            )
            self.lista_animais.controls.append(
                ft.Container(
                    padding=40,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        controls=[
                            ft.Icon(
                                ft.Icons.TRAVEL_EXPLORE_OUTLINED,
                                size=48,
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            ),
                            ft.Text(
                                mensagem_vazia,
                                text_align=ft.TextAlign.CENTER,
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            ),
                        ],
                    ),
                )
            )
        else:
            self.lista_animais.controls.extend(
                self._criar_card_animal(animal) for animal in animais
            )

        if atualizar_pagina:
            self.page.update()

    def _criar_card_animal(self, animal: Animal) -> ft.Container:
        """Constrói o Card visual para exibir um animal cadastrado."""
        detalhes: list[ft.Control] = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=10,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        expand=True,
                        controls=[
                            ft.Text(
                                animal.nome,
                                size=16,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Container(
                                content=ft.Text(
                                    animal.categoria,
                                    size=11,
                                    weight=ft.FontWeight.W_600,
                                    color=ft.Colors.ON_SECONDARY_CONTAINER,
                                ),
                                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                border_radius=ft.BorderRadius.all(16),
                                bgcolor=ft.Colors.SECONDARY_CONTAINER,
                            ),
                        ],
                    ),
                    ft.Row(
                        spacing=2,
                        controls=[
                            ft.IconButton(
                                icon=ft.Icons.EDIT_OUTLINED,
                                tooltip="Editar espécie",
                                on_click=lambda _, a=animal: self._iniciar_edicao(a),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color=ft.Colors.ERROR,
                                tooltip="Excluir espécie",
                                on_click=lambda _, a=animal: self._confirmar_exclusao(a),
                            ),
                        ],
                    ),
                ],
            ),
            ft.Row(
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        ft.Icons.TERRAIN_OUTLINED,
                        size=16,
                        color=ft.Colors.PRIMARY,
                    ),
                    ft.Text(
                        f"Habitat: {animal.habitat}",
                        size=13,
                    ),
                ],
            ),
        ]

        if animal.observacoes:
            detalhes.append(
                ft.Text(
                    animal.observacoes,
                    size=12,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                )
            )

        detalhes.append(
            ft.Text(
                f"ID #{animal.id} • Registrado em {animal.criado_em}",
                size=11,
                color=ft.Colors.ON_SURFACE_VARIANT,
            )
        )

        return ft.Container(
            padding=14,
            border_radius=ft.BorderRadius.all(12),
            bgcolor=ft.Colors.SURFACE,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            content=ft.Column(spacing=6, controls=detalhes),
        )

    def _mostrar_aviso(self, mensagem: str, sucesso: bool) -> None:
        """Exibe feedback visual ao usuário via SnackBar."""
        cor_fundo = ft.Colors.TEAL_700 if sucesso else ft.Colors.ERROR
        snackbar = ft.SnackBar(
            content=ft.Text(mensagem, color=ft.Colors.WHITE),
            bgcolor=cor_fundo,
            duration=3000,
        )
        self.page.show_dialog(snackbar)
