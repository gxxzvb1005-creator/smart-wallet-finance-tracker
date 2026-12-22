-- PocketVault (Simplified SQL Server Schema)
-- Two clean tables: Users and Entries

IF OBJECT_ID(N'dbo.Users', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Users (
        UserId        INT IDENTITY(1,1) PRIMARY KEY,
        DisplayName   NVARCHAR(100) NOT NULL,
        Email         NVARCHAR(255) NOT NULL UNIQUE,
        PasswordHash  NVARCHAR(255) NOT NULL,
        CreatedAt     DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
    );
END;
GO

IF OBJECT_ID(N'dbo.Entries', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Entries (
        EntryId     INT IDENTITY(1,1) PRIMARY KEY,
        UserId      INT           NOT NULL FOREIGN KEY REFERENCES dbo.Users(UserId),
        Title       NVARCHAR(100) NOT NULL,
        WalletType  VARCHAR(20)   NOT NULL CHECK (WalletType IN ('Cash', 'Bank', 'Card')),
        EntryType   VARCHAR(10)   NOT NULL CHECK (EntryType IN ('Income', 'Expense')),
        Amount      DECIMAL(12,2) NOT NULL CHECK (Amount > 0),
        EntryDate   DATE          NOT NULL,
        CreatedAt   DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
    );
END;
GO
