"""DAO for dbo.MonthlyCaps."""

from decimal import Decimal
from app.database import get_conn


class CapDAO:
    def get_by_period(self, user_id: int, year: int, month: int) -> dict | None:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT CapId, CapYear, CapMonth, CapAmount
            FROM dbo.MonthlyCaps
            WHERE UserId = ? AND CapYear = ? AND CapMonth = ?
            """,
            (user_id, year, month),
        )
        row = cur.fetchone()
        if not row:
            return None
        return {
            "cap_id": row.CapId,
            "cap_year": int(row.CapYear),
            "cap_month": int(row.CapMonth),
            "cap_amount": Decimal(str(row.CapAmount)),
        }

    def list_by_user(self, user_id: int) -> list[dict]:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT CapId, CapYear, CapMonth, CapAmount
            FROM dbo.MonthlyCaps
            WHERE UserId = ?
            ORDER BY CapYear DESC, CapMonth DESC
            """,
            (user_id,),
        )
        return [
            {
                "cap_id": r.CapId,
                "cap_year": int(r.CapYear),
                "cap_month": int(r.CapMonth),
                "cap_amount": Decimal(str(r.CapAmount)),
            }
            for r in cur.fetchall()
        ]

    def upsert(self, user_id: int, year: int, month: int, cap_amount: Decimal) -> int:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                UPDATE dbo.MonthlyCaps
                SET CapAmount = ?, UpdatedAt = SYSUTCDATETIME()
                OUTPUT INSERTED.CapId
                WHERE UserId = ? AND CapYear = ? AND CapMonth = ?
                """,
                (cap_amount, user_id, year, month),
            )
            row = cur.fetchone()
            if row is None:
                cur.execute(
                    """
                    INSERT INTO dbo.MonthlyCaps (UserId, CapYear, CapMonth, CapAmount)
                    OUTPUT INSERTED.CapId
                    VALUES (?, ?, ?, ?)
                    """,
                    (user_id, year, month, cap_amount),
                )
                row = cur.fetchone()
            conn.commit()
            return int(row.CapId)
        except Exception:
            conn.rollback()
            raise

    def delete(self, cap_id: int, user_id: int) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM dbo.MonthlyCaps WHERE CapId = ? AND UserId = ?", (cap_id, user_id))
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise
