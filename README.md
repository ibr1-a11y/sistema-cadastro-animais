# Registro de Animais e Espécies (MVC)

Sistema completo de cadastro de animais/espécies desenvolvido em **Python**, **Flet** e **SQLite**, organizado no padrão **MVC (Model-View-Controller)**.

## Estrutura do Projeto

- `models/animal_model.py`: Conexão com o banco SQLite (`data/animais.db`) e operações CRUD (`inserir`, `listar`, `buscar_por_id`, `existe_nome`, `atualizar`, `excluir`, `listar_categorias`).
- `controllers/animal_controller.py`: Validação de campos obrigatórios, bloqueio de nomes duplicados e mediação entre View e Model.
- `views/animal_view.py`: Interface visual Flet em dois painéis (formulário à esquerda + busca, filtro por categoria e cards à direita), tema claro/escuro, diálogo de confirmação de exclusão e `SnackBar`.
- `main.py`: Ponto de entrada da aplicação.
- `tests/`: Testes unitários do Model/Controller e teste de fluxo da View.

## Como Executar

```powershell
cd C:\Users\Aluno\.gemini\antigravity\scratch\cadastro_animais
.\venv\Scripts\python.exe main.py
```

## Como Rodar os Testes

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```
<img width="1600" height="900" alt="image" src="https://github.com/user-attachments/assets/8c563cad-7f27-484a-af45-08bc7f8b96ee" />
