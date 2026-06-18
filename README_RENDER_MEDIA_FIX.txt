Фикс фотографий на Render

Что изменено:
1) config/settings.py
   MEDIA_URL теперь начинается с /media/.
   MEDIA_ROOT можно переопределить через env MEDIA_ROOT, по умолчанию BASE_DIR/media.

2) config/urls.py
   /media/... отдаётся и при DEBUG=False.

3) templates/site/clubs_list.html
   Карточки клубов сначала берут detail_image, затем preview_image.

4) apps/core/management/commands/fix_media_for_render.py
   Команда копирует tracked изображения из static/frunz и apps/core/seed_assets в MEDIA_ROOT,
   обновляет пути для клубов, студий, мероприятий, главной и Доброцентра.

Что поставить в Render -> Build Command:

pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py seed_frunz_clubs --activate-all && python manage.py seed_info_events && python manage.py seed_three_news && python manage.py seed_dobrocenter_actions && python manage.py fix_media_for_render

После этого сделайте Manual Deploy -> Clear build cache & deploy.

Важно:
- Если вы загружаете новые фото через админку после деплоя, для постоянного хранения нужен Render Disk или Cloudinary/S3.
- Этот фикс восстанавливает фотографии, которые уже есть в проекте в static/frunz и apps/core/seed_assets.
