# Tarragon Automation Hub - website

Django site for cranes, forklifts, container sales and logistics. Runs on SQLite (local) or MySQL (cPanel).

Quick start (local):

    pip install -r requirements.txt
    cp .env.example .env
    python manage.py migrate
    python manage.py setup_roles
    python manage.py createsuperuser
    python manage.py seed_demo      # optional placeholder content
    python manage.py runserver

Full cPanel deployment, staff accounts and routine tasks: see deploy/DEPLOY.md.
