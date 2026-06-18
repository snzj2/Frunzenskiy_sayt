ФИНАЛЬНЫЙ ФИКС СТУДИЙ

Что внутри:
- миграция apps/clubs/migrations/0007_studio_social_url.py для поля social_url у Studio;
- команда seed_frunz_all, которая сама запускает migrate и заполняет клубы + студии;
- команда seed_frunz_studios;
- шаблоны списка и страницы студии;
- фото студий и логотипы клубов.

Как запускать в PyCharm:
1) Остановить сервер: Ctrl + C
2) Распаковать архив в корень проекта E:\ПИТОН\backendfrunz с заменой файлов.
3) Выполнить:
   python manage.py seed_frunz_all
   python manage.py runserver

Проверка:
- http://127.0.0.1:8000/clubs/
- В админке должны появиться модели: Клубы / площадки, Направления студий, Студии.
