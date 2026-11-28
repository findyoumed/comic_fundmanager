"""Finalize one reviewed episode in its chapter's Topic order."""
from datetime import date
from pathlib import Path
import csv
import json
import re
import subprocess
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NAVER_WIDTH = 690
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_EPISODE_BYTES = 50 * 1024 * 1024
NAVER_HELP = 'https://help.naver.com/service/5635/contents/18779?lang=ko&osType=COMMONOS'
# [LOG: 20261126_1251]
SEQUENCE = ('04', '05', '06', '07', '08', '09', '01', '02', '03')
REVIEW_KEYS = ('mobile_readability', 'scroll_flow', 'character_consistency', 'source_accuracy', 'naver_export_check')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def planned_topics(chapter):
    plan = ROOT / 'docs' / f'CHAPTER_{chapter}_PLAN.md'
    if not plan.is_file():
        raise FileNotFoundError(f'Missing {plan.name}; verify this chapter plan before finalizing an episode.')
    topics = []
    for line in plan.read_text(encoding='utf-8-sig').splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and cells[0].isdigit() and re.fullmatch(rf'{chapter}-\d{{2}}', cells[4]):
            topics.append((cells[4], cells[1]))
    expected_ids = [f'{chapter}-{n:02d}' for n in range(1, len(topics) + 1)]
    if not topics or [episode_id for episode_id, _ in topics] != expected_ids:
        raise ValueError(f'{plan.name} must map Topic 01 onward without gaps.')
    return topics


def completed_ids(chapter):
    ids = []
    for path in sorted((ROOT / 'chapters').glob(f'{chapter}-*/chapter.json')):
        data = read_json(path)
        if data.get('status') == 'complete':
            ids.append(data.get('id', path.parent.name))
    return ids


def next_episode(chapter, episode_no, counts):
    if episode_no < counts[chapter]:
        return f'{chapter}-{episode_no + 1:02d}'
    current_index = SEQUENCE.index(chapter)
    for next_chapter in SEQUENCE[current_index + 1:]:
        return f'{next_chapter}-01'
    return None


def verify_exports(episode, folder, assets, data):
    export_value = data.get('exportDirectory') or f'../../upload_ready/naver_challenge/{episode}'
    export_dir = (folder / export_value).resolve()
    if not export_dir.is_relative_to(ROOT.resolve()):
        raise ValueError(f'Export directory escapes project root: {export_dir}')
    total_bytes = 0
    for asset in assets:
        target = export_dir / f'{asset.stem}.jpg'
        if not target.is_file():
            raise FileNotFoundError(f'Missing exported JPG: {target}')
        with Image.open(target) as im:
            if im.format != 'JPEG' or im.width != NAVER_WIDTH:
                raise ValueError(f'{target} must be JPEG, {NAVER_WIDTH}px wide; found {im.format}, {im.width}px.')
        size = target.stat().st_size
        if size > MAX_FILE_BYTES:
            raise ValueError(f'{target} exceeds 5MB.')
        total_bytes += size
    if total_bytes > MAX_EPISODE_BYTES:
        raise ValueError(f'{episode} exported images exceed 50MB total.')

    manifest = ROOT / 'upload_ready' / 'NAVER_EXPORT_MANIFEST.csv'
    if not manifest.is_file():
        raise FileNotFoundError('Missing upload_ready/NAVER_EXPORT_MANIFEST.csv')
    with manifest.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    for asset in assets:
        target = export_dir / f'{asset.stem}.jpg'
        matching = [row for row in rows if row.get('episode') == episode and row.get('filename') == target.name]
        if len(matching) != 1 or int(matching[0].get('width_px', 0)) != NAVER_WIDTH or int(matching[0].get('bytes', 0)) != target.stat().st_size:
            raise ValueError(f'Export manifest does not accurately record {episode}/{target.name}.')


