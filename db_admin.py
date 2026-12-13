import sys
import os

# print(sys.path)
from SQLmaintain import (
    EmployeeTableCRUD,
    UserTableCRUD,
    WorkingTimeTableCRUD,
    ProductsTableCRUD,
    RoleTableCRUD,
    CustomerTableCRUD,
    OrderTableCRUD,
    ExpenditureCRUD,
    AccountCRUD,
    TransactionsCRUD,
    IncomeCRUD,
)
from SQLmaintain import (
    database_manager,
    check_phone,
    DataTransfer,
    check_internal_id_format,
    check_datetime_formuler,
    date_compliarty,
)
from SQLmaintain import (
    default_date_range,
)
from migrations import (
    create_order_table,
    create_order_trigger,
    alter_weight_column,
    add_login_succes_column,
    add_login_fail_table,
    add_expenditure_table,
    add_expenditure_category_table,
    add_account_table,
    add_account_trigger1,
    add_account_trigger2,
    add_transation_categories_table,
    add_transations_table,
    add_transation_trigger1,
    add_transation_trigger2,
    add_transation_trigger3,
    add_incomes_table,
    add_incometype_trigger1,
)
from config import get_file_export_path
from datetime import date, datetime
from zoneinfo import ZoneInfo
import pandas as pd


