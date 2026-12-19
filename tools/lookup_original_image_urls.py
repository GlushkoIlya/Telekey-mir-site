import csv
from pathlib import Path

targets = {
"page127299806__page-content__001__photo-1689075786950.jpg",
"page127299806__t544-blockimg__001__image-5.png",
"page127299806__t774-bgimg__005__photo-1758522490415.jpg",
"page127299806__t1001-img__001__photo-1689075786950.jpg",
}
manifests=list(Path("archive").rglob("images_manifest.csv"))
if not manifests:
    raise SystemExit("images_manifest.csv not found in downloaded artifact")
found=set()
for manifest in manifests:
    with manifest.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            saved=Path(row.get("saved_as","")).name
            if saved in targets:
                found.add(saved)
                print("FILE:",saved)
                print("SOURCE_IMAGE_URL:",row.get("image_url",""))
                print("SOURCE_PAGE_URL:",row.get("page_url",""))
                print("BLOCK:",row.get("block",""))
                print("STATUS:",row.get("status",""))
                print("---")
missing=targets-found
for name in sorted(missing):
    print("NOT_FOUND:",name)
if missing:
    raise SystemExit(2)

# Trigger lookup after enabling workflow on default branch.
