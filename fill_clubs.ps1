Write-Host "Заполняю клубы Фрунзенского района..." -ForegroundColor Cyan
python manage.py seed_frunz_clubs
Write-Host "Готово. Запустите: python manage.py runserver" -ForegroundColor Green
