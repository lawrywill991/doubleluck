import sqlite3
from config import get_db_path


def add_expenditure_table() -> str:
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = """CREATE TABLE IF NOT EXISTS expenditure(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_date TEXT NOT NULL,
            item TEXT NOT NULL,
            category_id TEXT NOT NULL REFERENCES expenditure_categories(categories_id),
            unit_price REAL,
            unit TEXT,
            quantity REAL,
            amount INTEGER NOT NULL,
            account_id INTEGER NOT NULL REFERENCES account(id),
            details TEXT,
            other_description TEXT,
            confirmed TEXT NOT NULL DEFAULT 'N' CHECK (confirmed IN ('Y','N')),
            confirmed_by TEXT REFERENCES employee(employee_no),
            confirmed_at DATETIME,
            create_by TEXT NOT NULL REFERENCES employee(employee_no),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );"""
        cursor.execute(query)
        con.commit()
    return "expenditure表格已新增"


def add_expenditure_category_table() -> str:
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = """CREATE TABLE IF NOT EXISTS expenditure_categories(
                id INTEGER PRIMARY KEY,
                categories_id TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                parent_id TEXT REFERENCES expenditure_categories(categories_id),
                available TEXT NOT NULL DEFAULT 'N' CHECK (available IN('Y','N')),
                authority TEXT,
                create_by TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )"""
        cursor.execute(query)
        con.commit()
    return "expenditure_categories表格已新增"


def add_account_table() -> str:
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = """CREATE TABLE IF NOT EXISTS account(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_name TEXT NOT NULL,
        account TEXT,
        amount INTEGER NOT NULL,
        available TEXT NOT NULL DEFAULT 'Y' CHECK(available IN('Y','N')),
        last_updater TEXT NOT NULL,
        last_update_date DATETIME
        );"""
        cursor.execute(query)
        con.commit()
    return "account表格已新增"


def add_account_trigger1(table="account"):
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = f"""CREATE TRIGGER IF NOT EXISTS trg_account_update_check
            BEFORE UPDATE OF amount ON {table}
            FOR EACH ROW
            WHEN NEW.amount != OLD.amount
            BEGIN
                SELECT
                    CASE
                        WHEN NEW.last_update_date IS OLD.last_update_date
                        THEN RAISE(ABORT, 'amount update requires last_updater and last_update_date')
                    END;
                END;"""
        cursor.execute(query)
        con.commit()
    return f"{table}表格的Trigger: trg_account_update_check 建立成功"


def add_account_trigger2(table="account"):
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = f"""CREATE TRIGGER IF NOT EXISTS trg_account_updater_check
            BEFORE UPDATE OF amount ON {table}
            FOR EACH ROW
            WHEN NEW.amount != OLD.amount
            BEGIN
                SELECT
                    CASE
                        WHEN NEW.last_updater != 'admin'
                        AND NOT EXISTS (
                            SELECT 1
                            FROM employee
                            WHERE employee_no = NEW.last_updater
                            )
                        THEN RAISE(ABORT, 'Invalid last_updater')
                     END;
                END;"""
        cursor.execute(query)
        con.commit()
    return f"{table}表格的Trigger: trg_account_updater_check 建立成功"


def add_transation_categories_table():
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = """CREATE TABLE IF NOT EXISTS transaction_categories(
                id INTEGER PRIMARY KEY,
                tns_category_id TEXT NOT NULL UNIQUE,
                transaction_category TEXT NOT NULL,
                tns_eng_name TEXT NOT NULL,
                category_description TEXT NOT NULL,
                available TEXT NOT NULL DEFAULT 'N' CHECK (available IN('Y','N')),
                CategoryType TEXT NOT NULL CHECK (CategoryType IN ('Income','Expense','Transfer')),
                FinancialNature TEXT NOT NULL,
                authority TEXT,
                create_by TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )"""
        cursor.execute(query)
        con.commit()
    return "transaction_categories表格已新增"


def add_transations_table():
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = """CREATE TABLE IF NOT EXISTS transactions(
                id INTEGER PRIMARY KEY,
                transaction_date TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK(amount >0),
                tns_category_id TEXT NOT NULL REFERENCES transaction_categories(tns_category_id),
                account_id INTEGER NOT NULL REFERENCES account(id),
                from_account_id INTEGER REFERENCES account(id),
                to_account_id INTERER REFERENCES account(id),
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN('pending','confirm','voided','reversed')),
                confirmed_by TEXT REFERENCES employee(employee_no),
                confirmed_at DATETIME,
                reversal_id TEXT,
                income_id INTEGER REFERENCES income(id),
                expense_id INTEGER REFERENCES expenditure(id),
                create_by TEXT NOT NULL REFERENCES employee(employee_no),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )"""
        cursor.execute(query)
        con.commit()
    return "transactions表格已新增"


def add_transation_trigger1(table="transactions"):
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = f"""CREATE TRIGGER IF NOT EXISTS trg_transfer_check
                BEFORE INSERT ON {table}
                FOR EACH ROW
                WHEN NEW.tns_category_id = 'T17'
                BEGIN
                    SELECT
                        CASE
                            WHEN NEW.from_account_id IS NULL
                            OR NEW.to_account_id IS NULL
                            THEN RAISE(ABORT, 'Transfer requires both accounts')
                        END;
                    END;"""
        cursor.execute(query)
        con.commit()
    return f"{table}表格的Trigger: trg_account_update_check 建立成功"


def add_transation_trigger2(table="transactions"):
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = f"""CREATE TRIGGER IF NOT EXISTS trg_income_check
                BEFORE INSERT ON {table}
                FOR EACH ROW
                WHEN NEW.tns_category_id = 'T01'
                BEGIN
                    SELECT
                        CASE
                            WHEN NEW.income_id IS NULL
                            THEN RAISE(ABORT, 'Sales Revenue requires income_id')
                        END;
                    END;"""
        cursor.execute(query)
        con.commit()
    return f"{table}表格的Trigger: trg_income_check 建立成功"


def add_transation_trigger3(table="transactions"):
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = f"""CREATE TRIGGER IF NOT EXISTS trg_expense_check
                BEFORE INSERT ON {table}
                FOR EACH ROW
                WHEN  EXISTS (SELECT 1 FROM transaction_categories WHERE tns_category_id=NEW.tns_category_id AND  CategoryType = 'Expense')
                BEGIN
                    SELECT
                        CASE
                            WHEN NEW.expense_id IS NULL
                            THEN RAISE(ABORT, 'expenditure_id not found in expenditure table')
                        END;
                    END;"""
        cursor.execute(query)
        con.commit()
    return f"{table}表格的Trigger: trg_expense_check 建立成功"
