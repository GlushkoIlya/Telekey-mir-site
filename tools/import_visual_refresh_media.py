#!/usr/bin/env python3
"""Import a visually curated set of official archive photos and refresh page layouts."""
import argparse, re, shutil
from pathlib import Path
from PIL import Image

FILES = {
    "photos/team/archive-team-group.jpg": "camp__team__t-align-center__001__image.png",
    "photos/team/archive-team-lineup.jpg": "camp__team__t-col__002__image.png",
    "photos/team/archive-team-counselors.jpg": "camp__counselors-form__page-content__001__1.png",
    "photos/team/archive-team-activity.jpg": "camp__counselors-form__t-quiz-cover-img__001__dsc-0935-resized.jpg",
    "photos/general/archive-moment-01.jpg": "camp__gallery__t680-bgimg__001__5h3xofbtgby-1.jpeg",
    "photos/general/archive-moment-02.jpg": "camp__gallery__t680-bgimg__003__6xvkylys4bw-1.jpeg",
    "photos/general/archive-moment-03.jpg": "camp__gallery__t680-bgimg__005__50p6eruktaa-1.jpeg",
    "photos/general/archive-moment-04.jpg": "camp__gallery__t680-bgimg__007__a6a5f1299xk-1.jpeg",
    "photos/general/archive-moment-05.jpg": "camp__gallery__t680-bgimg__009__a83l-6izxqk-1.jpeg",
    "photos/general/archive-moment-06.jpg": "camp__gallery__t680-bgimg__011__byl4cw6u11k-1.jpeg",
    "photos/general/archive-moment-07.jpg": "camp__gallery__t680-bgimg__013__dkb73h4ay1s-1.jpeg",
    "photos/general/archive-moment-08.jpg": "camp__gallery__t680-bgimg__015__efvrexceo64-1.jpeg",
    "photos/general/archive-moment-09.jpg": "camp__gallery__t680-bgimg__017__fbhgyst6q8i-1.jpeg",
    "photos/general/archive-moment-10.jpg": "camp__gallery__t680-bgimg__019__aensshvzudg-1.jpeg",
    "photos/general/archive-moment-11.jpg": "camp__gallery__t680-bgimg__021__i3ljtluqkbm-1.jpeg",
    "photos/general/archive-moment-12.jpg": "camp__gallery__t680-bgimg__023__jch0fvggx8q-1.jpeg",
    "photos/general/archive-moment-13.jpg": "camp__gallery__t680-bgimg__025__krh-vfh2mmc-1.jpeg",
    "photos/general/archive-moment-14.jpg": "camp__gallery__t680-bgimg__027__ladjxucks2i-1.jpeg",
    "photos/general/archive-moment-15.jpg": "camp__gallery__t680-bgimg__029__lhrzrwbqgc8-1.jpeg",
    "photos/general/archive-moment-16.jpg": "camp__gallery__t680-bgimg__031__ov6w4e5nago-1.jpeg",
    "logo/footer-logo-archive.png": "home__tmenu-mobile-burgerlogo__001__image.png",
}
def replace_once(text, pattern, replacement, label):
    updated, n = re.subn(pattern, replacement, text, count=1, flags=re.S)
    if n != 1: raise SystemExit(f"Could not update {label}: matched {n} blocks")
    return updated

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--archive",type=Path,required=True)
    ap.add_argument("--repo",type=Path,required=True)
    a=ap.parse_args()
    for dest, src in FILES.items():
        source=a.archive/src
        if not source.exists(): raise SystemExit(f"Missing archive source: {source}")
        target=a.repo/dest
        target.parent.mkdir(parents=True,exist_ok=True)
        im=Image.open(source)
        if im.width < 600 or im.height < 350: raise SystemExit(f"Image too small: {src} {im.size}")
        # Preserve PNG transparency for the wordmark and convert photographic assets to JPEG.
        if dest.endswith(".jpg"):
            im.convert("RGB").save(target,"JPEG",quality=88,optimize=True,progressive=True)
        else:
            shutil.copy2(source,target)
        print(f"IMPORTED {dest} {im.width}x{im.height}")

    # Homepage: use official group photography in the hero/life section and broaden the photo story.
    p=a.repo/"index.html"; s=p.read_text(encoding="utf-8")
    s=s.replace('src="photos/team/camp-team-02.jpg" data-fallback="https://static.tildacdn.com/tild3364-3564-4536-a363-346234376562/2Ps7PM5cwmgNmrODSVgQ.jpg" alt="Команда вожатых Телекей КЭМП на природе"',
                'src="photos/team/archive-team-lineup.jpg" alt="Команда Телекей КЭМП на официальной фотографии"')
    s=s.replace('src="photos/team/camp-team-03.jpg" data-fallback="https://static.tildacdn.com/tild3535-3731-4863-b539-323130373933/_1.png" alt="Команда Телекей КЭМП на официальном фото"',
                'src="photos/team/archive-team-group.jpg" alt="Участники и команда Телекей КЭМП на официальной фотографии"')
    story='''<div class="photo-story-grid">
<img src="photos/general/archive-moment-01.jpg" alt="Праздничный момент лагерной смены" loading="lazy">
<img src="photos/general/archive-moment-03.jpg" alt="Совместная активность участников смены" loading="lazy">
<img src="photos/general/archive-moment-05.jpg" alt="Творческое занятие в лагере" loading="lazy">
<img src="photos/general/archive-moment-07.jpg" alt="Командная игра на смене" loading="lazy">
<img src="photos/general/archive-moment-09.jpg" alt="Яркий момент лагерной программы" loading="lazy">
<img src="photos/general/archive-moment-11.jpg" alt="Общение и дружба на смене" loading="lazy">
<img src="photos/general/archive-moment-13.jpg" alt="Совместное приключение участников" loading="lazy">
<img src="photos/general/archive-moment-15.jpg" alt="Моменты лагерной жизни" loading="lazy">
</div>'''
    s=replace_once(s,r'<div class="photo-story-grid">.*?</div>',story,"homepage photo story")
    s=s.replace('<img src="https://s7.planeta.ru/i/4389f8/1770997507664_renamed.jpg" alt="Дети и вожатые на активностях на свежем воздухе" loading="lazy">','')
    s=s.replace('<img src="https://static.tildacdn.com/tild6136-6230-4736-b035-376363306131/noroot.png" alt="Вожатский отряд Хранители Маяка" loading="lazy">','')
    p.write_text(s,encoding="utf-8")

    # Team page: replace legacy externally hosted photos with the newly curated official set.
    p=a.repo/"team.html"; s=p.read_text(encoding="utf-8")
    team='''<div class="team-photo-wall team-photo-wall-curated">
<figure><img src="photos/team/archive-team-group.jpg" alt="Команда Телекей КЭМП на официальной фотографии" loading="lazy"><figcaption>Команда Телекей</figcaption></figure>
<figure><img src="photos/team/archive-team-lineup.jpg" alt="Хранители Маяка и участники лагерной программы" loading="lazy"><figcaption>Хранители Маяка</figcaption></figure>
<figure><img src="photos/team/archive-team-counselors.jpg" alt="Команда организаторов лагеря" loading="lazy"><figcaption>Команда организаторов</figcaption></figure>
<figure><img src="photos/team/archive-team-activity.jpg" alt="Командная работа и общение на смене" loading="lazy"><figcaption>Жизнь команды</figcaption></figure>
</div>'''
    if '<div class="team-photo-wall team-photo-wall-curated">' not in s:
        s=replace_once(s,r'<div class="place-feature">.*?</div><div class="team-photo-wall">.*?</div>',team,"team photo area")
    p.write_text(s,encoding="utf-8")

    # Places page: replace oversized hero image and masonry block with one horizontal snap carousel.
    p=a.repo/"places.html"; s=p.read_text(encoding="utf-8")
    if '<div class="place-feature">' in s:
        s=replace_once(s,r'<div class="place-feature">.*?</div></div>', '', "places oversized feature")
    carousel='''<div class="places-archive-block places-carousel-block">
  <div class="gallery-section-heading"><div><span class="section-kicker">ФОТОАРХИВ ПЛОЩАДКИ · 2025</span><h2 class="section-title">Пространство<br><em>для жизни.</em></h2></div><p>Архивные снимки инфраструктуры и территории из официального фотоархива летней смены 2025 года. Они помогают представить формат площадки, но не подтверждают условия сезона 2027.</p></div>
  <div class="places-carousel-controls"><button type="button" data-carousel-prev aria-label="Предыдущие фотографии">←</button><span>ЛИСТАЙТЕ ФОТОГРАФИИ</span><button type="button" data-carousel-next aria-label="Следующие фотографии">→</button></div>
  <div class="places-archive-gallery" data-photo-carousel tabindex="0" aria-label="Карусель архивных фотографий инфраструктуры">
    <figure><img src="photos/places/archive-summer-2025-grounds.jpg" alt="Общий вид территории летней площадки, фотоархив 2025" loading="lazy"><figcaption>Территория</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-cabins.png" alt="Корпуса на территории летней площадки, фотоархив 2025" loading="lazy"><figcaption>Корпуса</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-bedroom.jpg" alt="Комната с двухъярусными кроватями, фотоархив 2025" loading="lazy"><figcaption>Комната для проживания</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-dining-room.jpg" alt="Обеденная зона с большими окнами, фотоархив 2025" loading="lazy"><figcaption>Обеденная зона</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-wash-area.jpg" alt="Умывальная зона на летней площадке, фотоархив 2025" loading="lazy"><figcaption>Бытовая инфраструктура</figcaption></figure>
    <figure><img src="photos/places/archive-summer-2025-building.png" alt="Здание на территории летней площадки, фотоархив 2025" loading="lazy"><figcaption>Здание</figcaption></figure>
  </div>
  <p class="fine-print">Фотографии помогают представить формат площадки. Конкретные условия проживания и инфраструктуру каждой смены уточняйте в её описании у организаторов.</p>
</div>'''
    if 'places-carousel-block' not in s:
        s=replace_once(s,r'<div class="places-archive-block">.*?</div><p class="fine-print">Адреса и условия проживания',carousel+'<p class="fine-print">Адреса и условия проживания',"places archive gallery")
    s=s.replace('</div>'+chr(10)+'<div class="soft-card-grid three">','<div class="soft-card-grid three">',1)
    p.write_text(s,encoding="utf-8")

    # Use the original brand wordmark on a small light tile in dark footers on every page.
    for p in a.repo.glob("*.html"):
        s=p.read_text(encoding="utf-8")
        s=re.sub(r'(<a class="brand footer-brand" href="[^"]+"><img class="brand-logo" src=")[^"]+(" alt="Телекей КЭМП">)',
                 r'\1logo/footer-logo-archive.png\2',s)
        p.write_text(s,encoding="utf-8")

    css=a.repo/"brand-refresh.css"
    with css.open("a",encoding="utf-8") as f:
        f.write("""
/* Archive media refresh: balanced photo proportions, compact horizontal places carousel. */
.footer-brand{display:inline-flex;align-items:center;justify-content:center;padding:8px 12px;background:#fff;border-radius:14px;max-width:220px}
.footer-brand .brand-logo{display:block;width:100%;height:auto;max-height:76px;object-fit:contain}
.team-photo-wall-curated{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin:34px 0 20px}
.team-photo-wall-curated figure{min-width:0;margin:0;overflow:hidden;border-radius:22px;background:#f4f0f8;box-shadow:0 12px 30px rgba(44,26,67,.08)}
.team-photo-wall-curated img{display:block;width:100%;height:clamp(170px,19vw,260px);object-fit:cover}
.team-photo-wall-curated figcaption{padding:12px 14px;color:#583786;font-size:12px;font-weight:800}
.places-carousel-block{margin:42px 0 28px;padding:clamp(22px,4vw,38px);border-radius:28px;background:#f6f2f9}
.places-carousel-block .gallery-section-heading{display:grid;grid-template-columns:1fr minmax(240px,.75fr);align-items:end;gap:28px;margin:0 0 18px}
.places-carousel-block .gallery-section-heading h2{margin:10px 0 0;font-size:clamp(27px,3.5vw,42px)}
.places-carousel-controls{display:flex;align-items:center;justify-content:flex-end;gap:12px;margin:8px 0 14px}
.places-carousel-controls span{color:#776c83;font-size:10px;font-weight:800;letter-spacing:.13em}
.places-carousel-controls button{display:grid;place-items:center;width:42px;height:42px;border:1px solid rgba(88,55,134,.2);border-radius:50%;background:#fff;color:#583786;font-size:20px;cursor:pointer;transition:background .2s,color .2s,transform .2s}
.places-carousel-controls button:hover{background:#583786;color:#fff;transform:translateY(-2px)}
.places-archive-gallery{display:flex;gap:16px;overflow-x:auto;overscroll-behavior-inline:contain;scroll-snap-type:x mandatory;scroll-behavior:smooth;padding:2px 2px 14px;scrollbar-width:thin;scrollbar-color:#b8a7cf transparent}
.places-archive-gallery figure,.places-archive-gallery figure:nth-child(1),.places-archive-gallery figure:nth-child(2){flex:0 0 clamp(250px,31vw,360px);min-width:0;scroll-snap-align:start;border-radius:20px;box-shadow:0 10px 24px rgba(44,26,67,.08)}
.places-archive-gallery img{display:block;width:100%;height:clamp(170px,19vw,220px);object-fit:cover}
.places-archive-gallery figcaption{padding:13px 16px 15px;font-size:13px}
.photo-story-grid img{border-radius:20px}
@media(max-width:850px){.team-photo-wall-curated{grid-template-columns:repeat(2,minmax(0,1fr))}.places-carousel-block .gallery-section-heading{grid-template-columns:1fr;gap:10px}}
@media(max-width:560px){.team-photo-wall-curated{gap:10px}.team-photo-wall-curated img{height:160px}.places-carousel-block{padding:18px 14px;border-radius:20px}.places-archive-gallery figure,.places-archive-gallery figure:nth-child(1),.places-archive-gallery figure:nth-child(2){flex-basis:82vw}.places-archive-gallery img{height:190px}.places-carousel-controls{justify-content:space-between}}
""")
    js="""/* Accessible horizontal photo carousel controls for the places page. */
(() => {
  const track = document.querySelector('[data-photo-carousel]');
  if (!track) return;
  const step = () => Math.min(track.clientWidth * 0.82, 380);
  document.querySelector('[data-carousel-prev]')?.addEventListener('click', () => track.scrollBy({left: -step(), behavior: 'smooth'}));
  document.querySelector('[data-carousel-next]')?.addEventListener('click', () => track.scrollBy({left: step(), behavior: 'smooth'}));
})();
"""
    (a.repo/"photo-carousel.js").write_text(js,encoding="utf-8")
    p=a.repo/"places.html"; s=p.read_text(encoding="utf-8")
    s=s.replace('</body>','<script src="photo-carousel.js"></script>\\n</body>')
    p.write_text(s,encoding="utf-8")
    print("UPDATED index.html, team.html, places.html, all footer logos, CSS and carousel JS")
if __name__=="__main__": main()

# Refresh import workflow trigger.

# Re-run importer after correcting markup boundaries.

# Idempotent importer rerun to repair already-imported page markup.

# Fix the extra wrapper left by the first carousel conversion.

# Apply the archive wordmark to every footer, including the homepage.