def update_plan(plan_path, episode, cut_count):
    lines = plan_path.read_text(encoding='utf-8-sig').splitlines()
    changed = False
    for i, line in enumerate(lines):
        if not line.startswith('|'):
            continue
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and cells[4] == episode:
            parts = line.split('|')
            parts[-2] = f' {cut_count} cuts complete; reviewed; 690px JPG and manifest verified '
            lines[i] = '|'.join(parts)
            changed = True
            break
    if changed:
        plan_path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    else:
        raise ValueError(f'{plan_path.name} has no row for {episode}.')


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r'\d{2}-\d{2}', sys.argv[1]):
        raise SystemExit('Usage: python scripts/finalize_episode.py NN-TT')
    episode = sys.argv[1]
    chapter, topic = episode.split('-')
    if chapter not in SEQUENCE:
        raise ValueError(f'{episode}: chapter is outside the active sequence {SEQUENCE}.')

    folder = (ROOT / 'chapters' / episode).resolve()
    if folder.parent != (ROOT / 'chapters').resolve():
        raise ValueError(f'Invalid episode path: {folder}')
    manifest_path = folder / 'chapter.json'
    review_path = folder / 'webtoon_review.json'
    data = read_json(manifest_path)
    review = read_json(review_path)
    topics = planned_topics(chapter)
    topic_ids = [episode_id for episode_id, _ in topics]
    if episode not in topic_ids:
        raise ValueError(f'{episode} is not in {chapter} Topic plan.')
    if data.get('id') != episode:
        raise ValueError(f'{manifest_path} id does not match {episode}.')
    if not all(review.get(key) == 'passed' for key in REVIEW_KEYS):
        raise ValueError('All five source, visual, and export reviews must pass before completion.')
    if data.get('sourceStatus') != 'source-verified':
        raise ValueError('sourceStatus must be source-verified before completion.')

    done = completed_ids(chapter)
    if done != topic_ids[:len(done)]:
        raise ValueError(f'{chapter} completed episodes are not a sequential prefix: {done}')
    next_index = len(done)
    if next_index >= len(topic_ids) or topic_ids[next_index] != episode:
        raise ValueError(f'{episode} is not the next uncompleted Topic; next is {topic_ids[next_index] if next_index < len(topic_ids) else "none"}.')

    assets = sorted((folder / 'scroll').glob('*.png'))
    expected_assets = [f'{episode}-{i:03d}' for i in range(1, data.get('plannedCutCount', 0) + 1)]
    if [asset.stem for asset in assets] != expected_assets:
        raise ValueError(f'{episode} PNG masters must be sequential: expected {expected_assets}, found {[asset.stem for asset in assets]}.')
    verify_exports(episode, folder, assets, data)

    today = date.today().isoformat()
    data.update(
        status='complete',
        scrollAssets=['scroll/' + asset.name for asset in assets],
        artworkReviewStatus={'state': 'passed', 'assetCount': len(assets), 'completedAt': today},
        naverRequirementsVerifiedAt=today,
        naverRequirementsVerified=NAVER_HELP,
        naverUploadLimitsVerified={'widthPx': NAVER_WIDTH, 'formats': ['jpg', 'gif'], 'maxFileBytes': MAX_FILE_BYTES, 'maxEpisodeBytes': MAX_EPISODE_BYTES, 'verifiedAt': today},
    )
    manifest_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    update_plan(ROOT / 'docs' / f'CHAPTER_{chapter}_PLAN.md', episode, len(assets))
    production_log = ROOT / 'docs' / 'PRODUCTION_LOG.md'
    if not production_log.exists():
        production_log.write_text('# Production log\n', encoding='utf-8')
    with production_log.open('a', encoding='utf-8') as stream:
        stream.write(f'\n- {today} {episode}: {data["sourcePage"]}; source and visual review passed; {len(assets)} cuts and export manifest verified.\n')

    counts = {ch: len(planned_topics(ch)) for ch in SEQUENCE if (ROOT / 'docs' / f'CHAPTER_{ch}_PLAN.md').is_file()}
    upcoming = next_episode(chapter, int(topic), counts)
    state_path = ROOT / '.codex' / 'production_state.json'
    if state_path.is_file():
        state = read_json(state_path)
        state['lastCompletedEpisode'] = episode
        state['currentEpisode'] = upcoming
        state['nextEpisode'] = upcoming
        state['stage'] = 'project-audit' if upcoming is None else ('plan-next-chapter' if upcoming.split('-')[0] not in counts else 'ready-next-episode')
        state['activeExecCell'] = None
        state['resumeInstruction'] = 'Continue with the nextEpisode in production_state.json; preserve completed assets and run the matching chapter-scoped hook after each episode.'
        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    reader = ROOT / 'scripts' / '05_만화보기_웹페이지_만들기.py'
    subprocess.run([sys.executable, str(reader), chapter, '--check'], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(reader), chapter], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(ROOT / '.codex' / 'hooks' / 'book_hooks.py'), '--scope', f'{chapter}-'], cwd=ROOT, check=True)
    print(f'Finalized {episode}; next={upcoming}')


if __name__ == '__main__':
    main()
