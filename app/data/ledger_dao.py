"""DAO for dbo.LedgerEntries."""

from datetime import date
from decimal import Decimal
from app.database import get_conn
from app.domain.ledger_entry import LedgerEntry


class LedgerDAO:
    @staticmethod
    def _map(row) -> LedgerEntry:
        entry_dt = row.EntryDate
        if hasattr(entry_dt, "date"):
            entry_dt = entry_dt.date()
        return LedgerEntry(
            entry_id=row.EntryId,
            user_id=row.UserId,
            wallet_id=row.WalletId,
            wallet_name=row.WalletName,
            category_id=row.CategoryId,
            category_name=row.CategoryName,
            polarity=row.Polarity,
            amount=Decimal(str(row.Amount)),
            entry_date=entry_dt,
            note=row.Note,
            created_at=row.CreatedAt,
            updated_at=row.UpdatedAt,
        )

    def list_filtered(
        self,
        user_id: int,
        start_date: date | None = None,
        end_date_exclusive: date | None = None,
        polarity: str | None = None,
        wallet_id: int | None = None,
        category_id: int | None = None,
    ) -> list[LedgerEntry]:
        cur = get_conn().cursor()
        sql = """
            SELECT
                l.EntryId, l.UserId, l.WalletId, w.WalletName,
                l.CategoryId, c.CategoryName, l.Polarity,
                l.Amount, l.EntryDate, l.Note, l.CreatedAt, l.UpdatedAt
            FROM dbo.LedgerEntries l
            INNER JOIN dbo.Wallets w ON w.WalletId = l.WalletId AND w.UserId = l.UserId
            INNER JOIN dbo.Categories c ON c.CategoryId = l.CategoryId AND c.UserId = l.UserId
            WHERE l.UserId = ?
        """
        params: list = [user_id]
        if start_date is not None:
            sql += " AND l.EntryDate >= ?"
            params.append(start_date)
        if end_date_exclusive is not None:
            sql += " AND l.EntryDate < ?"
            params.append(end_date_exclusive)
        if polarity:
            sql += " AND l.Polarity = ?"
            params.append(polarity)
        if wallet_id is not None:
            sql += " AND l.WalletId = ?"
            params.append(wallet_id)
        if category_id is not None:
            sql += " AND l.CategoryId = ?"
            params.append(category_id)
        sql += " ORDER BY l.EntryDate DESC, l.EntryId DESC"
        cur.execute(sql, tuple(params))
        return [self._map(r) for r in cur.fetchall()]

    def list_recent(self, user_id: int, limit: int = 5) -> list[LedgerEntry]:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT TOP (?)
                l.EntryId, l.UserId, l.WalletId, w.WalletName,
                l.CategoryId, c.CategoryName, l.Polarity,
                l.Amount, l.EntryDate, l.Note, l.CreatedAt, l.UpdatedAt
            FROM dbo.LedgerEntries l
            INNER JOIN dbo.Wallets w ON w.WalletId = l.WalletId AND w.UserId = l.UserId
            INNER JOIN dbo.Categories c ON c.CategoryId = l.CategoryId AND c.UserId = l.UserId
            WHERE l.UserId = ?
            ORDER BY l.EntryDate DESC, l.EntryId DESC
            """,
            (limit, user_id),
        )
        return [self._map(r) for r in cur.fetchall()]

    def get_by_id_and_user(self, entry_id: int, user_id: int) -> LedgerEntry | None:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT
                l.EntryId, l.UserId, l.WalletId, w.WalletName,
                l.CategoryId, c.CategoryName, l.Polarity,
                l.Amount, l.EntryDate, l.Note, l.CreatedAt, l.UpdatedAt
            FROM dbo.LedgerEntries l
            INNER JOIN dbo.Wallets w ON w.WalletId = l.WalletId AND w.UserId = l.UserId
            INNER JOIN dbo.Categories c ON c.CategoryId = l.CategoryId AND c.UserId = l.UserId
            WHERE l.EntryId = ? AND l.UserId = ?
            """,
            (entry_id, user_id),
        )
        row = cur.fetchone()
        return self._map(row) if row else None

    def get_period_totals(self, user_id: int, start_date: date, end_date_exclusive: date) -> dict[str, Decimal]:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT Polarity, COALESCE(SUM(Amount), 0) AS TotalAmount
            FROM dbo.LedgerEntries
            WHERE UserId = ? AND EntryDate >= ? AND EntryDate < ?
            GROUP BY Polarity
            """,
            (user_id, start_date, end_date_exclusive),
        )
        totals = {"Income": Decimal("0.00"), "Expense": Decimal("0.00")}
        for row in cur.fetchall():
            totals[row.Polarity] = Decimal(str(row.TotalAmount))
        return totals

    def get_category_breakdown(self, user_id: int, start_date: date, end_date_exclusive: date) -> list[dict]:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT c.CategoryId, c.CategoryName, l.Polarity, COUNT(*) AS EntryCount, SUM(l.Amount) AS TotalAmount
            FROM dbo.LedgerEntries l
            INNER JOIN dbo.Categories c ON c.CategoryId = l.CategoryId AND c.UserId = l.UserId
            WHERE l.UserId = ? AND l.EntryDate >= ? AND l.EntryDate < ?
            GROUP BY c.CategoryId, c.CategoryName, l.Polarity
            ORDER BY l.Polarity ASC, TotalAmount DESC, c.CategoryName ASC
            """,
            (user_id, start_date, end_date_exclusive),
        )
        return [
            {
                "category_id": r.CategoryId,
                "category_name": r.CategoryName,
                "polarity": r.Polarity,
                "entry_count": int(r.EntryCount),
                "total_amount": Decimal(str(r.TotalAmount)),
            }
            for r in cur.fetchall()
        ]

    def get_wallet_period_summary(self, user_id: int, start_date: date, end_date_exclusive: date) -> list[dict]:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT
                w.WalletName,
                w.WalletType,
                COALESCE(SUM(CASE WHEN l.Polarity = 'Income' THEN l.Amount ELSE 0 END), 0) AS Inflow,
                COALESCE(SUM(CASE WHEN l.Polarity = 'Expense' THEN l.Amount ELSE 0 END), 0) AS Outflow
            FROM dbo.Wallets w
            LEFT JOIN dbo.LedgerEntries l
                ON l.WalletId = w.WalletId
               AND l.UserId = w.UserId
               AND l.EntryDate >= ?
               AND l.EntryDate < ?
            WHERE w.UserId = ?
            GROUP BY w.WalletName, w.WalletType
            ORDER BY w.WalletName ASC
            """,
            (start_date, end_date_exclusive, user_id),
        )
        return [
            {
                "wallet_name": r.WalletName,
                "wallet_type": r.WalletType,
                "inflow": Decimal(str(r.Inflow)),
                "outflow": Decimal(str(r.Outflow)),
            }
            for r in cur.fetchall()
        ]

    def get_annual_trend(self, user_id: int, year: int) -> list[dict]:
        cur = get_conn().cursor()
        start_date = date(year, 1, 1)
        end_exclusive = date(year + 1, 1, 1)
        cur.execute(
            """
            SELECT MONTH(EntryDate) AS EntryMonth, Polarity, SUM(Amount) AS TotalAmount
            FROM dbo.LedgerEntries
            WHERE UserId = ? AND EntryDate >= ? AND EntryDate < ?
            GROUP BY MONTH(EntryDate), Polarity
            """,
            (user_id, start_date, end_exclusive),
        )
        buckets = {m: {"Income": Decimal("0.00"), "Expense": Decimal("0.00")} for m in range(1, 13)}
        for r in cur.fetchall():
            buckets[int(r.EntryMonth)][r.Polarity] = Decimal(str(r.TotalAmount))
        return [{"month": m, "income": buckets[m]["Income"], "expense": buckets[m]["Expense"]} for m in range(1, 13)]

    def create(
        self,
        user_id: int,
        wallet_id: int,
        category_id: int,
        polarity: str,
        amount: Decimal,
        entry_date: date,
        note: str | None,
    ) -> LedgerEntry:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO dbo.LedgerEntries
                    (UserId, WalletId, CategoryId, Polarity, Amount, EntryDate, Note)
                OUTPUT INSERTED.EntryId, INSERTED.CreatedAt, INSERTED.UpdatedAt
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, wallet_id, category_id, polarity, amount, entry_date, note),
            )
            ins = cur.fetchone()
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        return LedgerEntry(
            entry_id=ins.EntryId,
            user_id=user_id,
            wallet_id=wallet_id,
            wallet_name="",
            category_id=category_id,
            category_name="",
            polarity=polarity,
            amount=amount,
            entry_date=entry_date,
            note=note,
            created_at=ins.CreatedAt,
            updated_at=ins.UpdatedAt,
        )

    def update(
        self,
        entry_id: int,
        user_id: int,
        wallet_id: int,
        category_id: int,
        polarity: str,
        amount: Decimal,
        entry_date: date,
        note: str | None,
    ) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                UPDATE dbo.LedgerEntries
                SET WalletId = ?, CategoryId = ?, Polarity = ?, Amount = ?, EntryDate = ?, Note = ?, UpdatedAt = SYSUTCDATETIME()
                WHERE EntryId = ? AND UserId = ?
                """,
                (wallet_id, category_id, polarity, amount, entry_date, note, entry_id, user_id),
            )
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise

    def delete(self, entry_id: int, user_id: int) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM dbo.LedgerEntries WHERE EntryId = ? AND UserId = ?", (entry_id, user_id))
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise
