"""DAO for dbo.Wallets with dynamic balance aggregation."""

from decimal import Decimal
from app.database import get_conn
from app.domain.wallet import Wallet


class WalletDAO:
    def list_with_balances(self, user_id: int) -> list[Wallet]:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT
                w.WalletId,
                w.UserId,
                w.WalletName,
                w.WalletType,
                w.OpeningBalance,
                w.CreatedAt,
                COALESCE(SUM(CASE WHEN l.Polarity = 'Income' THEN l.Amount ELSE 0 END), 0) AS TotalIncome,
                COALESCE(SUM(CASE WHEN l.Polarity = 'Expense' THEN l.Amount ELSE 0 END), 0) AS TotalExpense,
                COUNT(l.EntryId) AS EntryCount
            FROM dbo.Wallets w
            LEFT JOIN dbo.LedgerEntries l
                ON l.WalletId = w.WalletId AND l.UserId = w.UserId
            WHERE w.UserId = ?
            GROUP BY w.WalletId, w.UserId, w.WalletName, w.WalletType, w.OpeningBalance, w.CreatedAt
            ORDER BY w.WalletName ASC
            """,
            (user_id,),
        )
        wallets: list[Wallet] = []
        for row in cur.fetchall():
            opening = Decimal(str(row.OpeningBalance))
            inc = Decimal(str(row.TotalIncome))
            exp = Decimal(str(row.TotalExpense))
            wallets.append(
                Wallet(
                    wallet_id=row.WalletId,
                    user_id=row.UserId,
                    wallet_name=row.WalletName,
                    wallet_type=row.WalletType,
                    opening_balance=opening,
                    current_balance=opening + inc - exp,
                    total_income=inc,
                    total_expense=exp,
                    is_in_use=row.EntryCount > 0,
                    created_at=row.CreatedAt,
                )
            )
        return wallets

    def get_by_id_and_user(self, wallet_id: int, user_id: int) -> Wallet | None:
        cur = get_conn().cursor()
        cur.execute(
            """
            SELECT WalletId, UserId, WalletName, WalletType, OpeningBalance, CreatedAt
            FROM dbo.Wallets
            WHERE WalletId = ? AND UserId = ?
            """,
            (wallet_id, user_id),
        )
        row = cur.fetchone()
        if not row:
            return None
        opening = Decimal(str(row.OpeningBalance))
        return Wallet(
            wallet_id=row.WalletId,
            user_id=row.UserId,
            wallet_name=row.WalletName,
            wallet_type=row.WalletType,
            opening_balance=opening,
            current_balance=opening,
            created_at=row.CreatedAt,
        )

    def exists_by_name(self, user_id: int, wallet_name: str, exclude_id: int | None = None) -> bool:
        cur = get_conn().cursor()
        sql = "SELECT TOP 1 1 FROM dbo.Wallets WHERE UserId = ? AND LOWER(WalletName) = LOWER(?)"
        params: list = [user_id, wallet_name]
        if exclude_id is not None:
            sql += " AND WalletId <> ?"
            params.append(exclude_id)
        cur.execute(sql, tuple(params))
        return cur.fetchone() is not None

    def is_referenced(self, wallet_id: int, user_id: int) -> bool:
        cur = get_conn().cursor()
        cur.execute(
            "SELECT TOP 1 1 FROM dbo.LedgerEntries WHERE WalletId = ? AND UserId = ?",
            (wallet_id, user_id),
        )
        return cur.fetchone() is not None

    def create(self, user_id: int, wallet_name: str, wallet_type: str, opening_balance: Decimal) -> Wallet:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO dbo.Wallets (UserId, WalletName, WalletType, OpeningBalance)
                OUTPUT INSERTED.WalletId, INSERTED.CreatedAt
                VALUES (?, ?, ?, ?)
                """,
                (user_id, wallet_name, wallet_type, opening_balance),
            )
            ins = cur.fetchone()
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        return Wallet(
            wallet_id=ins.WalletId,
            user_id=user_id,
            wallet_name=wallet_name,
            wallet_type=wallet_type,
            opening_balance=opening_balance,
            current_balance=opening_balance,
            created_at=ins.CreatedAt,
        )

    def update(
        self,
        wallet_id: int,
        user_id: int,
        wallet_name: str,
        wallet_type: str,
        opening_balance: Decimal,
    ) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                UPDATE dbo.Wallets
                SET WalletName = ?, WalletType = ?, OpeningBalance = ?
                WHERE WalletId = ? AND UserId = ?
                """,
                (wallet_name, wallet_type, opening_balance, wallet_id, user_id),
            )
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise

    def delete(self, wallet_id: int, user_id: int) -> bool:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM dbo.Wallets WHERE WalletId = ? AND UserId = ?", (wallet_id, user_id))
            ok = cur.rowcount > 0
            conn.commit()
            return ok
        except Exception:
            conn.rollback()
            raise
