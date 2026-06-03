Восстановление нормального проекта на Render

Этот патч исправляет две проблемы:
1) Убирает лишние мероприятия, которые добавлялись из-за команды seed_frunz_clubs.
2) Возвращает фотографии и пути ровно из нормального локального проекта.

Что внутри:
- apps/core/normal_media_snapshot/ — снимок папки media из нормального проекта.
- apps/core/fixtures/frunzenskiy_normal_content.json — снимок записей из нормальной базы: 3 мероприятия, 3 новости, 18 клубов, 61 студия.
- restore_normal_render_content.py — команда, которая копирует media и восстанавливает записи.
- fix_media_for_render.py — безопасная замена старой команды; если старый Build Command всё ещё вызывает fix_media_for_render, он теперь тоже восстановит нормальный проект.
- config/settings.py и config/urls.py — исправляют отдачу /media/ на Render.
- templates/site/clubs_list.html — возвращён вариант из нормального проекта: карточки клубов берут preview_image, а не detail_image.

Правильный Build Command для Render:

pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py restore_normal_render_content

После применения:
1. Распакуйте архив в корень проекта с заменой файлов.
2. Выполните:
   git add config/settings.py config/urls.py templates/site/clubs_list.html apps/core/management/commands/restore_normal_render_content.py apps/core/management/commands/fix_media_for_render.py apps/core/fixtures/frunzenskiy_normal_content.json apps/core/normal_media_snapshot README_RESTORE_NORMAL_RENDER.txt
   git commit -m "Restore normal Render content and media"
   git push origin main
3. В Render замените Build Command на правильный выше.
4. Manual Deploy -> Clear build cache & deploy.

Важно: уберите из Build Command команды seed_frunz_clubs, seed_info_events, seed_three_news, seed_dobrocenter_actions. Они больше не нужны для этой версии, потому что restore_normal_render_content сам возвращает нормальный снимок проекта.
