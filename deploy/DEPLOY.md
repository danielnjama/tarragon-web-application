# Deploying on shared cPanel (and the preview subdomain)

Works on cPanel shared hosting with **Setup Python App** (Passenger). No VPS needed.

## 1. Local preview first
```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # then edit .env (SQLite is the default)
python manage.py migrate
python manage.py setup_roles         # creates Content Editors / Content Viewers groups
python manage.py createsuperuser     # your super admin account
python manage.py seed_demo           # optional: starter content + PLACEHOLDER images
python manage.py runserver
```
Open http://127.0.0.1:8000 (site) and http://127.0.0.1:8000/admin (admin).

Set `DEBUG=True` in `.env` while testing locally. Keep `DEBUG=False` on the server.

## 2. Switch to MySQL on cPanel
1. cPanel > MySQL Databases: create a database and user, and grant ALL PRIVILEGES.
2. In `.env`, set `DB_ENGINE=mysql` and the `DB_*` values.
3. Uncomment `mysqlclient` in `requirements.txt` and install it.

## 3. Upload to a subdomain for owner review
1. cPanel > Subdomains: create `preview` (for example `preview.tarragonautomation.co.ke`).
2. cPanel > Setup Python App > Create Application:
   - Python version: 3.11 or newer
   - Application root: `preview_app` (a folder outside public_html, for example `/home/USER/preview_app`)
   - Application URL: `preview.tarragonautomation.co.ke`
   - Application startup file: `passenger_wsgi.py`
   - Application entry point: `application`
3. Upload the project files into the application root (File Manager or Git).
4. Create the `.env` on the server (copy of your local one, with `DEBUG=False`, the right `ALLOWED_HOSTS`, `SITE_URL`, and `MEDIA_ROOT`).
5. In the Python App page, copy the "Enter to virtual environment" command and run it in Terminal, then:
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py setup_roles
   python manage.py createsuperuser
   python manage.py collectstatic --noinput
   ```
6. Click **Restart** in the Python App page after any change.

Media (uploaded photos) goes to `MEDIA_ROOT`. Use a folder inside `public_html`, for example `/home/USER/public_html/preview/media`, so Apache serves photos directly and quickly. Copy `deploy/media.htaccess` into that folder as `.htaccess`.

Static files (CSS, JS) are served by WhiteNoise from the app, compressed and cached.

## 4. Going live
Repeat step 3 for the main domain once the owner has approved. Keep WordPress running until then.

## Staff accounts (no coding needed)
- Log in to `/admin` as the super admin.
- Admin > Users > Add user. Tick **Staff status**, then add the user to **Content Editors** (can add and edit content) or **Content Viewers** (read-only).
- Group permissions can be changed under Admin > Groups.

## Routine tasks
- New project: Portfolio > Projects > Add. Upload the cover photo, add gallery photos and videos (paste YouTube/Vimeo links) under "Project gallery items".
- Homepage rotation: tick "Bookmark for homepage" on any gallery photo, or "Bookmark cover for homepage" on a project. Five are shown at random on each visit.
- Hide the quote form: set `CONTACT_FORM_ENABLED=False` in `.env`, then restart.
- Turn off the human check: `CAPTCHA_ENABLED=False`.
- WhatsApp button: set `WHATSAPP_NUMBER` (digits only with country code, such as 2547XXXXXXXX), then restart.
- Quote emails: `QUOTE_RECIPIENTS` takes a comma-separated list. Enquiries are also saved under Admin > Enquiries.

## Keeping it fast and lean
- Photos are resized to 1600 px wide and recompressed on upload, which keeps each file typically under a few hundred KB.
- Videos are never uploaded. They embed from YouTube or Vimeo, so they do not use your hosting space or inodes.
- Homepage bookmarks are cached and only 5 are drawn per visit, so large bookmark lists do not slow the page.
- Images below the fold load lazily. Cache files are kept in the `cache/` folder inside the app.
- Clear cache if needed: `python manage.py shell -c "from django.core.cache import cache; cache.clear()"`.
