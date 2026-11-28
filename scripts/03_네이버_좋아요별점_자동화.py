# [LOG: 20261125_1612] Like and give 10-star rating on Naver Webtoon challenge episodes 1-90
import argparse
import time
from pathlib import Path
from playwright.sync_api import Page, sync_playwright


TITLE_ID = "857973"
COOKIES_PATH = Path(r"D:\temp\만화_투자자산운용사\cookies.txt")


def parse_netscape_cookies(cookie_path: Path) -> list[dict]:
    """Parse Netscape HTTP Cookie File into Playwright cookie dicts."""
    cookies: list[dict] = []
    for raw_line in cookie_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 7:
            continue
        domain, _flag, path, secure_str, expires_str, name, value = parts[:7]
        cookie: dict = {
            "name": name,
            "value": value,
            "domain": domain,
            "path": path,
            "secure": secure_str.upper() == "TRUE",
        }
        try:
            exp = int(expires_str)
            if exp > 0:
                cookie["expires"] = exp
        except ValueError:
            pass
        cookies.append(cookie)
    return cookies


def like_and_rate_episode(page: Page, no: int) -> tuple[str, str]:
    """Click like button (if off) and submit 10-star rating (if not yet rated)."""
    url = f"https://comic.naver.com/challenge/detail?titleId={TITLE_ID}&no={no}"
    page.goto(url, wait_until="networkidle")
    page.wait_for_timeout(800)

    like_btn = page.locator("a.u_likeit_list_btn._button").first
    like_btn.wait_for(state="visible", timeout=10000)
    like_cls = like_btn.get_attribute("class") or ""
    if "off" in like_cls.split():
        like_btn.click()
        page.wait_for_timeout(600)
        like_status = "clicked"
    else:
        like_status = "already_on"

    star_btn = page.locator("button.UserAction__star--bi4ea").first
    star_btn.wait_for(state="visible", timeout=10000)
    star_text = star_btn.inner_text()
    if "별점완료" in star_text or "참여완료" in star_text:
        star_status = "already_rated"
    else:
        star_btn.click()
        ten_btn = page.locator("button.ViewerStarModal__button_star--BjoaL", has_text="10점").last
        ten_btn.wait_for(state="visible", timeout=5000)
        ten_btn.click()
        confirm_btn = page.locator("button.ModalButton__button--JXIOr", has_text="확인").last
        confirm_btn.wait_for(state="visible", timeout=5000)
        confirm_btn.click()
        page.wait_for_timeout(700)
        star_status = "rated_10"

    return like_status, star_status


def main() -> None:
    parser = argparse.ArgumentParser(description="네이버웹툰 좋아요 및 10점 별점 자동 등록")
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=90)
    parser.add_argument("--delay", type=float, default=1.5)
    args = parser.parse_args()

    cookies = parse_netscape_cookies(COOKIES_PATH)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        context.add_cookies(cookies)
        page = context.new_page()

        for no in range(args.start, args.end + 1):
            like_st, star_st = like_and_rate_episode(page, no)
            print(f"[{no:02d}/{args.end}] like={like_st}, star={star_st}", flush=True)
            if no < args.end:
                time.sleep(args.delay)

        browser.close()


if __name__ == "__main__":
    main()
