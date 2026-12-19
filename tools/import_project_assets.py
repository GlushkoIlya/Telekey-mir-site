#!/usr/bin/env python3
"""Import human-reviewed original-site and official-base assets into semantic folders."""
from pathlib import Path
import argparse, shutil
from PIL import Image

p=argparse.ArgumentParser()
p.add_argument("--archive",required=True)
p.add_argument("--bases",required=True)
p.add_argument("--repo",default=".")
a=p.parse_args()
root=Path(a.repo); archive=Path(a.archive); bases=Path(a.bases)
assets={
 "photos/team/psychologists-workshop.png": archive/"home__t921-bgimg__001__9tlqvtkmoxq1jpg.png",
 "photos/team/psychologists-portrait.png": archive/"home__t921-bgimg__003__1jpg.png",
 "photos/team/masters-team.png": archive/"camp__counselors-form__t-quiz-result-img-wrapper__001__dsc-0914-resized-rou.png",
 "photos/team/keepers-team.png": archive/"camp__team__t-align-center__002__image.png",
 "photos/team/corgi-organizers.png": archive/"camp__team__t-col__002__image.png",
 "photos/team/keepers-lighthouse.png": archive/"camp__team__t-col__004__noroot.png",
 "logo/footer-white.png": archive/"home__t463-col__002__noroot.png",
 "logo/project-telekey-lavka.jpg": archive/"telekeylavka__page-content__001__d3db718d-4778-4bc4-8.jpg",
 "logo/project-telekey-art.png": archive/"info__t-align-center__005__photo.png",
 "logo/project-telekey-camp-plus.png": archive/"camp-plus__tmenu-mobile-burgerlogo__001__image.png",
 "photos/places/taininskaya-veranda.jpg": bases/"taininskaya-01.jpg",
 "photos/places/taininskaya-lodge.jpg": bases/"taininskaya-04.jpg",
 "photos/places/timurovets-main-building.jpg": bases/"timurovets-16.jpg",
 "photos/places/timurovets-grounds.jpg": bases/"timurovets-18.jpg",
}
for rel,src in assets.items():
    if not src.is_file(): raise SystemExit(f"Missing source asset: {src}")
    dest=root/rel; dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,dest)
    if rel.startswith(("photos/","logo/")) and dest.suffix.lower() in {".jpg",".jpeg",".png",".webp"}:
        with Image.open(dest) as im:
            im.verify()
        with Image.open(dest) as im:
            if rel.startswith("photos/") and (im.width<400 or im.height<250):
                raise SystemExit(f"Photo too small: {rel} {im.size}")
            if rel=="logo/footer-white.png" and im.mode not in ("RGBA","LA","P"):
                raise SystemExit("Footer logo must preserve transparency")
print(f"Imported {len(assets)} reviewed assets.")
