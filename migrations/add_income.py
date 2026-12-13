import sqlite3
from config import get_db_path


def add_incomes_table() -> str:
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = """CREATE TABLE IF NOT EXISTS income(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    income_date TEXT NOT NULL,
                    income_from TEXT NOT NULL, --這個存匯款人(客戶id、員工id...等)
                    income_account TEXT , --這個存入賬帳戶末五碼(現金則不需要輸入)
                    tns_category_id TEXT NOT NULL REFERENCES transaction_categories(tns_category_id),
                    amount INTEGER NOT NULL,
                    account_id INTEGER NOT NULL REFERENCES account(id),
                    description TEXT NOT NULL, -- 這個存這筆入帳的一些資訊(例如訂單號碼、員工罰款...等)
                    confirmed TEXT NOT NULL DEFAULT 'N' CHECK (confirmed IN ('Y','N')),
                    confirmed_by TEXT REFERENCES employee(employee_no),
                    confirmed_at DATETIME,
                    create_by TEXT NOT NULL REFERENCES employee(employee_no),
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    );"""
        cursor.execute(query)
        con.commit()
    return "income表格已新增"


def add_incometype_trigger1(table="income"):
    database = get_db_path()
    with sqlite3.connect(database) as con:
        cursor = con.cursor()
        query = f"""
            CREATE TRIGGER IF NOT EXISTS trg_income_category_check
            BEFORE INSERT ON {table}
            FOR EACH ROW
            BEGIN
                SELECT CASE
                    WHEN NOT EXISTS (
                    SELECT 1
                    FROM transaction_categories
                    WHERE tns_category_id = NEW.tns_category_id
                          AND CategoryType = 'Income'
                          AND available = 'Y'
                    )
                THEN RAISE(ABORT, 'tns_category_id must be an Income Type')
                END;
            END;
            """
        cursor.execute(query)
        con.commit()
    return f"{table}表格的Trigger: trg_income_category_check 建立成功"
