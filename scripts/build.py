"""사내식당 메뉴 수집기

카카오톡 채널(르노중앙연구소) 게시물을 불러와 이미지를 내려받고
site/ 폴더에 menu.json + img/*.jpg 를 만든다. (site/index.html 은 정적 파일)

GitHub Actions 에서 실행되며, 결과는 GitHub Pages 로 배포된다.
외부 패키지 없이 표준 라이브러리만 사용한다.
"""

import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

CHANNEL_ID = os.environ.get("CHANNEL_ID", "_xgexmQj")
API_URL = f"https://pf.kakao.com/rocket-web/web/profiles/{CHANNEL_ID}/posts"
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "site"
SAMPLE = os.environ.get("SAMPLE_JSON")  # 로컬 테스트용: 저장해 둔 응답 JSON 경로

KST = timezone(timedelta(hours=9))
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": UA,
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9",
    "Referer": f"https://pf.kakao.com/{CHANNEL_ID}/posts",
}


def get(url, accept=None, tries=3):
    headers = dict(HEADERS)
    if accept:
        headers["Accept"] = accept
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    raise last


def load_posts():
    if SAMPLE:
        with open(SAMPLE, encoding="utf-8") as f:
            return json.load(f).get("items", [])
    data = json.loads(get(API_URL).decode("utf-8"))
    return data.get("items", [])


def parse_date(title, today):
    m = re.search(r"(\d{1,2})\s*/\s*(\d{1,2})", title)
    if not m:
        return None
    try:
        d = today.replace(month=int(m.group(1)), day=int(m.group(2)))
    except ValueError:
        return None
    # 연말·연초 경계 보정
    if (d - today).days > 180:
        d = d.replace(year=d.year - 1)
    elif (today - d).days > 180:
        d = d.replace(year=d.year + 1)
    return d


def meal_of(title):
    for order, name in ((1, "조식"), (2, "중식"), (3, "석식")):
        if name in title:
            return name, order
    return "", 0


def main():
    today = datetime.now(KST).date()
    img_dir = os.path.join(OUT_DIR, "img")
    os.makedirs(img_dir, exist_ok=True)

    items = load_posts()
    if not items:
        raise SystemExit("게시물이 0개입니다. 응답 구조가 바뀌었을 수 있어요.")

    posts = []
    failed = 0
    for p in items:
        if p.get("status") not in (None, "published") or p.get("is_private"):
            continue
        title = str(p.get("title") or "").strip()
        weekly = "주간" in title
        date = None if weekly else parse_date(title, today)
        meal, order = meal_of(title)
        published = p.get("published_at") or p.get("created_at")

        images = []
        for i, m in enumerate(p.get("media") or [], 1):
            if m.get("type", "image") != "image":
                continue
            src = m.get("xlarge_url") or m.get("url") or m.get("large_url")
            if not src:
                continue
            name = f"{p['id']}_{i}.jpg"
            try:
                data = get(src, accept="image/*")
                with open(os.path.join(img_dir, name), "wb") as f:
                    f.write(data)
                images.append(
                    {"src": f"img/{name}", "w": m.get("width"), "h": m.get("height")}
                )
            except Exception as e:  # noqa: BLE001
                failed += 1
                print(f"  이미지 실패: {title} #{i}: {e}", file=sys.stderr)
                images.append({"src": src, "remote": True})

        posts.append(
            {
                "id": p.get("id"),
                "title": title,
                "date": date.isoformat() if date else None,
                "meal": meal,
                "order": order,
                "weekly": weekly,
                "pinned": bool(p.get("pinned")),
                "published": published,
                "link": p.get("permalink")
                or f"https://pf.kakao.com/{CHANNEL_ID}/{p.get('id')}",
                "images": images,
            }
        )

    out = {
        "generated": int(time.time() * 1000),
        "channel": f"https://pf.kakao.com/{CHANNEL_ID}",
        "posts": posts,
    }
    with open(os.path.join(OUT_DIR, "menu.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    n_img = sum(len(p["images"]) for p in posts)
    print(f"게시물 {len(posts)}개, 이미지 {n_img}장 (실패 {failed}장)")


if __name__ == "__main__":
    main()
