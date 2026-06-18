ПАТЧ: 3 новости для раздела «Новости»

Состав патча:
- apps/core/management/commands/seed_three_news.py
- apps/core/seed_assets/news_images/*.png

Как применить:
1. Распаковать архив в корень проекта, где лежит manage.py, с заменой файлов.
2. Выполнить:
   python manage.py seed_three_news
3. Запустить сайт:
   python manage.py runserver

Команда создаёт/обновляет 3 новости:
- kontrakt-na-voennuyu-sluzhbu-vs-rf, дата 01.01.2026
- proydi-put-pobedy, дата 19.05.2026
- itogi-raboty-gorodskogo-pravitelstva-2025, дата 15.05.2025

Статус у всех новостей: Опубликовано.
Показывать на главной: выключено.
Превью и галерея копируются в media/news/...
