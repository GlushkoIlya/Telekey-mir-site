# Разработка, проверки и публикация

## Локальная работа
Сайт не требует Node.js build step. Для локального просмотра можно запустить простой сервер:
```bash
python -m http.server 8000
```
Затем открыть `http://localhost:8000/`. Не открывайте страницы через `file://`, если проверяете загрузку JSON, манифестов или модулей.

## Проверки
```bash
python -m pip install Pillow
python tools/audit_site_images.py
python -m json.tool videos/diaries/manifest.json
git diff --check
```
Дополнительно проверьте все страницы в браузере, мобильные размеры, ссылки, embeds и доступность локальных файлов.

## GitHub Pages
- Workflow: `.github/workflows/pages.yml`.
- Источник: ветка `main`.
- После merge GitHub Actions запускает build/deploy.
- Ссылка на сайт: https://glushkoilya.github.io/Telekey-mir-site/
- Не путайте успешное слияние PR с завершённой публикацией. Проверяйте run для точного SHA.

## PR checklist
- [ ] Изменение сделано в отдельной ветке.
- [ ] Факты и медиа имеют подтверждённые источники.
- [ ] Не добавлены секреты или персональные данные.
- [ ] Проверены пути к локальным ресурсам и JSON.
- [ ] Проверены desktop/mobile и reduced motion.
- [ ] `git diff --check` без ошибок.
- [ ] В PR описаны изменения и проверки.
- [ ] После merge workflow deploy завершился success.

## Отказ публикации
Если deploy упал, откройте job logs, найдите шаг с ошибкой, исправьте её отдельным коммитом и дождитесь нового успешного workflow. Не называйте сайт обновлённым до успешного статуса.
