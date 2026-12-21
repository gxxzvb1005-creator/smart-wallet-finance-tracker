"""DAO for dbo.Categories."""

from app.database import get_conn
from app.domain.category import Category


class CategoryDAO:
    @staticmethod
    def _map(row) -> Category:
        return Category(
            category_id=row.CategoryId,
            user_id=row.UserId,
            category_name=row.CategoryName,
            polarity=row.Polarity,
            is_in_use=bool(getattr(row, "IsInUse", 0)),
            created_at=row.CreatedAt,
        )

    def list_by_user(self, user_id: int, polarity: str | None = None) -> list[Category]:
        cur = get_conn().cursor()
        sql = """
            SELECT
                c.CategoryId,
                c.UserId,
                c.CategoryName,
                c.Polarity,
                c.CreatedAt,
                CASE
                    WHEN EXISTS (
                        SELECT 1 FROM dbo.LedgerEntries l
                        WHERE l.CategoryId = c.CategoryId AND l.UserId = c.UserId
                    ) THEN 1 ELSE 0
                END AS IsInUse
            FROM dbo.Categories c
            WHERE c.UserId = ?
        """
        params: list = [user_id]
        if polarity:
            sql += " AND c.Polarity = ?"
            params.append(polarity)
        sql += " ORDER BY c.Polarity ASC, c.CategoryName ASC"
        cur.execute(sql, tuple(params))
        return [self._map(r) for r in cur.fetchall()]

    def get_by_id_and_user(self, category_id: int, user_id: int) -> Category | None:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT CategoryId, UserId, CategoryName, Polarity, CreatedAt, 0 AS IsInUse
            FROM dbo.Categories
            WHERE CategoryId = ? AND UserId = ?
            """,
            (category_id, user_id),
        )
        row = cur.fetchone()
        return self._map(row) if row else None

    def exists_by_name_and_polarity(
        self,
        user_id: int,
        category_name: str,
        polarity: str,
        exclude_id: int | None = None,
    ) -> bool:
        cur = get_conn().cursor()
        sql = """
            SELECT TOP 1 1 FROM dbo.Categories
            WHERE UserId = ? AND LOWER(CategoryName) = LOWER(?) AND Polarity = ?
        """
        params: list = [user_id, category_name, polarity]
        if exclude_id is not None:
            sql += " AND CategoryId <> ?"
            params.append(exclude_id)
        cur.execute(sql, tuple(params))
        return cur.fetchone() is not None

    def is_referenced(self, category_id: int, user_id: int) -> bool:
        cur = get_conn().cursor()
        cur.execute(
            "SELECT TOP 1 1 FROM dbo.LedgerEntries WHERE CategoryId = ? AND UserId = ?",
            (category_id, user_id),
        )
        return cur.fetchone() is not None

    def create(self, user_id: int, category_name: str, polarity: str) -> Category:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO dbo.Categories (UserId, CategoryName, Polarity)
                OUTPUT INSERTED.CategoryId, INSERTED.CreatedAt
                VALUES (?, ?, ?)
                """,
                (user_id, category_name, polarity),
            )
            ins = cur.fetchone()
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        return Category(ins.CategoryId, user_id, category_name, polarity, False, ins.CreatedAt)

    def rename(self, category_id: int, user_id: int, category_name: str) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                "UPDATE dbo.Categories SET CategoryName = ? WHERE CategoryId = ? AND UserId = ?",
                (category_name, category_id, user_id),
            )
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise

    def delete(self, category_id: int, user_id: int) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                "DELETE FROM dbo.Categories WHERE CategoryId = ? AND UserId = ?",
                (category_id, user_id),
            )
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise
