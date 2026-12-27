# DocSafe Vault (Django + MySQL)
Needs Python 3.10+ and XAMPP (only MySQL has to be running; Apache is only for phpMyAdmin).

1. In phpMyAdmin (http://localhost:8080/phpmyadmin), import `create_database.sql`.
2. In a terminal inside this folder:

       python -m venv venv
       venv\Scripts\activate
       pip install -r requirements.txt
       python manage.py makemigrations vault
       python manage.py migrate
       python manage.py seed
       python manage.py runserver

3. Open http://127.0.0.1:8000  (demo@example.com / Demo@1234)

Email reminders: set SMTP values in `docsafe/settings.py`, then run daily:
`venv\Scripts\python.exe manage.py send_reminders`

Local demo only: DEBUG is on, files are not encrypted, no login rate limit or password reset.
