#!/usr/bin/env python3
"""
Daily Instagram poster for Cyber Heroes Academy.

1. Picks today's row from topics.csv (IST date).
2. Builds a 1080x1350 JPEG slide in posts/ (if it does not exist yet).
3. Publishes it to Instagram through the official Graph API.

Secrets are read from environment variables (GitHub Actions secrets):
  IG_ACCOUNT_ID    Instagram Business Account ID
  IG_ACCESS_TOKEN  long-lived Page token
Optional:
  POST_DAY         force a specific day number (for tests)
  SITE_BASE        public base URL of the GitHub Pages site
  DRY_RUN=1        build the slide and print the caption, but do not post
"""
import csv
import datetime as dt
import html
import os
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
CSV_PATH = ROOT / "topics.csv"
GRAPH = "https://graph.facebook.com/v27.0"
SITE_BASE = os.environ.get("SITE_BASE", "https://aichintu.github.io/cyber-heroes").rstrip("/")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def pick_row():
    forced = os.environ.get("POST_DAY")
    today = dt.datetime.now(IST).date().isoformat()
    with CSV_PATH.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if forced and row["day"] == forced:
                return row
            if not forced and row["post_date"] == today:
                return row
    return None


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + len(word) + 1 > width:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        lines.append(cur)
    return lines


def raise_for_graph_error(response, operation):
    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        try:
            payload = response.json()
        except ValueError:
            payload = {}
        error = payload.get("error", {}) if isinstance(payload, dict) else {}
        fields = ("message", "type", "code", "error_subcode",
                  "error_user_title", "error_user_msg", "fbtrace_id")
        details = ({key: error[key] for key in fields if key in error}
                   if isinstance(error, dict) else {})
        if details:
            raise RuntimeError(
                f"Instagram {operation} failed ({response.status_code}): {details}"
            ) from exc
        raise


def build_slide(row):
    """Create posts/dayN.svg and posts/dayN.jpg from the topic row."""
    import cairosvg
    from PIL import Image

    day = row["day"]
    svg_path = POSTS / f"day{day}.svg"
    jpg_path = POSTS / f"day{day}.jpg"
    if jpg_path.exists():
        return jpg_path

    POSTS.mkdir(exist_ok=True)
    tag = html.escape(row["topic"].upper())
    y = 330
    title = ""
    for line in wrap(row["slide_title"], 14):
        title += (f'<text x="80" y="{y}" font-family="Arial Black, Arial, sans-serif" '
                  f'font-weight="900" font-size="88" fill="#FFFFFF">{html.escape(line)}</text>')
        y += 104
    by = y + 60
    bullets = ""
    for point in (row["point_1"], row["point_2"], row["point_3"]):
        bullets += f'<circle cx="112" cy="{by - 14}" r="12" fill="#22C55E"/>'
        for line in wrap(point, 30):
            bullets += (f'<text x="150" y="{by}" font-family="Arial, sans-serif" '
                        f'font-weight="700" font-size="38" fill="#DCE7FF">{html.escape(line)}</text>')
            by += 50
        by += 30

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14286B"/><stop offset="1" stop-color="#050B1F"/></linearGradient></defs>
<rect width="1080" height="1350" fill="url(#g)"/>
<rect width="1080" height="14" fill="#FFD21F"/>
<text x="80" y="110" font-family="Arial Black, Arial, sans-serif" font-weight="900" font-size="40" fill="#FFFFFF">Cyber Heroes <tspan fill="#FFD21F">Academy</tspan></text>
<rect x="80" y="160" rx="20" width="{40 + len(tag) * 20}" height="54" fill="#FFD21F"/>
<text x="100" y="198" font-family="Arial, sans-serif" font-weight="800" font-size="30" fill="#07102B">{tag}</text>
{title}
<rect x="80" y="{by + 10}" width="920" height="4" fill="#4DA3FF"/>
{bullets}
<rect x="80" y="1150" width="920" height="110" rx="20" fill="#FFD21F"/>
<text x="540" y="1198" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="38" fill="#07102B">Learn in 45 days · Telugu + English</text>
<text x="540" y="1240" text-anchor="middle" font-family="Arial, sans-serif" font-weight="700" font-size="30" fill="#07102B">Free demo classes · Link in bio</text>
</svg>'''
    svg_path.write_text(svg, encoding="utf-8")
    png_tmp = POSTS / f"day{day}.tmp.png"
    cairosvg.svg2png(url=str(svg_path), write_to=str(png_tmp), output_width=1080, output_height=1350)
    # Instagram accepts JPEG for image_url, so convert.
    Image.open(png_tmp).convert("RGB").save(jpg_path, "JPEG", quality=92)
    png_tmp.unlink()
    return jpg_path


def publish(row, image_url, caption, account_id, token):
    # Step 1: create a media container.
    r = requests.post(f"{GRAPH}/{account_id}/media",
                      data={"image_url": image_url, "caption": caption, "access_token": token},
                      timeout=60)
    raise_for_graph_error(r, "media creation")
    creation_id = r.json()["id"]

    # Step 2: wait until Instagram has fetched the image.
    for _ in range(20):
        s = requests.get(f"{GRAPH}/{creation_id}",
                         params={"fields": "status_code", "access_token": token}, timeout=30)
        raise_for_graph_error(s, "media status check")
        status = s.json().get("status_code")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Container failed: {s.json()}")
        time.sleep(6)

    # Step 3: publish.
    p = requests.post(f"{GRAPH}/{account_id}/media_publish",
                      data={"creation_id": creation_id, "access_token": token}, timeout=60)
    raise_for_graph_error(p, "media publishing")
    return p.json()


def main():
    row = pick_row()
    if not row:
        today = dt.datetime.now(IST).date().isoformat()
        print(f"ERROR: No topic scheduled for {today}. Nothing was published.",
              file=sys.stderr)
        return 1

    jpg = build_slide(row)
    image_url = f"{SITE_BASE}/posts/{jpg.name}"
    caption = f"{row['slide_title']}\n\n" + "\n".join(
        f"• {row[k]}" for k in ("point_1", "point_2", "point_3")) + \
        f"\n\nLearn ethical hacking & AI security in 45 days. Free demo classes, link in bio.\n\n{row['hashtags']}"

    print("Image:", image_url)
    print("Caption:\n", caption)
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN set. Not posting.")
        return 0

    account_id = os.environ["IG_ACCOUNT_ID"]
    token = os.environ["IG_ACCESS_TOKEN"]
    result = publish(row, image_url, caption, account_id, token)
    print("Published, media id:", result.get("id"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
