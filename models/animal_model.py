from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator


@dataclass(slots=True)
class Animal:
    """Representa um registro de animal ou espécie no sistema."""

    id: int | None
    nome: str
    categoria: str
    habitat: str
    observacoes: str = ""
    criado_em: str = ""


class AnimalModel:
    """Camada Model responsável pela conexão e operações no banco SQLite."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            base_dir = Path(__file__).resolve().parent.parent
            db_path = base_dir / "data" / "animais.db"

        self.db_path = str(db_path)
        self._memory_conn: sqlite3.Connection | None = None

        if self.db_path == ":memory:":
            self._memory_conn = sqlite3.connect(":memory:")
            self._memory_conn.row_factory = sqlite3.Row
        else:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self._criar_tabela()

    @contextmanager
    def _conexao(self) -> Iterator[sqlite3.Connection]:
        """Fornece uma conexão SQLite com commit/rollback automático."""
        if self._memory_conn is not None:
            try:
                yield self._memory_conn
                self._memory_conn.commit()
            except Exception:
                self._memory_conn.rollback()
                raise
            return

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _criar_tabela(self) -> None:
        """Cria a tabela de animais caso ela ainda não exista."""
        with self._conexao() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS animais (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    habitat TEXT NOT NULL,
                    observacoes TEXT NOT NULL DEFAULT '',
                    criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
                )
                """
            )

    @staticmethod
    def _row_to_animal(row: sqlite3.Row) -> Animal:
        return Animal(
            id=row["id"],
            nome=row["nome"],
            categoria=row["categoria"],
            habitat=row["habitat"],
            observacoes=row["observacoes"],
            criado_em=row["criado_em"],
        )

    def inserir(
        self,
        nome: str,
        categoria: str,
        habitat: str,
        observacoes: str = "",
    ) -> Animal:
        """Insere um novo animal no banco de dados e retorna o registro criado."""
        with self._conexao() as conn:
            cursor = conn.execute(
                """
                INSERT INTO animais (nome, categoria, habitat, observacoes)
                VALUES (?, ?, ?, ?)
                """,
                (nome, categoria, habitat, observacoes),
            )
            novo_id = cursor.lastrowid
            row = conn.execute(
                "SELECT id, nome, categoria, habitat, observacoes, criado_em FROM animais WHERE id = ?",
                (novo_id,),
            ).fetchone()
            assert row is not None
            return self._row_to_animal(row)

    def listar(self, termo_busca: str = "", categoria: str = "") -> list[Animal]:
        """Lista os animais cadastrados, com filtros opcionais por texto e categoria."""
        condicoes: list[str] = []
        parametros: list[str] = []

        termo = termo_busca.strip().lower()
        if termo:
            like = f"%{termo}%"
            condicoes.append(
                "(LOWER(nome) LIKE ? OR LOWER(categoria) LIKE ? OR LOWER(habitat) LIKE ? OR LOWER(observacoes) LIKE ?)"
            )
            parametros.extend([like, like, like, like])

        cat = categoria.strip().lower()
        if cat and cat != "todas":
            condicoes.append("LOWER(TRIM(categoria)) = ?")
            parametros.append(cat)

        where_sql = f"WHERE {' AND '.join(condicoes)}" if condicoes else ""
        query = (
            "SELECT id, nome, categoria, habitat, observacoes, criado_em "
            f"FROM animais {where_sql} ORDER BY id DESC"
        )

        with self._conexao() as conn:
            rows = conn.execute(query, parametros).fetchall()
            return [self._row_to_animal(row) for row in rows]

    def buscar_por_id(self, animal_id: int) -> Animal | None:
        """Retorna um animal pelo ID ou None se não encontrado."""
        with self._conexao() as conn:
            row = conn.execute(
                "SELECT id, nome, categoria, habitat, observacoes, criado_em FROM animais WHERE id = ?",
                (animal_id,),
            ).fetchone()
            return self._row_to_animal(row) if row is not None else None

    def existe_nome(self, nome: str, ignorar_id: int | None = None) -> bool:
        """Verifica se já existe um animal com o mesmo nome (case-insensitive)."""
        query = "SELECT 1 FROM animais WHERE LOWER(TRIM(nome)) = LOWER(TRIM(?))"
        parametros: list[object] = [nome]
        if ignorar_id is not None:
            query += " AND id != ?"
            parametros.append(ignorar_id)

        with self._conexao() as conn:
            return conn.execute(query, parametros).fetchone() is not None

    def atualizar(
        self,
        animal_id: int,
        nome: str,
        categoria: str,
        habitat: str,
        observacoes: str = "",
    ) -> Animal | None:
        """Atualiza os dados de um animal existente."""
        with self._conexao() as conn:
            cursor = conn.execute(
                """
                UPDATE animais
                SET nome = ?, categoria = ?, habitat = ?, observacoes = ?
                WHERE id = ?
                """,
                (nome, categoria, habitat, observacoes, animal_id),
            )
            if cursor.rowcount == 0:
                return None

            row = conn.execute(
                "SELECT id, nome, categoria, habitat, observacoes, criado_em FROM animais WHERE id = ?",
                (animal_id,),
            ).fetchone()
            return self._row_to_animal(row) if row is not None else None

    def excluir(self, animal_id: int) -> bool:
        """Remove um animal pelo ID e retorna True se algum registro foi excluído."""
        with self._conexao() as conn:
            cursor = conn.execute("DELETE FROM animais WHERE id = ?", (animal_id,))
            return cursor.rowcount > 0

    def listar_categorias(self) -> list[str]:
        """Retorna as categorias distintas cadastradas em ordem alfabética."""
        with self._conexao() as conn:
            rows = conn.execute(
                "SELECT DISTINCT TRIM(categoria) AS categoria FROM animais ORDER BY LOWER(TRIM(categoria)) ASC"
            ).fetchall()
            return [row["categoria"] for row in rows if row["categoria"]]

    def fechar(self) -> None:
        """Fecha a conexão em memória, caso utilizada."""
        if self._memory_conn is not None:
            self._memory_conn.close()
            self._memory_conn = None
