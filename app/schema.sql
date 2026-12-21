-- Smart Wallet & Personal Budget Tracker (SmartWalletFinanceDB)
-- Idempotent SQL Server DDL Schema

IF OBJECT_ID(N'dbo.Users', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Users (
        UserId        INT IDENTITY(1,1) NOT NULL,
        DisplayName   NVARCHAR(100)     NOT NULL,
        Email         NVARCHAR(255)     NOT NULL,
        PasswordHash  NVARCHAR(255)     NOT NULL,
        CreatedAt     DATETIME2(0)      NOT NULL CONSTRAINT DF_Users_CreatedAt DEFAULT SYSUTCDATETIME(),
        CONSTRAINT PK_Users PRIMARY KEY CLUSTERED (UserId),
        CONSTRAINT UQ_Users_Email UNIQUE (Email)
    );
END;
GO

IF OBJECT_ID(N'dbo.Wallets', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Wallets (
        WalletId        INT IDENTITY(1,1) NOT NULL,
        UserId          INT               NOT NULL,
        WalletName      NVARCHAR(50)      NOT NULL,
        WalletType      VARCHAR(20)       NOT NULL,
        OpeningBalance  DECIMAL(12,2)     NOT NULL CONSTRAINT DF_Wallets_Opening DEFAULT 0.00,
        CreatedAt       DATETIME2(0)      NOT NULL CONSTRAINT DF_Wallets_CreatedAt DEFAULT SYSUTCDATETIME(),
        CONSTRAINT PK_Wallets PRIMARY KEY CLUSTERED (WalletId),
        CONSTRAINT FK_Wallets_Users FOREIGN KEY (UserId)
            REFERENCES dbo.Users (UserId) ON DELETE NO ACTION,
        CONSTRAINT CK_Wallets_Type CHECK (WalletType IN ('Cash', 'Bank', 'Card')),
        CONSTRAINT CK_Wallets_Opening CHECK (OpeningBalance >= 0),
        CONSTRAINT UQ_Wallets_User_Name UNIQUE (UserId, WalletName)
    );
END;
GO

IF OBJECT_ID(N'dbo.Categories', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Categories (
        CategoryId    INT IDENTITY(1,1) NOT NULL,
        UserId        INT               NOT NULL,
        CategoryName  NVARCHAR(50)      NOT NULL,
        Polarity      VARCHAR(10)       NOT NULL,
        CreatedAt     DATETIME2(0)      NOT NULL CONSTRAINT DF_Categories_CreatedAt DEFAULT SYSUTCDATETIME(),
        CONSTRAINT PK_Categories PRIMARY KEY CLUSTERED (CategoryId),
        CONSTRAINT FK_Categories_Users FOREIGN KEY (UserId)
            REFERENCES dbo.Users (UserId) ON DELETE NO ACTION,
        CONSTRAINT CK_Categories_Polarity CHECK (Polarity IN ('Income', 'Expense')),
        CONSTRAINT UQ_Categories_User_Name_Polarity UNIQUE (UserId, CategoryName, Polarity)
    );
END;
GO

IF OBJECT_ID(N'dbo.LedgerEntries', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.LedgerEntries (
        EntryId      INT IDENTITY(1,1) NOT NULL,
        UserId       INT               NOT NULL,
        WalletId     INT               NOT NULL,
        CategoryId   INT               NOT NULL,
        Polarity     VARCHAR(10)       NOT NULL,
        Amount       DECIMAL(12,2)     NOT NULL,
        EntryDate    DATE              NOT NULL,
        Note         NVARCHAR(250)     NULL,
        CreatedAt    DATETIME2(0)      NOT NULL CONSTRAINT DF_Ledger_CreatedAt DEFAULT SYSUTCDATETIME(),
        UpdatedAt    DATETIME2(0)      NOT NULL CONSTRAINT DF_Ledger_UpdatedAt DEFAULT SYSUTCDATETIME(),
        CONSTRAINT PK_LedgerEntries PRIMARY KEY CLUSTERED (EntryId),
        CONSTRAINT FK_Ledger_Users FOREIGN KEY (UserId)
            REFERENCES dbo.Users (UserId) ON DELETE NO ACTION,
        CONSTRAINT FK_Ledger_Wallets FOREIGN KEY (WalletId)
            REFERENCES dbo.Wallets (WalletId) ON DELETE NO ACTION,
        CONSTRAINT FK_Ledger_Categories FOREIGN KEY (CategoryId)
            REFERENCES dbo.Categories (CategoryId) ON DELETE NO ACTION,
        CONSTRAINT CK_Ledger_Polarity CHECK (Polarity IN ('Income', 'Expense')),
        CONSTRAINT CK_Ledger_Amount CHECK (Amount > 0)
    );
END;
GO

IF OBJECT_ID(N'dbo.MonthlyCaps', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.MonthlyCaps (
        CapId      INT IDENTITY(1,1) NOT NULL,
        UserId     INT               NOT NULL,
        CapYear    SMALLINT          NOT NULL,
        CapMonth   TINYINT           NOT NULL,
        CapAmount  DECIMAL(12,2)     NOT NULL,
        CreatedAt  DATETIME2(0)      NOT NULL CONSTRAINT DF_Caps_CreatedAt DEFAULT SYSUTCDATETIME(),
        UpdatedAt  DATETIME2(0)      NOT NULL CONSTRAINT DF_Caps_UpdatedAt DEFAULT SYSUTCDATETIME(),
        CONSTRAINT PK_MonthlyCaps PRIMARY KEY CLUSTERED (CapId),
        CONSTRAINT FK_Caps_Users FOREIGN KEY (UserId)
            REFERENCES dbo.Users (UserId) ON DELETE NO ACTION,
        CONSTRAINT CK_Caps_Year CHECK (CapYear BETWEEN 2000 AND 2100),
        CONSTRAINT CK_Caps_Month CHECK (CapMonth BETWEEN 1 AND 12),
        CONSTRAINT CK_Caps_Amount CHECK (CapAmount > 0),
        CONSTRAINT UQ_Caps_User_Period UNIQUE (UserId, CapYear, CapMonth)
    );
END;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = N'IX_Ledger_User_Date' AND object_id = OBJECT_ID(N'dbo.LedgerEntries')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Ledger_User_Date
        ON dbo.LedgerEntries (UserId, EntryDate DESC)
        INCLUDE (Polarity, Amount, WalletId, CategoryId);
END;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = N'IX_Ledger_User_Wallet' AND object_id = OBJECT_ID(N'dbo.LedgerEntries')
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Ledger_User_Wallet
        ON dbo.LedgerEntries (UserId, WalletId)
        INCLUDE (Polarity, Amount);
END;
GO