def main():

    while True:
        function_choice = input(
            "請選擇要執行的功能：1.查看資料表完整內容 2.輸入單筆資料 3.更新單一欄位 0.退出\n"
        ).upper()
        if function_choice == "0":
            print("退出程式。")
            sys.exit()
        if (
            function_choice == "ZZ"
        ):  # 查詢db檔內容或創建、刪除表格(都只能單次操作)、新增欄位
            tables = database_manager.check_tables()
            print(tables)
            necessary_tables = [
                "user",
                "work_time",
                "employee",
                "products",
                "customers",
                "validation",
                "orders",
                "login_fail",
                "expenditure_categories",
                "expenditure",
                "account",
                "transaction_categories",
                "transactions",
                "income",
            ]
            if set(tables) != set(necessary_tables):
                table_choice = input(
                    (
                        "目前還少table，請選擇建立：\n"
                        "A.使用者資料表 B.工作時間資料表 c.員工資料表 V.驗證資料\n"
                        "E.產品規格售價表 F:顧客資料表 G:訂單資料表 \n"
                        "H:登入失敗表 I:支出分類表 J:支出明細表 K:帳戶餘額表 \n"
                        "L:交易分類表 M:交易明細表 N: 收入明細表 \n"
                    )
                ).upper()
                if table_choice == "A":
                    UserTableCRUD.create_user_table()
                    print("使用者資料表已創建成功！")
                    break
                elif table_choice == "B":
                    WorkingTimeTableCRUD.create_work_time_table()
                    print("工作時間資料表已創建成功！")
                    trigger_add_result = WorkingTimeTableCRUD.create_time_trigger()
                    print(trigger_add_result)
                    break
                elif table_choice == "C":
                    EmployeeTableCRUD.create_enployee_table()
                    print("員工資料表已創建成功!")
                    break
                elif table_choice == "E":
                    ProductsTableCRUD.create_product_table()
                    print("產品規格售價表已創建成功!")
                    break
                elif table_choice == "D":
                    # RoleTableCRUD.create_role_table()
                    print("職位表暫時不設計")
                    break
                elif table_choice == "V":
                    relation = input("請輸入關係: \n")
                    name = input("請輸入人名:\n")
                    UserTableCRUD.validation_table_build()
                    result = UserTableCRUD.validation_data_build(relation, name)
                    print(result)
                elif table_choice == "F":
                    CustomerTableCRUD.create_customer_table()
                    print("顧客資料表已創建成功!")
                elif table_choice == "G":
                    create_order_table()
                    print("訂單資料表已創建成功!")
                elif table_choice == "H":
                    add_login_fail_table()
                    print("login_fail表格已新增")
                elif table_choice == "I":
                    result = add_expenditure_category_table()
                    print(result)
                elif table_choice == "J":
                    result = add_expenditure_table()
                    print(result)
                elif table_choice == "K":
                    result = add_account_table()
                    print(result)
                elif table_choice == "L":
                    result = add_transation_categories_table()
                    print(result)
                elif table_choice == "M":
                    result = add_transations_table()
                    print(result)
                elif table_choice == "N":
                    result = add_incomes_table()
                    print(result)
                else:
                    print("暫無預設表格可輸入，請聯繫程式作者")
                    break
            table_deal = input(
                "請輸入表格操作A.查表格欄位與設定 B.刪除整個表格 C.加入Trigger D:Alter欄位 0.退出\n"
            ).upper()
            if table_deal == "0":
                print("退出db_manager")
                continue
            elif table_deal == "C":
                result = database_manager.check_trigger()
                print(result)

            table = input("請輸入操作表格名稱 \n")
            if (table in tables) & (table_deal == "B"):
                delete_result = database_manager.delete_table(table)
                print(delete_result)
            elif (table in tables) & (table_deal == "A"):
                columns = database_manager.check_table_columns(table)
                print(columns)
            elif (table == "work_time") & (table_deal == "C"):
                # trigger_remove = WorkingTimeTableCRUD.drop_time_trigger()
                # print(trigger_remove)
                trigger_add_result = WorkingTimeTableCRUD.create_time_trigger()
                print(trigger_add_result)
            elif (table == "employee") & (table_deal == "C"):
                # trigger_remove=EmployeeTableCRUD.drop_number_trigger()
                # print(trigger_remove)
                # trigger_add_result=EmployeeTableCRUD.create_number_trigger()
                # print(trigger_add_result)
                trigger_add_result = EmployeeTableCRUD.create_status_trigger()
                print(trigger_add_result)
            elif (table == "customers") & (table_deal == "C"):
                trigger_add_result = CustomerTableCRUD.create_customer_trigger()
                print(trigger_add_result)
                # trigger_removed_result=database_manager.drop_trigger("trg_customer_id")
                # print(trigger_removed_result)
            elif (table == "orders") & (table_deal == "C"):
                trigger_add_result = create_order_trigger()
                print(trigger_add_result)
                # trigger_removed_result=database_manager.drop_trigger("trg_order_id")
                # print(trigger_removed_result)
            elif (table == "products") & (table_deal == "D"):
                alter_result = alter_weight_column()
                print(alter_result)
            elif (table == "user") & (table_deal == "D"):
                alter_result = add_login_succes_column()
                print(alter_result)
            elif (table == "account") & (table_deal == "C"):
                trigger_add_result1 = add_account_trigger1()
                print(trigger_add_result1)
                trigger_add_result2 = add_account_trigger2()
                print(trigger_add_result2)
            elif (table == "transactions") & (table_deal == "C"):
                trigger_add_result1 = add_transation_trigger1()
                print(trigger_add_result1)
                trigger_add_result2 = add_transation_trigger2()
                print(trigger_add_result2)
                trigger_add_result3 = add_transation_trigger3()
                print(trigger_add_result3)
            elif (table == "income") & (table_deal == "C"):
                trigger_add_result = add_incometype_trigger1()
                print(trigger_add_result)
            else:
                print("查無表格名稱或，請重新操作")
                break

            # if table_deal=="B":

            break
        # 加速尋找: 以上為db manager區；以下是正是操作區----------------
        table_choice = input(
            (
                "請選擇要操作的資料表：\n"
                "A.使用者資料表 B.工作時間資料表 C.員工資料表 H:登入紀錄表 \n"
                "D:產品規格表 E:客戶資料表 G:訂單資料表 \n"
                "I:支出分類表 J:支出紀錄表 K:帳戶餘額表 \n"
                "L:交易分類表 M:交易明細表 N:收入明細表 \n"
            )
        )
        if function_choice == "1" and table_choice.upper() == "A":
            datas = UserTableCRUD.read_user_table()
            for data in datas:
                print(data)
            break
        elif function_choice == "1" and table_choice.upper() == "B":
            worker = input("請輸入查詢對象 Enter=明細全查 \n")
            _, employee_data = EmployeeTableCRUD.read_employee_table()
            employee_name_list = (
                DataTransfer(employee_data).to_worker_dicts(nick_name=False).values()
            )

            while worker not in employee_name_list:
                if worker == "":
                    worker = None
                    break
                worker = input("查無該工作者，請重新輸入查詢對象 Enter=明細全查 \n")

            start_date = input("請輸入查詢起始日期 Enter=資料庫起用日 \n")
            if start_date == "":
                start_date = "2025-10-01"
            bool_s, start_date = check_datetime_formuler(start_date)
            while not bool_s:
                start_date = input("起始日期不合法，請重新輸入 \n")
                bool_s, start_date = check_datetime_formuler(start_date)

            end_date = input("請輸入查詢結束日期 Enter=今天 \n")
            if end_date == "":
                end_date = date.today()
            bool_e, end_date = check_datetime_formuler(end_date)
            while not bool_e:
                end_date = input("起始日期不合法，請重新輸入 \n")
                bool_e, end_date = check_datetime_formuler(end_date)
            # print(employee_name_list)
            recorder = None
            assert isinstance(start_date, date)
            assert isinstance(end_date, date)
            date_compliance = date_compliarty(start_date, end_date)
            if not date_compliance:
                print("日期前後打錯，請重來")
                sys.exit()

            work_records = WorkingTimeTableCRUD.read_work_time_table(
                worker, recorder, start_date, end_date
            )
            for work_record in work_records:
                print(work_record)
            break
        elif function_choice == "1" and table_choice.upper() == "C":
            worker = input("請輸入查詢對象 Enter=全查 \n")
            staus = input("請輸入查詢範圍 1:在職 0:離職 Enter=全查")
            if worker == "":
                result, message = EmployeeTableCRUD.read_employee_table()
            else:
                result, message = EmployeeTableCRUD.read_employee_table(worker)
            for employee in message:
                print(employee)
            break
        elif function_choice == "1" and table_choice.upper() == "D":
            _, products_data = ProductsTableCRUD.read_products_table()
            for products in products_data:
                print(products)
            break
        elif function_choice == "1" and table_choice.upper() == "E":
            while True:
                customer_id = input("請輸入客戶id \n")
                if customer_id == "":
                    customer_id = None
                    break
                check_bool, customer_id, check_result = check_internal_id_format(
                    customer_id
                )
                if check_result != "customer_id":
                    print("客戶id格式不正確!")
                    continue
                else:
                    break

            customer_name = input("請輸入客戶姓名\n")
            if customer_name == "":
                customer_name = None
            customer_data = CustomerTableCRUD.read_customer_table(
                customer_id, customer_name
            )
            if not customer_data:
                customer_data = CustomerTableCRUD.customer_fuzzy_search(customer_name)
                print(customer_data)
            else:
                for customer in customer_data:
                    print(customer)

        elif function_choice == "1" and table_choice.upper() == "F":
            # roles = RoleTableCRUD.read_role()
            print("role表暫不設計")
            break
        elif function_choice == "1" and table_choice.upper() == "G":
            order_id = input(
                "請輸入查詢訂單號碼 (格式:On年度-四位流水號) Enter=全查 \n"
            )
            if order_id == "":
                order_id = None
            receiver_name = input("請輸入收件人姓名 Enter=全查 \n")
            if receiver_name == "":
                receiver_name = None
            results = OrderTableCRUD.read_order_table(
                order_id, receiver_name, status=None
            )
            for result in results:
                print(result)
            break
        elif function_choice == "1" and table_choice.upper() == "H":
            df = UserTableCRUD.read_login_fail()
            print(df)
            pass
        elif function_choice == "1" and table_choice.upper() == "I":
            category_df = ExpenditureCRUD.read_expenditure_category()
            print(category_df)
            pass
        elif function_choice == "1" and table_choice.upper() == "J":
            # 直接按 Enter 的條件傳 None，代表不限
            expenditure_id = input("請輸入支出紀錄id Enter=改用其他條件查詢 \n") or None
            filters = {"id": expenditure_id}
            if expenditure_id is None:
                filters["start_date"] = (
                    input("請輸入起始日期 YYYY-MM-DD Enter=不限 \n") or None
                )
                filters["end_date"] = (
                    input("請輸入結束日期 YYYY-MM-DD Enter=不限 \n") or None
                )
                filters["category_id"] = (
                    input("請輸入category_id(含子類別) Enter=不限 \n") or None
                )
                filters["account_id"] = input("請輸入帳戶id Enter=不限 \n") or None
                while True:
                    confirmed = input(
                        "是否已確認扣款 Y:已確認 N:未確認 Enter=不限 \n"
                    ).upper()
                    if confirmed in ("Y", "N", ""):
                        break
                    print("請輸入Y、N或直接按Enter")
                filters["confirmed"] = {"Y": True, "N": False, "": None}[confirmed]
                filters["create_by"] = (
                    input("請輸入建立者員工編號 Enter=不限 \n") or None
                )
            try:
                expenditures = ExpenditureCRUD.read_expenditure(**filters)
            except ValueError:
                print("日期格式須為YYYY-MM-DD，請重新操作")
                continue
            if expenditures:
                for expenditure in expenditures:
                    print(expenditure)
            else:
                print("查無支出紀錄")
        elif function_choice == "1" and table_choice.upper() == "K":
            account = input("請輸入查詢帳戶 1:Cash 2:農會92296  ENTER : 全查\n")
            if account == "1":
                account = "Cash"
            elif account == "2":
                account = "麻豆農會"
            elif account == "":
                account = None
            else:
                print("目前無其他帳戶，請重新操作")
                continue
            account_infos = AccountCRUD.read_account(account_name=account)
            for account_info in account_infos:
                print(account_info)
        elif function_choice == "1" and table_choice.upper() == "L":
            category_df = TransactionsCRUD.read_transaction_category()
            print(category_df)
            pass
        elif function_choice == "1" and table_choice.upper() == "M":
            transactions_df = TransactionsCRUD.read_transactions()
            print(transactions_df)
            pass
        elif function_choice == "1" and table_choice.upper() == "N":
            df = IncomeCRUD.read_income_xlsx()
            print(df)
        # 加速尋找: 以上為READ區；以下為INSERT區------------------

        elif function_choice == "2" and table_choice.upper() == "A":
            user_name = input("請輸入使用者名稱:\n")
            employee_no = input("請輸入使用者員工編號: \n")
            account = input("請輸入帳號:\n")
            password = input("請輸入密碼:\n")
            email = input("請輸入email: \n")
            insert_result = UserTableCRUD.insert_user(
                user_name, employee_no, account, password, email
            )
            print(insert_result)
            break
        elif function_choice == "2" and table_choice.upper() == "B":
            worker = input("請輸入工作者名稱\n")
            work_date = input("請輸入工作日期 \n")
            start_time = input("工作開始時間 \n")
            end_time = input("工作結束時間 \n")
            duration = input("工作持續時間\n")
            work_description = input("工作項目\n")
            recorder = input("紀錄者\n")
            insert_result = WorkingTimeTableCRUD.insert_work_time(
                worker,
                work_date,
                start_time,
                end_time,
                duration,
                work_description,
                recorder,
            )
            print(insert_result)
            break
        elif function_choice == "2" and table_choice.upper() == "C":
            employee_name = input("請輸入員工姓名\n")
            employee_no = input("請輸入員工編號\n")
            employee_role = input("請輸入員工職位\n")
            department = input("請輸入員工所屬部門\n")
            insert_result, message = EmployeeTableCRUD.insert_employee(
                employee_no, employee_name, department, employee_role
            )
            print(insert_result)
            print(message)
        elif function_choice == "2" and table_choice.upper() == "D":
            product_name = input("請輸入產品名稱\n")
            spec = input("請輸入產品規格\n")
            price = int(input("請輸入建議售價\n"))
            product_code = input("請輸入產品代號\n")
            message = ProductsTableCRUD.insert_product(
                product_name, spec, price, product_code
            )
            print(message)
            break
        elif function_choice == "2" and table_choice.upper() == "E":
            customer_name = input("請輸入客戶姓名:\n")
            while True:
                customer_phone = input("請輸入客戶電話號碼: \n")
                phone_check, _, message = check_phone(customer_phone)
                if not phone_check:
                    print(message)
                else:
                    print(f"號碼驗證成功:{message}")
                    break
            customer_address = input("請輸入客戶地址: \n")
            payment_method = input("請選擇客戶習慣付款方式 1:Cash 2:Transfer\n")
            payment_dict = {"1": "Cash", "2": "Transfer"}

            if payment_method not in payment_dict.keys():
                raise KeyError("付款只有現金與匯款方式")
            transfer_account = None
            if payment_method == "2":
                while not transfer_account:
                    transfer_account = input("轉帳客戶請輸入預計匯款帳戶:")

            payment_method = payment_dict[payment_method]
            print(payment_method)
            creator = input("紀錄者\n")
            _, message = CustomerTableCRUD.insert_customer(
                customer_name,
                customer_phone,
                customer_address,
                creator,
                payment_method=payment_method,
                transfer_account=transfer_account,
            )
            print(message)
            break
        elif function_choice == "2" and table_choice.upper() == "F":
            role = input("請輸入職位名稱:\n")
            department = input("請輸入部門名稱:\n")
            HRsys = input("請選擇此部門職位的人事系統權限等級 (0,1,2,3)\n")
            financesys = input("請選擇此部門職位的財務系統權限等級 (0,1,2,3)\n")
            ordersys = input("請選擇此部門職位的訂單系統權限等級 (0,1,2,3)\n")
            permission_levels = ["0", "1", "2", "3"]
            if any(x not in permission_levels for x in [HRsys, financesys, ordersys]):
                print(f"請輸入許可的權限代號，{permission_levels}")
                break
            else:
                RoleTableCRUD.insert_role(
                    role, department, int(HRsys), int(financesys), int(ordersys)
                )
                print("資料存入成功")

            break
        elif function_choice == "2" and table_choice.upper() == "G":
            while True:
                product_code = input("請輸入產品編號: \n")
                # print(repr(product_code))
                result = ProductsTableCRUD.read_product_info(product_code)
                if result is None:
                    print("沒有此產品編號，請重新輸入")
                else:
                    confirm = input(
                        f"請確認產品資訊:{result} 正確(Y) /錯誤(N) \n"
                    ).upper()
                    if confirm == "Y":
                        break
            product_name = result["product_name"]
            print(product_name)
            product_spec = result["spec"]
            print(product_spec)
            qty = int(input("請輸入訂單數量\n"))
            while True:
                customer_id = input("請輸入客戶編號或客戶姓名\n")
                if customer_id[0] == "C" and customer_id[1] == "n":
                    result = CustomerTableCRUD.read_customer_table(customer_id)
                else:
                    result = CustomerTableCRUD.read_customer_table(
                        customer_name=customer_id
                    )
                if result is None or result == []:
                    print("沒有此客戶編號/姓名，請重新輸入")
                else:
                    confirm = input(
                        f"請確認客戶資訊:{result} \n 正確(Y) /錯誤(N) \n"
                    ).upper()
                    if confirm == "Y":
                        customer_id = result[0]["customer_id"]
                        break

            subtotal = int(input("請輸入總計貨款(不含運費)\n"))
            shipment_fee = int(input("請輸入運費\n"))
            receiver_name = input("請輸入收件人姓名:\n")
            receiver_phone = input("請輸入收件人電話:\n")
            boolean, phone, phonetype = check_phone(receiver_phone)
            if boolean:
                print(phone, phonetype)
            receiver_address = input("請輸入收件人地址:\n")
            create_by = input("請輸入員工編號:\n")
            # payment_method=input("請選擇付款方式 1:Cash 2:Transfer \n")
            reserved = input("請輸入保留/排單\n")
            result = OrderTableCRUD.insert_order_table(
                reserved,
                product_code,
                product_name,
                product_spec,
                qty,
                customer_id,
                subtotal,
                shipment_fee,
                receiver_name,
                phone,
                receiver_address,
                create_by,
            )
            print(result)

            break

        elif function_choice == "2" and table_choice.upper() == "I":
            category_df = ExpenditureCRUD.read_expenditure_category()
            if category_df.empty:
                parent_categoris = []
                child_categoris = []
            else:
                parent_categoris = category_df.loc[
                    category_df["parent_id"].isna(), "categories_id"
                ].tolist()
                child_categoris = category_df.loc[
                    category_df["parent_id"].notna(), "categories_id"
                ].tolist()

            while True:
                category_id = input("請輸入category_id (E+4碼數字) \n")
                if (category_id in child_categoris) or (
                    category_id in parent_categoris
                ):
                    print("已有該category_id，請重新輸入")
                else:
                    break
            name = input("請輸入支出類別名稱 \n")
            create_by = input("請輸入建立者員工編號 \n")
            while True:
                parent_id = input("請輸入父類別的category_id Enter=根類別 \n")
                if parent_id in parent_categoris:
                    print("parent_id 合法")
                    break
                elif parent_id == "":
                    confirm = input(
                        f"確認將{category_id}，{name}設為根類別? Y/N \n"
                    ).upper()
                    if confirm == "Y":
                        parent_id = None
                        break
                    else:
                        continue
                else:
                    print("查無父category_id!")
            available = input("請輸入此category 是否啟用 Y/N \n").upper()
            if available == "Y":
                available = True
            else:
                available = False
            authority = input("請輸入可用權限代碼 Enter=不分權限都能用\n") or None
            bool, mesg = ExpenditureCRUD.insert_expenditure_category(
                category_id, name, create_by, parent_id, available, authority
            )
            print(bool)
            print(mesg)
            continue
        # elif function_choice == "2" and table_choice.upper() == "J":
        #     pass
        elif function_choice == "2" and table_choice.upper() == "K":
            account_name = input("請輸入帳號名稱 ex: Cash、華南銀行麻豆分行\n")
            while True:
                try:
                    amount = int(input("請輸入帳號餘額\n"))
                    break
                except ValueError:
                    print("餘額須為整數(不含逗號與小數點)，請重新輸入")
            if account_name != "Cash":
                account = input("請輸入完整帳號(含' - ') \n")
                bool, mesg = AccountCRUD.insert_account(
                    account_name, "admin", amount, account
                )
            else:
                bool, mesg = AccountCRUD.insert_account(account_name, "admin", amount)
            print(bool)
            print(mesg)
        elif function_choice == "2" and table_choice.upper() == "L":
            category_df = TransactionsCRUD.read_transaction_category()
            exist_tns_category_id = category_df["tns_category_id"].tolist()
            exist_tns_category = category_df["transaction_category"].tolist()
            while True:
                new_catagory_id = input("請輸入新增的catagory_id\n")
                if new_catagory_id in exist_tns_category_id:
                    print(f"{new_catagory_id}已存在，")
                else:
                    break
            while True:
                new_catagory_name = input("請輸入新增的category_name \n")
                if new_catagory_name in exist_tns_category:
                    print(f"{new_catagory_name}已存在，")
                else:
                    break
            new_catagory_eng_name = input("請輸入此category的英文名稱\n")
            description = input("請輸入此transation_category的詳細說明\n")
            while True:
                category_type = input("請輸入CategoryType (Income/Expense/Transfer)\n")
                if category_type in ["Income", "Expense", "Transfer"]:
                    break
                else:
                    print("請輸入正確的type(含字體大小寫)")
            financial_nature = input("請輸入財務分類\n")
            create_by = input("請輸入建檔員工編號: \n")
            available = input("請輸入是否啟用這個transaction_category? Y/N\n")
            bool, mesg = TransactionsCRUD.insert_transaction_category(
                new_catagory_id,
                new_catagory_name,
                new_catagory_eng_name,
                description,
                available,
                category_type,
                financial_nature,
                create_by,
            )
            print(bool, mesg)
        elif function_choice == "2" and table_choice.upper() == "M":
            print("此選單只能內部交易: 帳戶提現 or 現金存入；如非此功能請按0離開")
            choice = input("1:帳戶提現 2: 現金存入 3.帳戶互轉(未開放) 0:離開此選單\n")
            if choice not in ["1", "2", "3"]:
                continue
            account_infos = AccountCRUD.read_account()
            if len(account_infos) <= 1:
                print("您還沒建立兩個以上的帳戶資訊，請先執行新增帳戶")
                continue
            accounts = {
                a["id"]: {"account_name": a["account_name"], "amount": a["amount"]}
                for a in account_infos
                if a["available"] == "Y"  # 其實有點多餘，前面read_account()已經過濾過了
            }
            print(accounts)
            for id, account_info in accounts.items():
                name = account_info["account_name"]
                amount = account_info["amount"]
                print(f"帳戶id:{id}；名稱: {name} 餘額:{amount}")
            while True:
                from_account_id = None
                to_account_id = None
                # from_account_balance = 0
                if choice == "1":
                    from_account_id = int(input(f"請輸入提取帳戶id \n"))
                    to_account_id = 1

                elif choice == "2":
                    from_account_id = 1
                    to_account_id = int(input("請輸入存入帳戶id \n"))
                elif choice == "3":
                    from_account_id = int(input(f"請輸入提取帳戶id \n"))
                    to_account_id = int(input("請輸入存入帳戶id \n"))
                else:
                    print("應該前面攔掉了地說")

                from_account_info = accounts[from_account_id]
                from_account_name = from_account_info["account_name"]
                from_account_balance = from_account_info["amount"]
                if from_account_id == to_account_id:
                    print("提取與存入帳戶相同，請重新輸入!")
                elif (
                    from_account_id in accounts.keys()
                    and to_account_id in accounts.keys()
                ):
                    break
                else:
                    print("您輸入的帳戶未啟用/不存在!，請重新輸入")
            while True:
                amount = int(input("請輸入提款or 存款金額 \n"))
                if from_account_balance - amount <= 0:
                    print("餘額不足請重新輸入")
                else:
                    break

            today = date.today()
            employee_no = input("請輸入員工編號 \n")
            bool, mesg = TransactionsCRUD.insert_internal_transaction(
                "T17", today, amount, from_account_id, to_account_id, employee_no
            )
            if bool:
                print(mesg)
                print("請進行確認步驟以更新帳戶餘額")
            else:
                print(mesg)

        elif function_choice == "2" and table_choice.upper() == "N":
            income_date = input("請輸入入帳日期\n")
            income_from = input("請輸入收入來源(人名/客戶編號)\n")
            account_id = int(input("請輸入存入帳戶 1: Cash 2:麻豆農會 \n"))
            while account_id == 2:
                income_account = input("請輸入收入的可辨識帳戶\n")
                if income_account != "":
                    break
            else:
                income_account = None
            order_ids = []
            amounts = 0
            combined_incomes = int(input("合併入帳? 共幾筆? \n"))
            n = 0
            while combined_incomes > len(order_ids):
                n += 1
                order_id = input(f"請輸入第{n}筆 入賬資料:  (ex:order_id) \n")
                amount = int(input(f"請輸入第{n}筆 的入帳金額\n"))
                order_ids.append(order_id)
                amounts += amount

            else:
                print(order_ids)
            print(f"總金額為{amounts} 對嗎?")
            order_ids = ", ".join(order_ids)
            tns_category_id = input("請輸入交易類別代號\n")
            create_by = input("請輸入員工編號 \n")
            print("最後確認")
            print(
                income_date,
                income_from,
                tns_category_id,
                amounts,
                account_id,
                order_ids,
                create_by,
                income_account,
            )
            bool, mesg = IncomeCRUD.insert_income(
                income_date,
                income_from,
                tns_category_id,
                amounts,
                account_id,
                order_ids,
                create_by,
                income_account,
            )
            print(bool, mesg)
        # 加速尋找: 以上為INSERT區；以下為UPDATE區

        elif function_choice == "3" and table_choice.upper() == "C":
            employee_no = input("請輸入員工編號\n")
            column = input("請輸入修改欄位\n")
            new_data = input("請輸入更新數值\n")
            if column != "" and column != "" and new_data != "":
                _, updated_message = EmployeeTableCRUD.update_employee_table(
                    employee_no, column, new_data
                )
                print(updated_message)
            else:
                print("三個欄位不能為空")
                sys.exit(0)
        elif function_choice == "3" and table_choice.upper() == "E":
            customer_id = input("請輸入客戶編號\n")
            column = input("請輸入修改欄位\n")
            new_data = input("請輸入更新數值\n")
            if customer_id != "" and column != "" and new_data != "":
                if column == "payment_method" and new_data == "Transfer":
                    transfer_account = input("請輸入轉帳帳戶\n")
                    _, updated_message = CustomerTableCRUD.update_customer(
                        customer_id, column, new_data
                    )
                    print(updated_message)
                    _, updated_message = CustomerTableCRUD.update_customer(
                        customer_id, "transfer_account", transfer_account
                    )
                    print(updated_message)
                elif column == "payment_method" and new_data not in [
                    "Cash",
                    "Transfer",
                ]:
                    print("修改付款方式的話不能只改付款方式欄位")

                else:
                    _, updated_message = CustomerTableCRUD.update_customer(
                        customer_id, column, new_data
                    )
                    print(updated_message)
            else:
                print("三個欄位不能為空")
                sys.exit(0)
        elif function_choice == "3" and table_choice.upper() == "G":
            while True:
                order_id = input("請輸入欲更新的訂單編號: \n")
                order_info = OrderTableCRUD.read_order_table(order_id)
                if len(order_info) == 1:
                    print(order_info)
                    confirm = input("確認是否要修改這筆 Y/N \n")
                    if confirm.upper() == "Y":
                        break
                else:
                    choose = input(
                        f"資料庫查無{order_id}的資料，繼續查詢? Y/N\n"
                    ).upper()
                    if choose != "Y":
                        break
            while len(order_info) == 1:
                update_choice = input(
                    "請選擇更新類別 1:訂單狀態更新(已出貨) 2:訂單狀態更新(已收款) 3.訂單狀態更新(訂單取消) U.訂單資料更新  0:放棄\n"
                )
                if update_choice == "0":
                    break
                elif update_choice.upper() == "U":
                    update_columns = [
                        "subtotal",
                        "shipment_fee",
                        "ship_date_requested",
                        "customer_id",
                        "receiver_name",
                        "receiver_phone",
                        "receiver_address",
                        "payment_method",
                        "transfer_account",
                        "order_notes",
                    ]
                    column = input("請輸入修改欄位 Enter=返回 \n")
                    if column == "":
                        continue
                    if column not in update_columns:
                        print(f"欄位{column}不可修改")
                        continue
                    old_data = order_info[0][column]
                    print(f"目前的值:{old_data}")
                    new_data = input("請輸入更新數值\n")
                    if new_data == "":
                        print("更新數值不能為空")
                        continue

                    if column in ["product_code", "qty"]:
                        # 改產品編號時，品名與規格要跟著一起改
                        print("產品、數量不可改變，請取消訂單以重新進行排序")
                        break
                    elif column == "customer_id":
                        # 改客戶編號時，要留意客戶資料表的更新狀態
                        print("客戶資料請先從客戶表修改")
                        new_customer_info = CustomerTableCRUD.read_customer_table(
                            customer_id=new_data
                        )
                        if not new_customer_info:
                            print(f"查無客戶編號{new_data}")
                            continue
                        print(new_customer_info)
                        cunstomer_info_confirm = input(
                            f"確認將{order_id}的客戶資料改為{new_customer_info[0]["customer_id"],new_customer_info[0]["customer_name"]}? Y/N \n"
                        )
                        if cunstomer_info_confirm.upper() != "Y":
                            continue
                        else:
                            updates = {column: new_data}
                    else:
                        updates = {column: new_data}
                    confirm = input(f"確認將{order_id}更新為{updates}? Y/N \n")
                    if confirm.upper() != "Y":
                        continue
                    for update_column, value in updates.items():
                        # 品名或規格沒變就不用寫入
                        if (
                            update_column != column
                            and order_info[0][update_column] == value
                        ):
                            continue
                        updated, update_message = OrderTableCRUD.update_order(
                            order_id,
                            update_column,
                            order_info[0][update_column],
                            value,
                        )
                        print(update_message)
                        if not updated:
                            break
                    # 重新讀取，讓下一次修改拿到最新的舊值
                    order_info = OrderTableCRUD.read_order_table(order_id)
                    print(order_info)
                elif update_choice == "1":
                    shipment_date = input("請輸入出貨日期\n")
                    update_result = OrderTableCRUD.order_shipping(
                        order_id, shipment_date
                    )
                    print(update_result)
                    break
                elif update_choice == "2":
                    payment_method = input("請輸入收款方式: 1:Cash  2: Transfer\n")
                    if payment_method == "1":
                        payment_method = "Cash"
                        transfer_account = None
                    elif payment_method == "2":
                        payment_method = "Transfer"
                        transfer_account = input("請輸入匯出帳戶\n")
                    else:
                        print("無該收款方式，取消輸入")
                        break
                    payment_reciving_date = input("請輸入收款日期:\n")
                    update_result = OrderTableCRUD.order_complete(
                        order_id,
                        payment_reciving_date,
                        payment_method,
                        transfer_account,
                    )
                    print(update_result)
                    break
                elif update_choice == "3":
                    break
                else:
                    print("訂單資料更新無此選項")
                    break
        elif function_choice == "3" and table_choice.upper() == "D":
            column_info = database_manager.check_table_columns("products")
            columns = [obj[1] for obj in column_info]
            print(columns)
            while True:
                update_column = input("請輸入修改的欄位 \n")
                if update_column in columns:
                    break
                else:
                    print(f"the column:{update_column} is not in table")
            product_code = input("請輸入修改的產品編號: \n")
            old_value = input("請輸入修改欄位原值 \n")
            new_value = input("請輸入該欄位欲更新的值\n")
            updated_full_data = ProductsTableCRUD.update_product_info(
                product_code, update_column, old_value, new_value
            )
            print(updated_full_data)

            break
        elif function_choice == "3" and table_choice.upper() == "I":
            category_df = ExpenditureCRUD.read_expenditure_category()
            active_categoris = category_df.loc[
                category_df["available"] == "Y", "categories_id"
            ].tolist()
            deactive_categoris = category_df.loc[
                category_df["available"] == "N", "categories_id"
            ].tolist()
            category_id = input("請輸入要更改的category_id \n")
            if category_id in active_categoris:
                confirm = input(
                    f"類別id {category_id} 已啟用，確定改成停用? Y/N \n"
                ).upper()
                if confirm == "Y":
                    available = False
                else:
                    break
            elif category_id in deactive_categoris:
                confirm = input(
                    f"類別id {category_id} 已停用，確定啟用? Y/N \n"
                ).upper()
                if confirm == "Y":
                    available = True
                else:
                    break
            else:
                print("查無category_id!")
                break
            bool, mesg = ExpenditureCRUD.update_category_available(
                category_id, available
            )
            print(bool)
            print(mesg)
        elif function_choice == "3" and table_choice.upper() == "K":
            print(
                "本功能僅用於【硬刪除】交易紀錄、支出紀錄、收款紀錄後 執行。 "
                "【軟刪除】(駁回) 不須執行此功能"
            )
            print("如果是硬刪除 內部交易紀錄，請記得來執行兩次(對兩個帳戶都重新update)")
            account_id = input("請輸入更新的帳戶 1:Cash 2:麻豆農會 \n")
            if account_id == "1":
                account = "Cash"
                id = str(account_id)
            elif account_id == "2":
                account = "麻豆農會"
                id = str(account_id)
            else:
                print("目前無其他帳戶，請重新操作")
                continue
            account_info = AccountCRUD.read_account(account_name=account)
            print(account_info)
            if account_info == []:
                print("目前無此帳戶")

            origin_amount = account_info[0]["amount"]
            while True:
                amount = int(input("請輸入稍早硬刪除時，該筆紀錄的金額(如果硬刪除的紀錄是支出請加打負號) 0:退出 \n")) #fmt:skip
                if amount == 0:
                    break
                reversed_amount = int(input("請輸入你計算後的回復額 \n"))
                # 防呆設計，你先算過後，程式再算一次以強化資訊正確性。
                print(f"{origin_amount} - {amount} = {reversed_amount}")
                if reversed_amount == origin_amount - amount:
                    confirm = input(f"餘額即將更新為{reversed_amount}，確認更新? Y/N \n").upper() #fmt:skip
                    if confirm == "Y":
                        bool, mes = AccountCRUD.update_amount(
                            id, reversed_amount, "admin"
                        )
                        print(bool, mes)
                    break
                else:
                    print("金額不一致，請重新確認!")
            if amount < 0:
                print("再次提醒!如果是內部轉帳；請記得再次執行一次將另一帳戶update!")

        elif function_choice == "3" and table_choice.upper() == "L":
            category_df = TransactionsCRUD.read_transaction_category()
            active_categoris = category_df.loc[
                category_df["available"] == "Y", "tns_category_id"
            ].tolist()
            deactive_categoris = category_df.loc[
                category_df["available"] == "N", "tns_category_id"
            ].tolist()
            category_id = input("請輸入要更改的category_id \n")
            if category_id in active_categoris:
                confirm = input(f"類別id {category_id} 已啟用，確定改成停用? Y/N \n").upper() #fmt:skip
                if confirm == "Y":
                    available = False
                else:
                    break
            elif category_id in deactive_categoris:
                confirm = input(f"類別id {category_id} 已停用，確定啟用? Y/N \n").upper() #fmt:skip
                if confirm == "Y":
                    available = True
                else:
                    break
            else:
                print("查無tns_category_id!")
                break
            bool, mesg = TransactionsCRUD.update_transaction_category(
                category_id, available
            )
            print(bool)
            print(mesg)
        elif function_choice == "3" and table_choice.upper() == "M":
            print("本功能只能進行內部轉帳的確認；其他確認帳務請從其他入口進行")
            tns_id = input("請輸入要確認的交易紀錄id:\n")
            confirm_by = input("請輸入確認人之員工編號\n")
            bool, mesg = TransactionsCRUD.confirm_internal_transaction(
                tns_id, confirm_by
            )
            print(bool, mesg)

        elif function_choice == "3" and table_choice.upper() == "N":
            income_id = input("請輸入要確認的收入id\n")
            while True:
                employee = input("請輸入確認者的員工編號\n")
                if employee not in ["SHR06", "SHR08", "admin"]:
                    print("您無權限進行確認")
                    sys.exit()
                else:
                    break
            bool, mesg = IncomeCRUD.confirm_income(income_id, employee)
            print(bool, mesg)

        # 加速尋找: 以上為UPDATE區；以下為DELETE區

        elif function_choice == "D" and table_choice.upper() == "B":
            rows = WorkingTimeTableCRUD.read_work_time_table()
            while len(rows) > 0:
                delect_row_id = int(input("刪除哪一筆id\n"))
                delete_result = WorkingTimeTableCRUD.delete_work_time(delect_row_id)
                print(delete_result)
                continue_delete = input("繼續刪除? Y/N \n").upper()
                if continue_delete == "Y":
                    continue
                else:
                    break
            else:
                print("工時表格已無紀錄")
        elif function_choice == "D" and table_choice.upper() == "A":
            rows = UserTableCRUD.read_user_table()
            for row in rows:
                print(row)
            while len(rows) > 0:
                delect_row_id = int(input("刪除哪一筆id\n"))
                delete_result = UserTableCRUD.delete_user(delect_row_id)
                print(delete_result)
                continue_delete = input("繼續刪除? Y/N \n").upper()
                if continue_delete == "Y":
                    continue
                else:
                    break
            else:
                print("使用者表格已無紀錄")
        elif function_choice == "D" and table_choice.upper() == "D":
            rows = ProductsTableCRUD.read_products_table()
            for row in rows:
                print(row)
            while len(rows) > 0:
                delect_row_id = int(input("刪除哪一筆id\n"))
                delete_result = ProductsTableCRUD.delete_product(delect_row_id)
                print(delete_result)
                continue_delete = input("繼續刪除? Y/N \n").upper()
                if continue_delete == "Y":
                    continue
                else:
                    break
            else:
                print("產品規格售價表格已無紀錄")
        elif function_choice == "D" and table_choice.upper() == "C":
            rows = EmployeeTableCRUD.read_employee_table()
            for row in rows:
                print(row)
            while len(rows) > 0:
                delect_row_id = int(input("刪除哪一筆id\n"))
                delete_result = EmployeeTableCRUD.delete_employee(delect_row_id)
                print(delete_result)
                continue_delete = input("繼續刪除? Y/N \n").upper()
                if continue_delete == "Y":
                    continue
                else:
                    break
            else:
                print("員工資料表格已無紀錄")
        elif function_choice == "D" and table_choice.upper() == "E":
            rows = CustomerTableCRUD.read_customer_table()
            if rows is None:
                break
            for row in rows:
                print(row)
            data_len = len(rows)
            while data_len > 0:
                delect_row_id = int(input("刪除哪一筆id\n"))
                delete_result = CustomerTableCRUD.delete_customer(delect_row_id)
                print(delete_result)
                data_len -= 1
                continue_delete = input("繼續刪除? Y/N \n").upper()
                if continue_delete == "Y":
                    continue
                else:
                    break
            else:
                print("客戶表格已無紀錄")
        elif function_choice == "TOTAL" and table_choice.upper() == "B":
            data = WorkingTimeTableCRUD.read_work_time_total()
            print(data)
            break
        elif function_choice == "D" and table_choice.upper() == "F":
            rows = RoleTableCRUD.read_role()
            while len(rows) > 0:
                delect_row_id = int(input("刪除哪一筆id\n"))
                delete_result = RoleTableCRUD.delete_role(delect_row_id)
                print(delete_result)
                continue_delete = input("繼續刪除? Y/N \n").upper()
                if continue_delete == "Y":
                    continue
                else:
                    break
            else:
                print("工時表格已無紀錄")
        elif function_choice == "D" and table_choice.upper() == "G":
            rows = OrderTableCRUD.read_order_table()
            while len(rows) > 0:
                order_id = input("刪除哪一筆的訂單編號\n")
                bool, internal_id, id_type = check_internal_id_format(order_id)
                # print(id_type)
                if id_type == "order_id":
                    delete_result = OrderTableCRUD.delete_order(order_id)
                    print(delete_result)
                    continue_delete = input("繼續刪除? Y/N \n").upper()
                    if continue_delete == "Y":
                        continue
                    else:
                        break
                else:
                    print("輸入格式非訂單編號，請重新輸入 \n")
            else:
                print("訂單表格已無紀錄")
        elif function_choice == "XLSX" and table_choice.upper() == "G":
            print("匯出今年完整訂單表")
            start_date, today, end_date = default_date_range("orders")
            year = today.year
            base_location = get_file_export_path()
            df = OrderTableCRUD.read_order_for_xlsx(year, customer_info=True)
            # print(df)
            filename = input("請輸入存檔檔名 ENTER=今天 \n") or str(today)
            filename += ".xlsx"
            file_path = os.path.join(base_location, filename)
            # print(file_path)
            df.to_excel(file_path, engine="openpyxl", index=False)
            print(f"今年完整訂單已匯出，檔案位址為:{file_path}")

            pass

        elif function_choice == "D" and table_choice.upper() == "I":
            category_id = input("請輸入要刪除的category_id \n")
            category_df = ExpenditureCRUD.read_expenditure_category()
            category = category_df.loc[category_df["categories_id"] == category_id]
            if category.empty:
                print(f"查無category_id {category_id}")
                continue
            name = category["name"].iloc[0]
            confirm = input(f"確認刪除類別 {category_id} {name}? Y/N \n").upper()
            if confirm != "Y":
                print("取消刪除")
                continue
            bool, mesg = ExpenditureCRUD.delete_expenditure_category(category_id)
            print(bool, mesg)
        elif function_choice == "D" and table_choice.upper() == "J":
            expenditure_id = input("請輸入要刪除哪筆支出紀錄的id \n")
            expenditures = ExpenditureCRUD.read_expenditure(id=expenditure_id)
            if not expenditures:
                print(f"找不到支出紀錄{expenditure_id}")
                continue
            expenditure = expenditures[0]
            print(expenditure)
            # 只有已確認的紀錄扣過款，需要手動回復餘額
            if expenditure["confirmed"] == "Y":
                notice = (
                    f"此筆已確認扣款，刪除後餘額不會回復，請手動將帳戶"
                    f"{expenditure['account_name']}"
                    f"(id={expenditure['account_id']})加回{expenditure['amount']}"
                )
            else:
                notice = "此筆尚未扣款，不需回復帳戶餘額"
            print(notice)
            confirm = input(f"確認刪除支出紀錄{expenditure_id}? Y/N \n").upper()
            if confirm != "Y":
                print("取消刪除")
                continue
            bool, mes = ExpenditureCRUD.delete_expenditure2(expenditure_id)
            print(mes)
            if bool:
                # 刪除後查不到紀錄了，所以再提示一次
                print(notice)
        elif function_choice == "D" and table_choice.upper() == "K":
            account_infos = AccountCRUD.read_account()
            account_id_list = [x["id"] for x in account_infos]
            while True:
                deactive_account_id = int(input("請輸入停用帳戶: 1:Cash 2:麻豆農會 \n"))
                if deactive_account_id in account_id_list:
                    break
                else:
                    print("查無帳號!")
            bool, mesg = AccountCRUD.delete_account(deactive_account_id, method="soft")
            print(bool, mesg)
        elif function_choice == "D" and table_choice.upper() == "L":
            delect_category_id = input("請輸入欲刪除的交易類別id \n")
            bool, meg = TransactionsCRUD.delete_transaction_category(delect_category_id)
            print(bool, meg)

        elif function_choice == "D" and table_choice.upper() == "M":
            transaction_id = input("請輸入要刪除哪筆交易紀錄的id \n")
            bool, mes = TransactionsCRUD.delete_transactions(transaction_id)
            print(bool)
            print(mes)
            if bool:
                print("請務必去3-K update 帳戶餘額，避免帳戶金額對不上!")
        elif function_choice == "D" and table_choice.upper() == "N":
            income_id = input("請輸入要刪除哪筆入帳紀錄的id \n")
            bool, mes = IncomeCRUD.delete_income(income_id)
            print(bool)
            print(mes)
            if bool:
                print("請務必去3-K update 帳戶餘額，避免帳戶金額對不上!")

        # 加速尋找: 以上為DELETE區；以下為測試區

        elif function_choice == "T" and table_choice.upper() == "D":
            # df = OrderTableCRUD.read_order_for_xlsx(2026)
            # print(df)
            print("功能測試結束，測試段落均刪除")
            break

        elif function_choice == "T" and table_choice.upper() == "P":
            print("功能測試結束，測試段落均刪除")
            break

        elif function_choice == "T" and table_choice.upper() == "G":
            print("功能測試結束，測試段落均刪除")
            pass
        elif function_choice == "T" and table_choice.upper() == "E":
            print("功能測試結束，測試段落均刪除")
            pass

        elif function_choice == "T" and table_choice.upper() == "B":
            print("功能測試結束，測試段落均刪除")
            pass

        else:
            print("無效的選擇，請重新輸入。")
            break


if __name__ == "__main__":
    main()
    # boll=has_db_file()
    # # print(boll)
    # Excel_PATH_ABS=r"D:\從桌面移過來較無使用的檔案\藥劑刪減會議\不符合bluesign明細\逐月資料\整理Python\好事成雙\schema.xlsx"
    # customer_table=pd.read_excel(Excel_PATH_ABS,sheet_name="客戶資料表",engine="openpyxl",dtype={"customer_phone": str})
    # tester_phone=customer_table["customer_phone"]
    # print(tester_phone)
    # import datetime
    # input_date=check_datetime_formuler("2024.8.6")
    # print(input_date)
