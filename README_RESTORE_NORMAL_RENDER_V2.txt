Этот патч исправляет прошлую ошибку File name too long:
- в снимке media оставлены только файлы, которые реально используются сайтом;
- все пути в fixture сделаны безопасными ASCII-именами;
- лишние seed-команды больше не нужны.

ВАЖНО перед применением:
1) Удалите старый снимок media из индекса Git:
   git rm -r --cached --ignore-unmatch apps/core/normal_media_snapshot

2) Удалите старую папку локально:
   rm -rf apps/core/normal_media_snapshot
   На Windows CMD:
   rmdir /s /q apps\core\normal_media_snapshot

3) Распакуйте этот архив в корень проекта с заменой файлов.

4) Закоммитьте:
   git add config/settings.py config/urls.py templates/site/clubs_list.html apps/core/management/commands/restore_normal_render_content.py apps/core/management/commands/fix_media_for_render.py apps/core/fixtures/frunzenskiy_normal_content.json apps/core/normal_media_snapshot README_RESTORE_NORMAL_RENDER_V2.txt
   git commit -m "Restore normal content with safe media filenames"
   git push origin main

Build Command на Render:
   pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py restore_normal_render_content

После этого: Manual Deploy -> Clear build cache & deploy.

Ожидаемый результат после команды:
- мероприятий: 3
- новостей: 3
- клубов/площадок: 18
- студий: 61
