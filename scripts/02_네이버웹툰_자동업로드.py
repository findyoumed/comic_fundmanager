# [LOG: 20261125_1405] Automated Naver Webtoon episode uploader using cookies.txt
import argparse
import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from PIL import Image
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError, sync_playwright


TITLE_ID = "857973"
NEW_ARTICLE_URL = f"https://comic.naver.com/creators/manage/article/new?titleId={TITLE_ID}"
TXT_PATH = Path(r"D:\temp\만화_투자자산운용사\투자자산운용사_핵심용어_재작성_제목포함.txt")
IMG_DIR = Path(r"D:\temp\만화_투자자산운용사\용어만화_투자자산운용사_watermark_removed")
WORK_690_DIR = Path(r"D:\temp\만화_투자자산운용사\naver_uploader\work_690")
COOKIES_PATH = Path(r"D:\temp\만화_투자자산운용사\cookies.txt")
PROGRESS_PATH = Path(r"D:\temp\만화_투자자산운용사\naver_uploader\upload_progress.json")


@dataclass
class Episode:
    index: int
    code: str
    title: str
    author_words: str


def truncate_author_words(text: str, max_len: int = 100, max_lines: int = 3) -> str:
    """Fit author words within Naver Webtoon's 100-char and 3-line limits."""
    lines = [line.strip() for line in text.splitlines() if line.strip()][:max_lines]
    joined = "\n".join(lines)
    if len(joined) <= max_len:
        return joined
    if len(lines) > 1 and len(lines[0]) <= max_len:
        return lines[0]
    return joined[: max_len - 3].rstrip() + "..."


def parse_episodes(txt_path: Path) -> list[Episode]:
    """Parse episode codes, titles, and author words from the source text file."""
    raw_lines = [line.rstrip() for line in txt_path.read_text(encoding="utf-8").splitlines()]
    episodes: list[Episode] = []
    i = 0
    while i < len(raw_lines):
        code = raw_lines[i].strip()
        if re.match(r"^\d{2}-\d{2}$", code):
            title = raw_lines[i + 1].strip() if i + 1 < len(raw_lines) else ""
            word_lines: list[str] = []
            j = i + 2
            while j < len(raw_lines):
                candidate = raw_lines[j].strip()
                if not candidate or re.match(r"^\d{2}-\d{2}$", candidate) or candidate.startswith("["):
                    break
                word_lines.append(candidate)
                j += 1
            episodes.append(
                Episode(
                    index=len(episodes) + 1,
                    code=code,
                    title=title,
                    author_words=truncate_author_words("\n".join(word_lines)),
                )
            )
            i = j
        else:
            i += 1
    return episodes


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


def load_progress() -> set[str]:
    """Load already-uploaded episode codes."""
    if not PROGRESS_PATH.exists():
        return set()
    data = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    return set(data.get("uploaded", []))


def save_progress(uploaded_codes: set[str]) -> None:
    """Persist uploaded episode codes to disk."""
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {"uploaded": sorted(uploaded_codes)}
    PROGRESS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def prepare_work_690(src_path: Path, code: str) -> Path:
    """Resize manuscript image to exact 690px width for Naver Webtoon upload."""
    WORK_690_DIR.mkdir(parents=True, exist_ok=True)
    out_path = WORK_690_DIR / f"{code}_690.jpg"
    if out_path.exists():
        return out_path
    with Image.open(src_path) as img:
        w, h = img.size
        if w == 690:
            img.convert("RGB").save(out_path, format="JPEG", quality=95, optimize=True)
        else:
            new_h = int(round(h * (690 / w)))
            resized = img.convert("RGB").resize((690, new_h), Image.Resampling.LANCZOS)
            resized.save(out_path, format="JPEG", quality=95, optimize=True)
    return out_path


def resolve_episode_files(code: str) -> tuple[Path, Path, Path]:
    """Return (rep_img, sns_img, work_img_690) paths and verify they exist."""
    rep_img = IMG_DIR / f"{code}_대표_202x120.jpg"
    sns_img = IMG_DIR / f"{code}_SNS_600x315.jpg"
    work_src = IMG_DIR / f"{code}.jpg"
    for path in (rep_img, sns_img, work_src):
        if not path.exists():
            raise FileNotFoundError(f"이미지 파일 없음: {path}")
    work_img_690 = prepare_work_690(work_src, code)
    return rep_img, sns_img, work_img_690


def upload_image_and_confirm_modal(page: Page, selector: str, file_path: Path, expected_img_count: int) -> None:
    """Upload image file, click '적용' if modal opens, and verify preview image appears."""
    page.locator(selector).set_input_files(str(file_path))
    apply_btn = page.locator(".ReactModalPortal button:visible", has_text="적용").last
    try:
        apply_btn.wait_for(state="visible", timeout=10000)
        apply_btn.click()
        page.locator(".BaseModal__modal_overlay--awicb:visible").wait_for(state="hidden", timeout=10000)
    except PlaywrightTimeoutError:
        pass

    page.wait_for_function(
        "(expected) => document.querySelectorAll('.FormImageItem__input_wrap--WBSw9 img').length >= expected",
        arg=expected_img_count,
        timeout=15000,
    )


