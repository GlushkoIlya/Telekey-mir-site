#!/usr/bin/env python3
"""Collect candidate facility images from the bases' official websites for human review."""
from pathlib import Path
from urllib.parse import urljoin, urlparse
import argparse, hashlib, re, requests
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO

PARSER=argparse.ArgumentParser()
PARSER.add_argument("--output",default="official-base-photo-review")
args=PARSER.parse_args()
out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
session=requests.Session()
session.headers.update({"User-Agent":"Mozilla/5.0 (compatible; TelekeyMediaReview/1.0)"})
sources={
 "taininskaya": "https://tayninskaya-sloboda.ru/",
 "timurovets": "https://www.forus-nsk.ru/lagerya/timurovets/"
}
for label,page in sources.items():
    response=session.get(page,timeout=30); response.raise_for_status()
    soup=BeautifulSoup(response.text,"html.parser")
    candidates=[]
    for img in soup.find_all("img"):
        for attr in ("data-original","data-src","src","srcset"):
            value=img.get(attr)
            if not value: continue
            if attr=="srcset": value=value.split(",")[0].strip().split(" ")[0]
            url=urljoin(page,value)
            if not re.search(r"\.(?:jpe?g|png|webp)(?:[?#]|$)",url,re.I): continue
            if url not in candidates: candidates.append(url)
    # Timurovets' official page has a curated set of site photos embedded as links too.
    if label=="timurovets":
        candidates += [
          "https://www.forus-nsk.ru/images/2026/Тим1.jpg",
          "https://www.forus-nsk.ru/o-centre/dokumenty/DSC03175_1_11zon.jpg",
          "https://www.forus-nsk.ru/o-centre/dokumenty/DSC03197_4_11zon.jpg",
          "https://www.forus-nsk.ru/o-centre/dokumenty/DSC03189_3_11zon.jpg",
        ]
    saved=0
    seen=set()
    for url in candidates:
        if saved>=18: break
        try:
            r=session.get(url,timeout=25); r.raise_for_status()
            data=r.content
            if len(data)<25000: continue
            digest=hashlib.sha256(data).hexdigest()
            if digest in seen: continue
            im=Image.open(BytesIO(data)); im.verify()
            im=Image.open(BytesIO(data))
            if im.width<500 or im.height<300: continue
            # Reject blank or almost entirely black frames before the review artifact.
            sample=im.convert("RGB").resize((40,40))
            pixels=list(sample.getdata())
            mean=sum(sum(p) for p in pixels)/(3*len(pixels))
            dark=sum(1 for p in pixels if max(p)<8)/len(pixels)
            if mean<4 and dark>.97: continue
            ext=".jpg" if im.format=="JPEG" else ".png" if im.format=="PNG" else ".webp"
            target=out/f"{label}-{saved+1:02d}{ext}"
            target.write_bytes(data)
            (out/f"{label}-{saved+1:02d}.source.txt").write_text(f"Page: {page}\nImage: {url}\nDimensions: {im.width}x{im.height}\n",encoding="utf-8")
            seen.add(digest); saved+=1
        except Exception as exc:
            continue
    print(f"{label}: {saved} images downloaded for review")
