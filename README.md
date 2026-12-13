# INTRODUCTION
This project is a Web-based internal management system developed for "好勢成雙林園". It currently features a secure login system alongside comprehensive employee profiles and work hour tracking.

Additional features are actively under development, including financial management, order processing, and customer relationship management (CRM) modules.

## Tech Stack
- Backend: Python (Flask, SQLite)
- Frontend: HTML, CSS, JavaScript

# FEATURES
* 🔒 **User Authentication**: Secure login system for internal staff.
* 👥 **Employee Management**: Record employee profiles and track work durations.
* ⏳ **Upcoming Features**: Financial tracking, order management, and CRM.


## Change Logs
* v1.1.0 Add a section to display detailed work hours as requested by the user.(2026-09-08)
* V1.2.0 Add a section to build an order.(2026-11-17)

## Author
* Lawry Lin (also known as Seed Lin)
* GitHub: https://github.com/lawrywll991


## Installation
```bash
pip install -r requirements.txt
python setup.py
python doubleLuck.py
```
- For non-technical users, please refer to USER_GUIDE.md.

```
# Project Structure
Project/
│
├── config.py
├── setup.py
├── doubleLuck.py
├── .env
├── requirements.txt
├── README.md
│
├── templates/      HTML templates
│
└── SQLmaintain/    Database operation modules
```

# Roadmap
- [] Order Management System
- [] Financial Management System

Additional features and enhancements will be added as the project evolves.

# Screenshots
![登入畫面](show%20up%20photos/IMG_6668.PNG)
![主功能頁](show%20up%20photos/IMG_6670-1.png)
![主功能頁-查詢自己已記錄的工時](show%20up%20photos/IMG_6671.PNG)
![暫時性登入後才可重設密碼](show%20up%20photos/IMG_6677.PNG)

![工時紀錄功能](show%20up%20photos/IMG_6672.PNG)
![工時輸入成功](show%20up%20photos/IMG_6673.PNG)
![工時輸入失敗](show%20up%20photos/IMG_6674.PNG)

![訂單輸入頁面](show%20up%20photos/IMG_6676.PNG)
![查詢個人保留額](show%20up%20photos/IMG_6681.png)
![查詢個人訂單及出貨排序](show%20up%20photos/IMG_6678.png)
## Author

GitHub: https://github.com/lawrywll991

### Prerequisites
* Python 3.12+