def upload_work_and_close_modal(page: Page, file_path: Path) -> None:
    """Upload 690px manuscript image and close the upload completion modal."""
    page.locator("#work").set_input_files(str(file_path))
    close_btn = page.locator(".ReactModalPortal button:visible", has_text="닫기").last
    try:
        close_btn.wait_for(state="visible", timeout=5000)
        modal_text = page.locator(".ReactModalPortal:has(button:visible)").last.inner_text()
        if "실패" in modal_text:
            raise RuntimeError(f"원고 업로드 실패: {modal_text.strip()}")
        close_btn.click()
        page.locator(".BaseModal__modal_overlay--awicb:visible").wait_for(state="hidden", timeout=5000)
    except PlaywrightTimeoutError:
        pass


def fill_episode_form(page: Page, ep: Episode) -> None:
    """Fill all fields and upload images for a single episode."""
    rep_img, sns_img, work_img = resolve_episode_files(ep.code)

    page.goto(NEW_ARTICLE_URL, wait_until="networkidle")
    page.locator("#articleSubtitle").wait_for(state="visible", timeout=15000)

    page.locator("#articleSubtitle").fill(ep.title)
    upload_image_and_confirm_modal(page, "#IMAGE_202_120", rep_img, expected_img_count=1)
    upload_image_and_confirm_modal(page, "#IMAGE_600_315", sns_img, expected_img_count=2)
    upload_work_and_close_modal(page, work_img)
    page.locator("#articleAuthorWords").fill(ep.author_words)

    page.locator("label", has_text="사용하지 않음").click()
    page.locator("label", has_text="게시물 및 커뮤니티 가이드라인에 동의합니다.").click()


def submit_episode(page: Page) -> None:
    """Click register, confirm the modal, and verify redirect to the article list."""
    register_btn = page.locator("button", has_text="등록").last
    register_btn.click()

    confirm_btn = page.locator(".ReactModalPortal button:visible", has_text="확인").last
    confirm_btn.wait_for(state="visible", timeout=5000)
    confirm_btn.click()

    try:
        page.wait_for_url("**/creators/manage/article?*", timeout=15000)
    except PlaywrightTimeoutError:
        second_confirm = page.locator(".ReactModalPortal button:visible", has_text="확인").last
        if second_confirm.is_visible():
            second_confirm.click()
            page.wait_for_url("**/creators/manage/article?*", timeout=10000)
        else:
            modals = page.evaluate(
                "() => Array.from(document.querySelectorAll('.ReactModalPortal')).map(el => el.innerText.trim()).filter(Boolean)"
            )
            raise RuntimeError(f"등록 후 목록 페이지로 이동하지 못했습니다. 모달={modals}, URL={page.url}")


def main() -> None:
    parser = argparse.ArgumentParser(description="네이버웹툰 회차 자동 등록 스크립트")
    parser.add_argument("--start", type=int, default=1, help="시작 회차 순번 (1~90)")
    parser.add_argument("--end", type=int, default=90, help="종료 회차 순번 (1~90)")
    parser.add_argument("--delay", type=float, default=3.0, help="회차 간 대기 시간(초)")
    parser.add_argument("--dry-run", action="store_true", help="등록 버튼 클릭 직전까지만 테스트")
    parser.add_argument("--headless", action="store_true", help="브라우저 창 숨김 모드")
    args = parser.parse_args()

    episodes = parse_episodes(TXT_PATH)
    uploaded = load_progress()
    cookies = parse_netscape_cookies(COOKIES_PATH)

    targets = [ep for ep in episodes if args.start <= ep.index <= args.end]
    print(f"총 {len(episodes)}개 중 {len(targets)}개 대상 ({args.start}~{args.end}), dry_run={args.dry_run}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=args.headless)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        context.add_cookies(cookies)
        page = context.new_page()

        for ep in targets:
            if not args.dry_run and ep.code in uploaded:
                print(f"[SKIP] {ep.index:02d}/{len(episodes)} ({ep.code}) 이미 등록됨")
                continue

            print(f"[진행] {ep.index:02d}/{len(episodes)} ({ep.code}) {ep.title}")
            for attempt in range(1, 5):
                try:
                    fill_episode_form(page, ep)
                    break
                except Exception as exc:
                    if attempt == 4:
                        raise
                    print(f"  [재시도 {attempt}/3] {ep.code} 폼 입력 중 오류 ({exc.__class__.__name__}), 다시 시도합니다...")
                    page.wait_for_timeout(3000)

            if args.dry_run:
                subtitle_val = page.locator("#articleSubtitle").input_value()
                words_val = page.locator("#articleAuthorWords").input_value()
                n_checked = page.locator("input#N").is_checked()
                agree_checked = page.locator("input#agree").is_checked()
                print(
                    f"  [DRY-RUN 검증] 제목='{subtitle_val}', 작가의말={len(words_val)}자, "
                    f"댓글미사용={n_checked}, 약관동의={agree_checked}"
                )
            else:
                submit_episode(page)
                uploaded.add(ep.code)
                save_progress(uploaded)
                print(f"  [완료] {ep.code} 등록 저장됨")
                time.sleep(args.delay)

        browser.close()


if __name__ == "__main__":
    main()
