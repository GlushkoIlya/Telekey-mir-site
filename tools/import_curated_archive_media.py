#!/usr/bin/env python3
"""Import a small, verified set of non-identifying facility photos from the archive."""
# Re-runnable importer: copies only the approved facility-photo shortlist.
# The archive is retained as a separate Actions artifact.
from pathlib import Path
import csv
import re
import shutil
from PIL import Image

ARCHIVE = Path("archive")
DEST = Path("photos/places")
FILES = {
    "camp-summer2025__t-slds-bgimg__001__photo.jpg": "archive-summer-2025-grounds.jpg",
    "camp-summer2025__t-slds-bgimg__003__xxxl.png": "archive-summer-2025-cabins.png",
    "camp-summer2025__t-slds-bgimg__005__photo-2024-05-18-10.jpg": "archive-summer-2025-bedroom.jpg",
    "camp-summer2025__t-slds-bgimg__007__photo-2024-05-18-10.jpg": "archive-summer-2025-dining-room.jpg",
    "camp-summer2025__t905-image__003__photo-2025-03-18-19.jpg": "archive-summer-2025-wash-area.jpg",
    "camp-summer2025__t905-image__005__xxxl-1.png": "archive-summer-2025-building.png",
}

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    rows = []
    for source_name, target_name in FILES.items():
        matches = list(ARCHIVE.rglob(source_name))
        if not matches:
            raise SystemExit(f"Не найден файл архива: {source_name}")
        source = matches[0]
        with Image.open(source) as im:
            width, height = im.size
            fmt = im.format
        if width < 800 or height < 500:
            raise SystemExit(f"Слишком маленькое изображение: {source_name} ({width}x{height})")
        target = DEST / target_name
        shutil.copy2(source, target)
        rows.append((target_name, fmt, width, height, source_name))
        print(f"IMPORTED {target} | {fmt} | {width}x{height}")

    page = Path("places.html")
    html = page.read_text(encoding="utf-8")
    old_feature = '<div class="place-feature"><img src="https://static.tildacdn.com/tild3535-3731-4863-b539-323130373933/_1.png" alt="Команда Телекей КЭМП на официальном фото"><div class="place-feature-note"><span>✳︎</span><strong>ПРОСТРАНСТВО<br>ДЛЯ СВОИХ</strong></div></div>'
    new_feature = '<div class="place-feature"><img src="photos/places/archive-summer-2025-grounds.jpg" alt="Общий вид территории летней площадки из фотоархива 2025 года" loading="lazy"><div class="place-feature-note"><span>✳︎</span><strong>ПРОСТРАНСТВО<br>ДЛЯ СВОИХ</strong></div></div>'
    if old_feature not in html:
        raise SystemExit("Не найден ожидаемый блок place-feature; страницу не меняю.")
    html = html.replace(old_feature, new_feature, 1)

    old_note = '<div class="place-photo-note"><img src="https://s7.planeta.ru/i/4389f8/1770997507664_renamed.jpg" alt="Летняя активность детей и команды на площадке"><div><span class="section-kicker">ГДЕ МЫ — ТАМ ДОМ</span><h2>Атмосферу создают<br><em>люди рядом.</em></h2><p>Фото площадок, комнат и инфраструктуры будем расширять по мере добавления актуальных снимков конкретных баз.</p></div></div>'
    new_note = """<div class="places-archive-block">
  <div class="gallery-section-heading"><span class="section-kicker">ФОТОАРХИВ ПЛОЩАДКИ · 2025</span><p>Снимки инфраструктуры из официального архива летней смены 2025 года. Это архивные фотографии, а не подтверждение комплектации или состояния площадки в сезоне 2027.</p></div>
  <div class="places-archive-gallery" aria-label="Архивные фотографии инфраструктуры летней площадки">
    <figure><img src="photos/places/archive-summer-2025-cabins.png" alt="Корпуса на территории летней площадки, фотоархив 2025" loading="lazy"><figcaption>Корпуса и территория</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-bedroom.jpg" alt="Комната с двухъярусными кроватями, фотоархив 2025" loading="lazy"><figcaption>Комната для проживания</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-dining-room.jpg" alt="Обеденная зона с большими окнами, фотоархив 2025" loading="lazy"><figcaption>Обеденная зона</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-wash-area.jpg" alt="Умывальная зона на летней площадке, фотоархив 2025" loading="lazy"><figcaption>Бытовая инфраструктура</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-building.png" alt="Здание на территории летней площадки, фотоархив 2025" loading="lazy"><figcaption>Здание на территории</figcaption></figure>
  </div>
  <p class="fine-print">Фотографии помогают представить формат площадки. Конкретные условия проживания и инфраструктуру каждой смены уточняйте в её описании у организаторов.</p>
</div>"""
    match = re.search(r'<div class="place-photo-note">.*?</div></div>', html, flags=re.S)
    if not match:
        raise SystemExit("Не найден блок place-photo-note; страницу не меняю.")
    html = html[:match.start()] + new_note + html[match.end():]
    page.write_text(html, encoding="utf-8")

    css_path = Path("brand-refresh.css")
    css = css_path.read_text(encoding="utf-8")
    marker = "/* CURATED ARCHIVE PHOTOS: facility-only set, no identifiable children */"
    if marker not in css:
        css += """

/* CURATED ARCHIVE PHOTOS: facility-only set, no identifiable children */
.places-archive-block{margin:clamp(36px,6vw,76px) 0}
.places-archive-block .gallery-section-heading{max-width:760px;margin-bottom:22px}
.places-archive-gallery{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px}
.places-archive-gallery figure{grid-column:span 2;min-width:0;margin:0;background:#f4f0e9;border-radius:18px;overflow:hidden}
.places-archive-gallery figure:nth-child(1),.places-archive-gallery figure:nth-child(2){grid-column:span 3}
.places-archive-gallery img{display:block;width:100%;height:clamp(170px,22vw,290px);object-fit:cover}
.places-archive-gallery figcaption{padding:12px 15px 15px;font-weight:700;color:#43286d}
@media(max-width:700px){.places-archive-gallery{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.places-archive-gallery figure,.places-archive-gallery figure:nth-child(1),.places-archive-gallery figure:nth-child(2){grid-column:span 1}.places-archive-gallery img{height:165px}}
"""
        css_path.write_text(css, encoding="utf-8")

    with Path("photos/places/archive-photo-inventory.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Файл", "Формат", "Ширина", "Высота", "Исходное имя в архиве"])
        writer.writerows(rows)
    print(f"Готово: импортировано {len(rows)} изображений; обновлены places.html и brand-refresh.css.")

if __name__ == "__main__":
    main()
