Что исправлено:

1) templates/site/clubs_list.html снова показывает club.preview_image в карточках клубов.
   Это поведение было в рабочем коммите: превью используется как логотип карточки.
   Фото клуба остаётся в detail_image и показывается на странице клуба.

2) Добавлена команда copy_normal_media_for_render.
   Она копирует media-файлы на Render, но НЕ удаляет и НЕ пересоздаёт клубы, события, новости и студии в базе.

Render Build Command после того, как контент уже восстановлен:

pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py copy_normal_media_for_render

Не используйте restore_normal_render_content на каждом деплое, иначе изменения из админки будут сбрасываться к fixture.
