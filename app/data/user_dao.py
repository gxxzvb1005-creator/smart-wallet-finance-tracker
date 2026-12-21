"""DAO for dbo.Users."""

from app.database import get_conn
from app.domain.user import User


class UserDAO:
    @staticmethod
    def _map(row) -> User:
        return User(
            user_id=row.UserId,
            display_name=row.DisplayName,
            email=row.Email,
            password_hash=row.PasswordHash,
            created_at=row.CreatedAt,
        )

    def get_by_email(self, email: str) -> User | None:
        cur = get_conn().cursor()
        cur.execute(
            "SELECT UserId, DisplayName, Email, PasswordHash, CreatedAt FROM dbo.Users WHERE Email = ?",
            (email,),
        )
        row = cur.fetchone()
        return self._map(row) if row else None

    def get_by_id(self, user_id: int) -> User | None:
        cur = get_conn().cursor()
        cur.execute(
            "SELECT UserId, DisplayName, Email, PasswordHash, CreatedAt FROM dbo.Users WHERE UserId = ?",
            (user_id,),
        )
        row = cur.fetchone()
        return self._map(row) if row else None

    def create(self, display_name: str, email: str, password_hash: str) -> User:
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO dbo.Users (DisplayName, Email, PasswordHash)
                OUTPUT INSERTED.UserId, INSERTED.CreatedAt
                VALUES (?, ?, ?)
                """,
                (display_name, email, password_hash),
            )
            ins = cur.fetchone()
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        return User(ins.UserId, display_name, email, password_hash, ins.CreatedAt)
