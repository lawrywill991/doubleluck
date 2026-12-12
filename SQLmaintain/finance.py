import sqlite3
import traceback
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo
from config import get_db_path


class ExpenditureCRUD:
    @staticmethod
    def insert_expenditure(
        expense_date,
        item,
        category_id,
        amount: int,
        account_id,
        create_by,
        unit_price=None,
        unit=None,
        quantity=None,
        details=None,
        other_description=None,
    ) -> tuple[bool, str]:
        database = get_db_path()
        try:
            # 日期格式不對會丟出 ValueError；順便補零成 YYYY-MM-DD
            expense_date = datetime.strptime(expense_date, "%Y-%m-%d").strftime(
                "%Y-%m-%d"
            )
        except ValueError:
            return False, "支出日期格式須為YYYY-MM-DD"
        if amount <= 0:
            return False, "支出金額需大於0"
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                if create_by != "admin":
                    query = "SELECT 1 FROM employee WHERE employee_no=?"
                    cursor.execute(query, (create_by,))
                    if cursor.fetchone() is None:
                        return False, f"找不到員工編號{create_by}"

                query = (
                    "SELECT available FROM expenditure_categories "
                    "WHERE categories_id=?"
                )
                cursor.execute(query, (category_id,))
                category = cursor.fetchone()
                if category is None:
                    return False, f"找不到類別編號{category_id}"
                if category[0] != "Y":
                    return False, f"類別{category_id}未啟用，無法新增支出"

                query = "SELECT available FROM account WHERE id=?"
                cursor.execute(query, (account_id,))
                account = cursor.fetchone()
                if account is None:
                    return False, f"找不到帳戶{account_id}"
                if account[0] != "Y":
                    return False, f"帳戶{account_id}未啟用，無法新增支出"

                # 只新增紀錄，confirmed 用預設值 N；確認後才扣帳戶餘額
                query = """INSERT INTO expenditure
                    (expense_date, item, category_id, unit_price, unit, quantity,
                    amount, account_id, details, other_description, create_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
                data = (
                    expense_date,
                    item,
                    category_id,
                    unit_price,
                    unit,
                    quantity,
                    amount,
                    account_id,
                    details,
                    other_description,
                    create_by,
                )
                cursor.execute(query, data)
                new_id = cursor.lastrowid
                con.commit()
            return True, f"支出{item}新增成功，紀錄編號為{new_id}，尚未扣款"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def confirm_expenditure(id, confirmed_by) -> tuple[bool, str]:
        database = get_db_path()
        date_time = datetime.now(ZoneInfo("Asia/Taipei")).strftime(
            "%Y-%m-%d %H:%M:%S.%f"
        )
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 先鎖住資料庫，避免兩個人同時確認而扣兩次
                cursor.execute("BEGIN IMMEDIATE")
                # 確認權限暫定為任何有效員工，日後再改為特定員工
                if confirmed_by != "admin":
                    query = "SELECT 1 FROM employee WHERE employee_no=?"
                    cursor.execute(query, (confirmed_by,))
                    if cursor.fetchone() is None:
                        return False, f"找不到員工編號{confirmed_by}"

                query = (
                    "SELECT amount, account_id, confirmed "
                    "FROM expenditure WHERE id=?"
                )
                cursor.execute(query, (id,))
                expenditure = cursor.fetchone()
                if expenditure is None:
                    return False, f"找不到支出紀錄{id}"
                amount, account_id, confirmed = expenditure
                if confirmed == "Y":
                    return False, f"支出紀錄{id}已確認過，不可重複扣款"

                query = "SELECT amount, available FROM account WHERE id=?"
                cursor.execute(query, (account_id,))
                account = cursor.fetchone()
                if account is None:
                    return False, f"找不到帳戶{account_id}"
                balance, available = account
                if available != "Y":
                    return False, f"帳戶{account_id}未啟用，無法扣款"
                new_balance = balance - amount

                # 扣款和標記確認在同一個交易，任一步失敗就一起取消
                query = """UPDATE account
                    SET amount=?, last_updater=?, last_update_date=?
                    WHERE id=?"""
                cursor.execute(
                    query, (new_balance, confirmed_by, date_time, account_id)
                )
                query = """UPDATE expenditure
                    SET confirmed='Y', confirmed_by=?, confirmed_at=?
                    WHERE id=?"""
                cursor.execute(query, (confirmed_by, date_time, id))
                con.commit()
            return True, f"支出紀錄{id}已確認扣款，帳戶餘額{new_balance}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def delete_expenditure(id) -> tuple[bool, str]:
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 只刪未確認的紀錄；條件寫在 DELETE 裡，避免刪除前剛好被確認
                query = "DELETE FROM expenditure WHERE id=? AND confirmed='N'"
                cursor.execute(query, (id,))
                if cursor.rowcount == 0:
                    query = "SELECT 1 FROM expenditure WHERE id=?"
                    cursor.execute(query, (id,))
                    if cursor.fetchone() is None:
                        return False, f"找不到支出紀錄{id}"
                    return False, f"支出紀錄{id}已確認扣款，無法刪除"
                con.commit()
            return True, f"已刪除支出紀錄{id}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def delete_expenditure2(id) -> tuple[bool, str]:
        # 測試專用：已確認扣款的紀錄也會刪除，帳戶餘額不會退回
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = "DELETE FROM expenditure WHERE id=?"
                cursor.execute(query, (id,))
                if cursor.rowcount == 0:
                    return False, f"找不到支出紀錄{id}"
                con.commit()
            return True, f"已刪除支出紀錄{id}(測試用，餘額未退回)"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def delete_expenditure_category(category_id) -> tuple[bool, str]:
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 還有子類別時不可刪，避免子類別找不到上層
                query = "SELECT 1 FROM expenditure_categories WHERE parent_id=?"
                cursor.execute(query, (category_id,))
                if cursor.fetchone() is not None:
                    return False, f"類別{category_id}底下還有子類別，無法刪除"

                # 已有支出紀錄時不可刪，避免舊帳查不到類別
                query = "SELECT 1 FROM expenditure WHERE category_id=?"
                cursor.execute(query, (category_id,))
                if cursor.fetchone() is not None:
                    return False, f"類別{category_id}已有支出紀錄，無法刪除"

                query = "DELETE FROM expenditure_categories WHERE categories_id=?"
                cursor.execute(query, (category_id,))
                if cursor.rowcount == 0:
                    return False, f"找不到類別編號{category_id}"
                con.commit()
            return True, f"已刪除支出類別{category_id}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def update_category_available(category_id, available: bool) -> tuple[bool, str]:
        database = get_db_path()
        available_flag = "Y" if available else "N"
        status = "啟用" if available else "停用"
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = (
                    "SELECT parent_id FROM expenditure_categories "
                    "WHERE categories_id=?"
                )
                cursor.execute(query, (category_id,))
                category = cursor.fetchone()
                if category is None:
                    return False, f"找不到類別編號{category_id}"
                # 根層類別(沒有上層)不可停用，只能停用下層類別
                if not available and category[0] is None:
                    return False, f"類別{category_id}是根層類別，不能停用"

                query = (
                    "UPDATE expenditure_categories SET available=? "
                    "WHERE categories_id=?"
                )
                cursor.execute(query, (available_flag, category_id))
                con.commit()
            return True, f"已將支出類別{category_id}{status}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def insert_expenditure_category(
        categories_id,
        name,
        create_by,
        parent_id=None,
        available=False,
        authority=None,
    ) -> tuple[bool, str]:
        database = get_db_path()
        available_flag = "Y" if available else "N"
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                if create_by != "admin":
                    query = "SELECT 1 FROM employee WHERE employee_no=?"
                    cursor.execute(query, (create_by,))
                    if cursor.fetchone() is None:
                        return False, f"找不到員工編號{create_by}"

                # SQLite 預設不檢查外鍵，所以自己確認上層類別存在
                if parent_id is not None:
                    query = "SELECT 1 FROM expenditure_categories WHERE categories_id=?"
                    cursor.execute(query, (parent_id,))
                    if cursor.fetchone() is None:
                        return False, f"找不到上層類別{parent_id}"

                # 同一上層類別下不可重名；用 IS 才能比對到 parent_id 為 NULL 的最上層
                query = (
                    "SELECT 1 FROM expenditure_categories "
                    "WHERE parent_id IS ? AND name=?"
                )
                cursor.execute(query, (parent_id, name))
                if cursor.fetchone() is not None:
                    return False, f"同一上層類別下已有名稱{name}"

                query = """INSERT INTO expenditure_categories
                    (categories_id, name, parent_id, available, authority, create_by)
                    VALUES (?, ?, ?, ?, ?, ?)"""
                data = (
                    categories_id,
                    name,
                    parent_id,
                    available_flag,
                    authority,
                    create_by,
                )
                cursor.execute(query, data)
                con.commit()
            return True, f"支出類別{name}建立成功，類別編號為{categories_id}"
        except sqlite3.IntegrityError as e:
            if "UNIQUE" in str(e):
                return False, f"已有此類別編號{categories_id}"
            traceback.print_exc()
            return False, f"發生錯誤:{e}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def read_expenditure(
        id=None,
        start_date=None,
        end_date=None,
        category_id=None,
        account_id=None,
        confirmed=None,
        create_by=None,
    ) -> list[dict]:
        # 有給的條件全部同時成立；都不給就查全部
        database = get_db_path()
        conditions = []
        data = []
        if id is not None:
            conditions.append("e.id=?")
            data.append(id)
        # 日期以文字比較，所以先補零成 YYYY-MM-DD；格式不對會丟出 ValueError
        if start_date is not None:
            start_date = datetime.strptime(start_date, "%Y-%m-%d")
            conditions.append("e.expense_date>=?")
            data.append(start_date.strftime("%Y-%m-%d"))
        if end_date is not None:
            end_date = datetime.strptime(end_date, "%Y-%m-%d")
            conditions.append("e.expense_date<=?")
            data.append(end_date.strftime("%Y-%m-%d"))
        if category_id is not None:
            # 連同底下所有子類別一起查
            conditions.append("""e.category_id IN (
                    WITH RECURSIVE tree(cid) AS (
                        SELECT ?
                        UNION
                        SELECT c.categories_id
                        FROM expenditure_categories AS c
                        JOIN tree ON c.parent_id = tree.cid
                    )
                    SELECT cid FROM tree
                )""")
            data.append(category_id)
        if account_id is not None:
            conditions.append("e.account_id=?")
            data.append(account_id)
        if confirmed is not None:
            conditions.append("e.confirmed=?")
            data.append("Y" if confirmed else "N")
        if create_by is not None:
            conditions.append("e.create_by=?")
            data.append(create_by)

        query = """SELECT e.*, a.account_name
            FROM expenditure AS e
            LEFT JOIN account AS a ON a.id = e.account_id"""
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY e.expense_date, e.id"
        with sqlite3.connect(database) as con:
            cursor = con.cursor()
            cursor.execute(query, data)
            rows = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in rows]

    @staticmethod
    def read_expenditure_category() -> pd.DataFrame:
        database = get_db_path()
        with sqlite3.connect(database) as con:
            query = "SELECT * FROM expenditure_categories"
            df = pd.read_sql_query(query, con)
        return df


class AccountCRUD:
    @staticmethod
    def insert_account(
        account_name,
        updater,
        amount: int = 0,
        account=None,
        available=True,
    ) -> tuple[bool, str]:
        database = get_db_path()
        available_flag = "Y" if available else "N"
        date_time = datetime.now(ZoneInfo("Asia/Taipei")).strftime(
            "%Y-%m-%d %H:%M:%S.%f"
        )
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 資料表的 trigger 只在更新金額時檢查人員，新增時自己檢查
                if updater != "admin":
                    query = "SELECT 1 FROM employee WHERE employee_no=?"
                    cursor.execute(query, (updater,))
                    if cursor.fetchone() is None:
                        return False, f"找不到員工編號{updater}"

                query = "SELECT 1 FROM account WHERE account_name=? AND account IS ?"
                cursor.execute(query, (account_name, account))
                if cursor.fetchone() is not None:
                    return False, f"已有此帳戶{account_name}"

                query = """INSERT INTO account
                    (account_name, account, amount, available,
                    last_updater, last_update_date)
                    VALUES (?, ?, ?, ?, ?, ?)"""
                data = (
                    account_name,
                    account,
                    amount,
                    available_flag,
                    updater,
                    date_time,
                )
                cursor.execute(query, data)
                con.commit()
            return True, f"帳戶{account_name}建立成功"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def read_account(account_name=None, available=True) -> list[dict]:
        database = get_db_path()
        if available:
            account_availibility = "Y"
        else:
            account_availibility = "N"
        if account_name is None:
            query = "SELECT * FROM account WHERE available = ?"
            read_condition = (account_availibility,)
        else:
            query = "SELECT * FROM account WHERE account_name =? AND available = ?"
            read_condition = (account_name, account_availibility)
        with sqlite3.connect(database) as con:
            cursor = con.cursor()
            cursor.execute(query, read_condition)
            account = cursor.fetchall()
            columns = [col[0] for col in cursor.description]
            account_data = [dict(zip(columns, row)) for row in account]
        return account_data

    @staticmethod
    def update_amount(id, amount: int, updater: str) -> tuple[bool, str]:
        database = get_db_path()
        date_time = datetime.now(ZoneInfo("Asia/Taipei")).strftime(
            "%Y-%m-%d %H:%M:%S.%f"
        )
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 新餘額和舊餘額相同時 trigger 不會觸發，所以自己檢查人員
                if updater != "admin":
                    query = "SELECT 1 FROM employee WHERE employee_no=?"
                    cursor.execute(query, (updater,))
                    if cursor.fetchone() is None:
                        return False, f"找不到員工編號{updater}"

                query = "SELECT account_name, available FROM account WHERE id=?"
                cursor.execute(query, (id,))
                account = cursor.fetchone()
                if account is None:
                    return False, f"找不到帳戶{id}"
                account_name, available = account
                # 只有啟用中的帳戶可以更新
                if available != "Y":
                    return False, f"帳戶{account_name}未啟用，無法更新金額"

                query = """UPDATE account
                    SET amount=?, last_updater=?, last_update_date=?
                    WHERE id=?"""
                data = (amount, updater, date_time, id)
                cursor.execute(query, data)
                con.commit()
            return True, f"帳戶{account_name}餘額已更新為{amount}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def delete_account(id, method="soft") -> tuple[bool, str]:
        method = method.lower()
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = "SELECT amount,account_name FROM account WHERE id = ?"
                cursor.execute(query, (id,))
                data = cursor.fetchone()
                amount, account_name = data
                if cursor.rowcount == 0:
                    return False, f"找不到帳號!"
                if amount != 0:
                    return False, "帳戶餘額未歸零，無法停用。"
                if method == "soft":
                    query = "UPDATE account SET available = ? WHERE id=?"
                    cursor.execute(query, ("N", id))
                elif method == "hard":
                    query = "DELETE FROM account WHERE id=?"
                    cursor.execute(query, (id,))
                else:
                    return False, f"the delete function has no {method} method"
                con.commit()
                return True, f"{account_name}已無法再使用!"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"


class TransactionsCRUD:
    @staticmethod
    def insert_internal_transaction(
        tns_category_id,
        transaction_date,
        amount,
        from_account_id,
        to_account_id,
        create_by,
    ) -> tuple[bool, str]:
        if tns_category_id != "T17":
            return False, "only Internal Transfer can be insert directly"
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                con.execute("PRAGMA foreign_keys = ON")
                cursor = con.cursor()
                query = "INSERT INTO transactions (transaction_date,amount,tns_category_id,account_id,from_account_id,to_account_id,create_by)VALUES(?,?,?,?,?,?,?)"
                insert_data = (
                    transaction_date,
                    amount,
                    tns_category_id,
                    from_account_id,
                    from_account_id,
                    to_account_id,
                    create_by,
                )
                cursor.execute(query, insert_data)
                con.commit()
                return True, f"已內部轉帳交易紀錄存入交易紀錄表中"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def confirm_internal_transaction(id, confirm_by):
        database = get_db_path()
        now = datetime.now(ZoneInfo("Asia/Taipei"))
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 先鎖住資料庫，避免兩個人同時確認而扣兩次
                cursor.execute("BEGIN IMMEDIATE")
                query = "SELECT tns_category_id FROM transactions WHERE id=?"
                cursor.execute(query, (id,))
                row = cursor.fetchone()
                if row is None or row[0] != "T17":
                    return False, "此函式僅能對內部轉帳進行確認"
                # 讀取該筆交易紀錄；並驗算整筆交易的進行是否會使帳戶低於0
                # query = "SELECT A.from_amount,A.from_amount FROM account as A ,transactions as T JOIN where T.id = ?"
                query = """SELECT
                            T.from_account_id, A1.amount,T.to_account_id, A2.amount, T.amount ,T.status
                            FROM transactions AS T
                            JOIN account AS A1
                                ON A1.id = T.from_account_id
                            JOIN account AS A2
                                ON A2.id = T.to_account_id
                            WHERE T.id = ?;"""
                cursor.execute(query, (id,))
                data = cursor.fetchone()
                if data is None:
                    return False, f"找不到交易紀錄{id}"
                from_account_id,from_account_origin,to_account_id,to_account_origin,transfer_amount,status = data #fmt:skip
                # print(data)
                if status != "pending":
                    return False, "此筆交易已確認過/駁回，不能進行確認"
                # print(from_account_origin, to_account_origin, transfer_amount)
                if from_account_origin - transfer_amount < 0:
                    return False, f"帳戶餘額{from_account_origin}:不足扣款"
                from_account_new = from_account_origin - transfer_amount
                to_account_new = to_account_origin + transfer_amount
                # AccountCRUD.update_amount()不可以偷懶用這個；連線不一樣會出問題
                update_query = """UPDATE account
                    SET amount=?, last_updater=?, last_update_date=?
                    WHERE id=?"""
                update_faccount_data = (from_account_new, confirm_by, now, from_account_id) #fmt:skip
                update_taccount_data = (to_account_new, confirm_by, now, to_account_id)
                cursor.executemany(
                    update_query, [update_faccount_data, update_taccount_data]
                )
                query = "UPDATE transactions SET status=? ,confirmed_by =?,confirmed_at=? WHERE id=?"
                confirm_data = ("confirm", confirm_by, now, id)
                cursor.execute(query, confirm_data)

                con.commit()
            return True, f"已將交易紀錄表的{id} 更新為confirmed，帳戶餘額亦已更新。"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def read_transactions():
        # 暫時先用df；測試完再正式寫
        database = get_db_path()
        with sqlite3.connect(database) as con:
            query = "SELECT * FROM transactions"
            df = pd.read_sql_query(query, con)
        return df

    @staticmethod
    def delete_transactions(id) -> tuple[bool, str]:
        """測試專用：已確認扣款/增加的紀錄也會刪除，帳戶餘額不會退回/扣回"""
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = "DELETE FROM transactions WHERE id=?"
                cursor.execute(query, (id,))
                if cursor.rowcount == 0:
                    return False, f"找不到交易紀錄{id}"
                con.commit()
            return True, f"已刪除交易紀錄{id}(測試用，餘額未退回/餘額未加回)"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def insert_transaction_category(
        tns_category_id: str,
        transaction_category: str,
        tns_eng_name: str,
        category_description: str,
        available: str,
        CategoryType: str,
        FinancialNature: str,
        create_by: str,
    ) -> tuple[bool, str]:
        if available not in ["Y", "N"]:
            return False, "available only accept Y/N"
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = """INSERT INTO transaction_categories 
                (tns_category_id,transaction_category,tns_eng_name,category_description,available,CategoryType,FinancialNature,create_by)
                VALUES(?,?,?,?,?,?,?,?)"""
                insert_data = (
                    tns_category_id,
                    transaction_category,
                    tns_eng_name,
                    category_description,
                    available,
                    CategoryType,
                    FinancialNature,
                    create_by,
                )
                cursor.execute(query, insert_data)
                con.commit()
                return True, f"已將{transaction_category}加入transaction_categories表中"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def read_transaction_category() -> pd.DataFrame:
        database = get_db_path()
        with sqlite3.connect(database) as con:
            query = "SELECT * FROM transaction_categories"
            df = pd.read_sql_query(query, con)
        return df

    @staticmethod
    def update_transaction_category(
        tns_category_id, available: bool
    ) -> tuple[bool, str]:
        database = get_db_path()
        available_flag = "Y" if available else "N"
        status = "啟用" if available else "停用"
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = (
                    "UPDATE transaction_categories SET available=? "
                    "WHERE tns_category_id=?"
                )
                cursor.execute(query, (available_flag, tns_category_id))
                con.commit()
            return True, f"已將支出類別{tns_category_id}{status}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def delete_transaction_category(tns_category_id) -> tuple[bool, str]:
        """只給db_admin調用"""
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = "SELECT 1 FROM transactions WHERE tns_category_id=?"
                cursor.execute(query, (tns_category_id,))
                if cursor.fetchone() is not None:
                    return False, f"類別{tns_category_id}已有交易紀錄，無法刪除"

                query = "DELETE FROM transaction_categories WHERE tns_category_id=? "
                cursor.execute(query, (tns_category_id,))
                if cursor.rowcount == 0:
                    return False, f"找不到類別編號{tns_category_id}"
                con.commit()
            return True, f"已刪除交易類別{tns_category_id}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"


class IncomeCRUD:
    @staticmethod
    def insert_income(
        income_date,
        income_from,
        tns_category_id,
        amount,
        account_id: int,
        description,
        create_by,
        income_account=None,
    ) -> tuple[bool, str]:
        if account_id != 1 and income_account == None:
            return False, "客戶轉帳必須輸入客戶帳號"
        if not isinstance(amount, int):
            return False, "金額必須是int"
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                con.execute("PRAGMA foreign_keys = ON")
                cursor = con.cursor()
                query = "SELECT 1 FROM account WHERE id =? AND available =?"
                cursor.execute(query, (account_id, "Y"))
                if cursor.rowcount == 0:
                    return False, f"找不到收款帳號或帳號未啟用"
                query = "SELECT 1 FROM transaction_categories WHERE tns_category_id = ? AND CategoryType=? AND available =?"
                cursor.execute(query, (tns_category_id, "Income", "Y"))
                if cursor.rowcount == 0:
                    return False, f"交易類別未啟用或不屬於收入類別"
                ##以上是insert前檢查
                query1 = "INSERT INTO income(income_date,income_from,income_account,tns_category_id,amount,account_id,description,create_by) Values(?,?,?,?,?,?,?,?)"
                data1 = (
                    income_date,
                    income_from,
                    income_account,
                    tns_category_id,
                    amount,
                    account_id,
                    description,
                    create_by,
                )
                cursor.execute(query1, data1)
                con.commit()
                new_id = cursor.lastrowid
                query2 = "INSERT INTO transactions(transaction_date,amount,tns_category_id,account_id,income_id,create_by) VALUES(?,?,?,?,?,?)"
                data2 = (
                    income_date,
                    amount,
                    tns_category_id,
                    account_id,
                    new_id,
                    create_by,
                )
                cursor.execute(query2, data2)
                con.commit()
                new_tans_id = cursor.lastrowid
            return True, f"該筆收入已存入，id為{new_id}、trans_id為{new_tans_id}"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def read_income_xlsx() -> pd.DataFrame:  # 之後做成可選explode。把訂單號碼拆成各筆
        database = get_db_path()
        with sqlite3.connect(database) as con:
            query = "SELECT * FROM income"
            df = pd.read_sql_query(query, con=con)
        return df

    @staticmethod
    def confirm_income(id, confirm_by) -> tuple[bool, str]:
        database = get_db_path()
        now = datetime.now(ZoneInfo("Asia/Taipei"))
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                # 先鎖住資料庫，避免兩個人同時確認而扣兩次
                cursor.execute("BEGIN IMMEDIATE")
                query = """SELECT i.amount,a.amount,a.id,t.id,t.status FROM income AS i 
                LEFT JOIN account AS a 
                  ON i.account_id=a.id 
                LEFT JOIN transations as t
                  ON t.income_id= i.id
                WHERE i.id = ?;"""
                cursor.execute(query, (id,))
                result = cursor.fetchone()
                (income_amount,origin_account_amount,account_id,transation_id, #fmt:skip
                 trans_status) = result #fmt:skip
                if result is None:
                    return False, f"找不到收入紀錄{id}"
                if income_amount is None:
                    return False, "該筆收入必要資料有缺少，請檢查income的amount欄位"
                if origin_account_amount is None:
                    return False, "該筆收入必要資料有缺少，請檢查account的amount欄位"
                if transation_id is None:
                    return False, "該筆收入必要資料有缺少，請檢查transation table"
                if trans_status != "pending":
                    return False, "此筆紀錄已在trans表確認過/駁回，不能再進行確認"
                new_accout_amount = origin_account_amount + income_amount

                query1 = "UPDATE income SET confirmed =?,confirmed_by=? , confirmed_at=? WHERE id=?"
                query2 = "UPDATE account SET amount=?, last_updater=?, last_update_date=? WHERE id=?"
                query3 = "UPDATE transactions SET status =? confirmed_by=? confirmed_at WHERE id=?"
                data1 = ("Y", confirm_by, now, id)
                data2 = (new_accout_amount, confirm_by, now, account_id)
                data3 = ("confirm", confirm_by, now, transation_id)

                cursor.execute(query1, data1)
                cursor.execute(query2, data2)
                cursor.execute(query3, data3)
                con.commit()
            return True, f"已將{id} 更新為confirmed，帳戶餘額、交易紀錄亦已更新。"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"

    @staticmethod
    def delete_income(id):
        """測試專用：已確認的紀錄也會刪除，帳戶餘額不會扣回"""
        database = get_db_path()
        try:
            with sqlite3.connect(database) as con:
                cursor = con.cursor()
                query = "SELECT t.id FROM income AS i JOIN transactions as t On t.income_id = i.id WHERE i.id=?"
                cursor.execute(query, (id))
                if cursor.rowcount == 0:
                    return False, f"找不到收入紀錄{id}"

                trans_id = cursor.fetchone()
                if trans_id is None:
                    return False, "此筆收入紀錄的無法在交易紀錄中查得"
                query1 = "DELETE FROM income WHERE id=?"
                query2 = "DELETE FROM transactions WHERE id=?"
                cursor.execute(query1, (id,))
                cursor.execute(query2, (trans_id))
                con.commit()
            return True, f"已刪除交易紀錄{id}(測試用，餘額未退回/餘額未加回)"
        except Exception as e:
            traceback.print_exc()
            return False, f"發生錯誤:{e}"
