import argparse
import csv
import hashlib
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMAGE_SUFFIXES = {'.png', '.jpg', '.jpeg', '.webp'}
NAVER_WIDTH = 690
NAVER_FILE_LIMIT = 5 * 1024 * 1024
NAVER_EPISODE_LIMIT = 50 * 1024 * 1024
REVIEW_KEYS = (
    'mobile_readability',
    'scroll_flow',
    'character_consistency',
    'source_accuracy',
    'naver_export_check',
)
CHAPTER_SCOPES = {
    '01-': {'plan': 'CHAPTER_01_PLAN.md', 'topics': 13, 'chapter_label': 'Chapter 1'},
    '04-': {'plan': 'docs/CHAPTER_04_PLAN.md', 'topics': 19, 'chapter_label': 'Chapter 4'},
    '05-': {'plan': 'docs/CHAPTER_05_PLAN.md', 'topics': 18, 'chapter_label': 'Chapter 5'},
    '06-': {'plan': 'docs/CHAPTER_06_PLAN.md', 'topics': 19, 'chapter_label': 'Chapter 6'},
    '07-': {'plan': 'docs/CHAPTER_07_PLAN.md', 'topics': 11, 'chapter_label': 'Chapter 7'},
    '08-': {'plan': 'docs/CHAPTER_08_PLAN.md', 'topics': 10, 'chapter_label': 'Chapter 8'},
    '09-': {'plan': 'docs/CHAPTER_09_PLAN.md', 'topics': 9, 'chapter_label': 'Chapter 9'},
}


def jpeg_dimensions(path):
    """Return dimensions from a JPEG SOF marker without external dependencies."""
    with path.open('rb') as stream:
        data = stream.read()
    if not data.startswith(b'\xff\xd8'):
        return None
    index = 2
    while index < len(data):
        while index < len(data) and data[index] != 0xff:
            index += 1
        while index < len(data) and data[index] == 0xff:
            index += 1
        if index >= len(data):
            return None
        marker = data[index]
        index += 1
        if marker in {0xD8, 0xD9, 0x01} or 0xD0 <= marker <= 0xD7:
            continue
        if index + 2 > len(data):
            return None
        length = int.from_bytes(data[index:index + 2], 'big')
        if length < 2 or index + length > len(data):
            return None
        if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
            height = int.from_bytes(data[index + 3:index + 5], 'big')
            width = int.from_bytes(data[index + 5:index + 7], 'big')
            return width, height
        index += length
    return None


def validate_chapter_scope(root, scope, manifests):
    config = CHAPTER_SCOPES.get(scope)
    match = re.fullmatch(r'(\d{2})-', scope or '')
    if not config and not match:
        return None, []

    errors = []
    episode_prefix = scope.rstrip('-')
    if config:
        plan_name = config['plan']
        expected_count = config['topics']
        chapter_label = config['chapter_label']
    else:
        plan_name = f'docs/CHAPTER_{match.group(1)}_PLAN.md'
        expected_count = None
        chapter_label = f'Chapter {int(match.group(1))}'
    plan_path = root / plan_name
    planned = []
    if not plan_path.is_file():
        errors.append(f'missing {plan_name} for {chapter_label} scope')
    else:
        for line in plan_path.read_text(encoding='utf-8-sig').splitlines():
            cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
            if len(cells) >= 5 and cells[0].isdigit() and re.fullmatch(rf'{re.escape(episode_prefix)}-\d{{2}}', cells[4]):
                planned.append((cells[0], cells[1], cells[4]))
        if expected_count is None:
            expected_count = len(planned)
            if not expected_count:
                errors.append(f'{plan_name}: no ordered Topic-to-episode rows found')
        if len(planned) != expected_count:
            errors.append(f'{plan_name}: expected {expected_count} planned Topics, found {len(planned)}')

    if expected_count is None:
        return None, errors
    expected_ids = [f"{episode_prefix}-{n:02d}" for n in range(1, expected_count + 1)]
    if planned and [row[2] for row in planned] != expected_ids:
        errors.append(f'{plan_name}: {chapter_label} episodes must map Topic 01 through Topic {expected_count:02d} in order')

    planned_by_id = {episode_id: (topic_number, title) for topic_number, title, episode_id in planned}
    found_ids = [manifest.parent.name for manifest in manifests]
    if found_ids != expected_ids[:len(found_ids)]:
        errors.append(f'{chapter_label} episode manifests must be produced sequentially from {expected_ids[0]} without gaps')

    complete_count = 0
    complete_ids = []
    export_manifest_path = root / 'upload_ready' / 'NAVER_EXPORT_MANIFEST.csv'
    export_rows = {}
    if export_manifest_path.is_file():
        try:
            with export_manifest_path.open(encoding='utf-8-sig', newline='') as stream:
                for row in csv.DictReader(stream):
                    export_rows[(row.get('episode'), row.get('filename'))] = row
        except Exception as exc:
            errors.append(f'{export_manifest_path}: {exc}')
    for manifest in manifests:
        try:
            data = json.loads(manifest.read_text(encoding='utf-8-sig'))
        except Exception:
            continue
        episode_id = data.get('id', manifest.parent.name)
        planned_row = planned_by_id.get(episode_id)
        if planned_row:
            topic_number, title = planned_row
            source_topic = str(data.get('sourceTopic', ''))
            topic_number_int = int(topic_number)
            topic_marker = re.search(r'Topic\s+0*' + str(topic_number_int) + r'\b', source_topic)
            if not topic_marker or title not in source_topic:
                errors.append(f'{manifest}: sourceTopic does not match {config["plan"]} Topic {topic_number_int:02d}')
        if data.get('status') == 'complete':
            complete_count += 1
            episode_id = data.get('id', manifest.parent.name)
            complete_ids.append(episode_id)
            png_assets = data.get('scrollAssets', [])
            if not png_assets:
                errors.append(f'{manifest}: complete episode has no scrollAssets list')
        # Validate every saved scroll cut as soon as it is exported, not only
        # after the episode is marked complete. This keeps each checkpoint in
        # the actual Naver upload format while production is in progress.
        export_dir_value = data.get('exportDirectory')
        if not export_dir_value:
            if data.get('status') == 'complete':
                errors.append(f'{manifest}: complete episode has no exportDirectory')
            continue
        export_dir = (manifest.parent / export_dir_value).resolve()
        scroll_dir = manifest.parent / 'scroll'
        active_pngs = sorted(scroll_dir.glob('*.png')) if scroll_dir.is_dir() else []
        if data.get('status') == 'complete':
            declared = sorted(data.get('scrollAssets', []))
            actual = sorted(f'scroll/{p.name}' for p in active_pngs)
            if declared != actual:
                errors.append(f'{manifest}: complete scrollAssets must match every active PNG')
        total_bytes = 0
        for png_path in active_pngs:
            jpg_path = export_dir / (png_path.stem + '.jpg')
            if not jpg_path.is_file():
                errors.append(f'{manifest}: missing Naver JPG for saved cut {jpg_path}')
                continue
            file_size = jpg_path.stat().st_size
            total_bytes += file_size
            dimensions = jpeg_dimensions(jpg_path)
            if dimensions is None:
                errors.append(f'{jpg_path}: invalid JPEG image')
            elif dimensions[0] != NAVER_WIDTH:
                errors.append(f'{jpg_path}: width must be {NAVER_WIDTH}px, found {dimensions[0]}px')
            if file_size > NAVER_FILE_LIMIT:
                errors.append(f'{jpg_path}: exceeds the 5MB Naver per-file limit')
            row = export_rows.get((episode_id, jpg_path.name))
            if row is None:
                errors.append(f'{export_manifest_path}: missing row for {episode_id}/{jpg_path.name}')
            else:
                try:
                    if int(row.get('width_px', 0)) != NAVER_WIDTH or int(row.get('bytes', 0)) != file_size:
                        errors.append(f'{export_manifest_path}: dimensions/bytes do not match {jpg_path}')
                except (TypeError, ValueError):
                    errors.append(f'{export_manifest_path}: invalid dimensions/bytes for {episode_id}/{jpg_path.name}')
        if total_bytes > NAVER_EPISODE_LIMIT:
            errors.append(f'{manifest}: exported episode exceeds the 50MB Naver limit')

    if complete_ids != expected_ids[:len(complete_ids)]:
        errors.append(f'{chapter_label} completed episodes must form a sequential Topic prefix; found {complete_ids}')

    progress = {
        'planned_topics': expected_count,
        'episodes_found': len(manifests),
        'episodes_complete': complete_count,
        'topics_remaining': expected_count - complete_count,
    }
    return progress, errors


def validate_chapter8_release_batch(root, episode_ids):
    """Validate frozen Chapter 8 scroll art through review and export records."""
    errors = []
    plan_path = root / 'docs' / 'CHAPTER_08_PLAN.md'
    planned = {}
    if not plan_path.is_file():
        return {'scope': '08-', 'release_episodes': episode_ids, 'reviewed_pngs': 0,
                'errors': [f'missing {plan_path.name}'], 'webtoon_ready': False,
                'chapter_progress': {'release_pngs': 0, 'requested_pngs': 0}}
    for line in plan_path.read_text(encoding='utf-8-sig').splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and cells[0].isdigit() and re.fullmatch(r'08-\d{2}', cells[4]):
            planned[cells[4]] = (int(cells[0]), cells[1])

    csv_path = root / 'upload_ready' / 'NAVER_EXPORT_MANIFEST.csv'
    export_rows = {}
    try:
        with csv_path.open(encoding='utf-8-sig', newline='') as stream:
            for row in csv.DictReader(stream):
                key = (row.get('episode'), row.get('filename'))
                if key in export_rows:
                    errors.append(f'{csv_path}: duplicate manifest row for {key[0]}/{key[1]}')
                export_rows[key] = row
    except Exception as exc:
        errors.append(f'{csv_path}: {exc}')

    expected_rows = set()
    reviewed_total = 0
    for episode_id in episode_ids:
        if episode_id not in planned:
            errors.append(f'{plan_path}: missing Topic row for {episode_id}')
            continue
        topic_number, topic_title = planned[episode_id]
        folder = root / 'chapters' / episode_id
        try:
            data = json.loads((folder / 'chapter.json').read_text(encoding='utf-8-sig'))
            review = json.loads((folder / 'webtoon_review.json').read_text(encoding='utf-8-sig'))
        except Exception as exc:
            errors.append(f'{episode_id}: missing/invalid chapter or review JSON: {exc}')
            continue
        if data.get('id') != episode_id:
            errors.append(f'{episode_id}: chapter id does not match folder')
        source_topic = str(data.get('sourceTopic', ''))
        if not re.search(r'Topic\s+0*' + str(topic_number) + r'\b', source_topic):
            errors.append(f'{episode_id}: sourceTopic does not match Topic {topic_number:02d}')
        if topic_title not in source_topic:
            errors.append(f'{episode_id}: sourceTopic does not include the planned topic title')
        if not data.get('sourcePrintedPages') or not data.get('sourcePhysicalPages'):
            errors.append(f'{episode_id}: printed and physical source pages must be recorded separately')

        pngs = sorted((folder / 'scroll').glob('*.png'))
        count = int(data.get('plannedCutCount') or 0)
        expected_ids = [f'{episode_id}-{i:03d}' for i in range(1, count + 1)]
        if not count or [p.stem for p in pngs] != expected_ids:
            errors.append(f'{episode_id}: planned count does not match ordered PNG masters')
        if sorted(data.get('scrollAssets', [])) != sorted(f'scroll/{p.name}' for p in pngs):
            errors.append(f'{episode_id}: scrollAssets do not match current PNG masters')
        reviewed_total += len(pngs)

        for key in ('script', 'storyboard', 'explanation'):
            path = folder / data.get(key, f'{key}.md')
            if not path.is_file():
                errors.append(f'{episode_id}: missing {key} file')
            elif key in ('script', 'storyboard'):
                body = path.read_text(encoding='utf-8-sig')
                missing = [cut_id for cut_id in expected_ids if cut_id not in body]
                if missing:
                    errors.append(f'{episode_id}: {key} does not reference all cuts: {missing}')

        if review.get('episode') != episode_id:
            errors.append(f'{episode_id}: webtoon review episode id mismatch')
        for key in REVIEW_KEYS:
            if review.get(key) != 'passed':
                errors.append(f'{episode_id}: {key} is not passed')
        audit = review.get('noNewArtAudit', {})
        png_hashes = audit.get('pngSha256', {})
        mobile = audit.get('mobile390', {})
        for png in pngs:
            digest = hashlib.sha256(png.read_bytes()).hexdigest()
            if png_hashes.get(png.stem) != digest:
                errors.append(f'{episode_id}: {png.stem} lacks a current PNG review hash')
            preview = folder / 'review_390' / f'{png.stem}.jpg'
            preview_hash = hashlib.sha256(preview.read_bytes()).hexdigest() if preview.is_file() else None
            record = mobile.get(png.stem, {})
            if (not preview_hash or record.get('sha256') != preview_hash
                    or record.get('inspected') is not True or record.get('readable') is not True):
                errors.append(f'{episode_id}: {png.stem} lacks a current inspected 390px preview')

        export_dir = (folder / data.get('exportDirectory', '')).resolve()
        total_bytes = 0
        for index, png in enumerate(pngs, 1):
            jpg_name = f'{episode_id}-{index:03d}.jpg'
            jpg = export_dir / jpg_name
            key = (episode_id, jpg_name)
            expected_rows.add(key)
            dims = jpeg_dimensions(jpg) if jpg.is_file() else None
            if dims is None or dims[0] != NAVER_WIDTH:
                errors.append(f'{episode_id}: missing/invalid 690px JPEG {jpg_name}')
                continue
            size = jpg.stat().st_size
            total_bytes += size
            row = export_rows.get(key)
            if (not row or int(row.get('width_px', 0)) != NAVER_WIDTH
                    or int(row.get('height_px', 0)) != dims[1]
                    or int(row.get('bytes', 0)) != size):
                errors.append(f'{episode_id}: export manifest row is missing/stale for {jpg_name}')
            if size > NAVER_FILE_LIMIT:
                errors.append(f'{episode_id}: {jpg_name} exceeds 5MB')
        if total_bytes > NAVER_EPISODE_LIMIT:
            errors.append(f'{episode_id}: exported episode exceeds 50MB')
        if data.get('status') != 'complete':
            errors.append(f'{episode_id}: status is not complete after release gates')

    complete_ids = []
    for index in range(1, 11):
        path = root / 'chapters' / f'08-{index:02d}' / 'chapter.json'
        try:
            data = json.loads(path.read_text(encoding='utf-8-sig'))
            if data.get('status') == 'complete':
                complete_ids.append(data.get('id', path.parent.name))
        except Exception as exc:
            errors.append(f'{path}: {exc}')
    expected_prefix = [f'08-{i:02d}' for i in range(1, len(complete_ids) + 1)]
    if complete_ids != expected_prefix:
        errors.append(f'Chapter 8 completion statuses are not a sequential Topic prefix: {complete_ids}')
    actual_rows = {key for key in export_rows if key[0] in episode_ids}
    if actual_rows != expected_rows:
        errors.append(f'{csv_path}: target batch rows do not exactly match expected JPGs')
    reader_path = root / 'docs' / 'readers' / 'book_reader_08.html'
    if not reader_path.is_file():
        errors.append('missing docs/readers/book_reader_08.html')
    else:
        reader = reader_path.read_text(encoding='utf-8-sig')
        for episode_id in episode_ids:
            if f'id="episode-{episode_id}"' not in reader:
                errors.append(f'{reader_path.name}: missing completed episode anchor {episode_id}')
    return {'scope': '08-', 'release_episodes': episode_ids, 'reviewed_pngs': reviewed_total,
            'errors': errors, 'webtoon_ready': not errors,
            'chapter_progress': {'release_pngs': reviewed_total, 'requested_pngs': len(expected_rows)}}


def validate_release_batch(root, scope, episode_ids):
    """Validate only the explicitly authorized, already-reviewed export batch."""
    if scope == '08-':
        return validate_chapter8_release_batch(root, episode_ids)
    errors = []
    character_reference = root / 'chapters' / 'canonical_character_reference.png'
    if not character_reference.is_file():
        errors.append(f'missing {character_reference.relative_to(root)}')
    plan_path = root / 'docs' / 'CHAPTER_07_PLAN.md'
    planned = {}
    if not plan_path.is_file():
        return ['missing docs/CHAPTER_07_PLAN.md for Chapter 7 release batch']
    for line in plan_path.read_text(encoding='utf-8-sig').splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and cells[0].isdigit() and re.fullmatch(r'07-\d{2}', cells[4]):
            planned[cells[4]] = (int(cells[0]), cells[1])

    csv_path = root / 'upload_ready' / 'NAVER_EXPORT_MANIFEST.csv'
    export_rows = {}
    if csv_path.is_file():
        try:
            with csv_path.open(encoding='utf-8-sig', newline='') as stream:
                for row in csv.DictReader(stream):
                    key = (row.get('episode'), row.get('filename'))
                    if key in export_rows:
                        errors.append(f'{csv_path}: duplicate manifest row for {key[0]}/{key[1]}')
                    export_rows[key] = row
        except Exception as exc:
            errors.append(f'{csv_path}: {exc}')
    else:
        errors.append(f'missing {csv_path.relative_to(root)}')

    reviewed_total = 0
    for episode_id in episode_ids:
        if episode_id not in planned:
            errors.append(f'{plan_path}: missing planned row for {episode_id}')
            continue
        topic_number, topic_title = planned[episode_id]
        folder = root / 'chapters' / episode_id
        manifest_path = folder / 'chapter.json'
        try:
            data = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
            source_topic = str(data.get('sourceTopic', ''))
            if episode_id == '07-07':
                if not re.search(r'Topic\s+0*7\b', source_topic):
                    errors.append(f'{manifest_path}: sourceTopic should identify Topic 07')
            elif (not re.search(r'Topic\s+0*' + str(topic_number) + r'\b', source_topic)
                  or topic_title not in source_topic):
                errors.append(f'{manifest_path}: sourceTopic should match Topic {topic_number:02d}')
            if data.get('id') != episode_id:
                errors.append(f'{manifest_path}: id does not match its episode folder')
        except Exception as exc:
            errors.append(f'{manifest_path}: {exc}')
            continue

        pngs = sorted((folder / 'scroll').glob('*.png'))
        episode_total_bytes = 0
        cut_ids = [path.stem for path in pngs]
        expected_ids = [f'{episode_id}-{index:03d}' for index in range(1, len(pngs) + 1)]
        expected_counts = {'07-07': 11, '07-08': 19, '07-09': 15, '07-10': 7, '07-11': 18}
        if len(pngs) != expected_counts[episode_id]:
            errors.append(f'{folder / "scroll"}: expected {expected_counts[episode_id]} reviewed PNG masters, found {len(pngs)}')
        if not pngs or cut_ids != expected_ids:
            errors.append(f'{folder / "scroll"}: PNG masters must be sequential from 001')
        declared_assets = sorted(data.get('scrollAssets', []))
        actual_assets = sorted(f'scroll/{path.name}' for path in pngs)
        if declared_assets != actual_assets:
            errors.append(f'{manifest_path}: scrollAssets do not match current PNG masters')

        review_path = folder / 'webtoon_review.json'
        try:
            review = json.loads(review_path.read_text(encoding='utf-8-sig'))
            if episode_id == '07-08':
                audit = review.get('freshAudit', {})
                records = audit.get('perCut', {})
                if audit.get('currentPngCount') != len(pngs) or list(records) != cut_ids:
                    errors.append(f'{review_path}: current master review must cover every PNG in order')
                if 'current masters' not in audit.get('status', ''):
                    errors.append(f'{review_path}: review does not identify current masters')
            elif episode_id == '07-07':
                cuts = review.get('per_cut', [])
                if [cut.get('cut') for cut in cuts] != cut_ids:
                    errors.append(f'{review_path}: prior source/text review must cover all PNGs in order')
                for key in ('mobile_readability', 'scroll_flow', 'character_consistency', 'source_accuracy'):
                    if review.get(key) != 'passed':
                        errors.append(f'{review_path}: {key} is not passed')
                records = {cut.get('cut'): cut for cut in cuts}
            else:
                cuts = review.get('cuts', [])
                if [cut.get('cut') for cut in cuts] != cut_ids:
                    errors.append(f'{review_path}: cut review must cover every PNG in order')
                if 'review' not in review.get('status', ''):
                    errors.append(f'{review_path}: episode review status is not passed')
                records = {cut.get('cut'): cut for cut in cuts}

            for cut_id, png_path in zip(cut_ids, pngs):
                record = records.get(cut_id, {})
                png_hash = hashlib.sha256(png_path.read_bytes()).hexdigest()
                if episode_id == '07-08':
                    checks = ('directScanInspected', 'scriptAndStoryboardAligned',
                              'visibleLetteringCheckedAt390px', 'speakerAndTailChecked',
                              'learnerRestatementInDialogue')
                    if record.get('sha256') != png_hash:
                        errors.append(f'{review_path}: {cut_id} PNG review hash is stale')
                    if not record.get('sourceClaim') or not record.get('narrativeProgression'):
                        errors.append(f'{review_path}: {cut_id} lacks source/narrative notes')
                    if not isinstance(record.get('sequentialPanelBeats'), int) or record['sequentialPanelBeats'] < 2:
                        errors.append(f'{review_path}: {cut_id} needs two reviewed sequential beats')
                    if any(record.get(key) is not True for key in checks):
                        errors.append(f'{review_path}: {cut_id} source/text/speaker/mobile gate is pending')
                elif episode_id == '07-07':
                    if record.get('status') != 'passed' or not record.get('note'):
                        errors.append(f'{review_path}: {cut_id} source/content review is not passed')
                    if record.get('pngSha256') != png_hash:
                        errors.append(f'{review_path}: {cut_id} current PNG review hash is stale')
                else:
                    mobile = record.get('mobile390px', {})
                    if record.get('image', {}).get('sha256') != png_hash:
                        errors.append(f'{review_path}: {cut_id} PNG review hash is stale')
                    if not record.get('sourcePage') or not record.get('claim'):
                        errors.append(f'{review_path}: {cut_id} source page/claim is missing')
                    if any(not record.get(key) for key in ('exactVisibleDialogue', 'speakerTailOrder',
                                                           'characterConsistency', 'narrativeProgression',
                                                           'disposition')):
                        errors.append(f'{review_path}: {cut_id} text/speaker/character/narrative review is incomplete')
                    if mobile.get('width') != 390 or mobile.get('inspected') is not True or mobile.get('readable') is not True:
                        errors.append(f'{review_path}: {cut_id} 390px review is not passed')

                export_dir = (folder / data.get('exportDirectory', '')).resolve()
                jpg_path = export_dir / f'{cut_id}.jpg'
                preview_path = folder / 'review_390' / f'{cut_id}.jpg'
                artifacts = record.get('publicationArtifacts', {})
                for required_path in (jpg_path, preview_path):
                    if not required_path.is_file():
                        errors.append(f'{required_path}: missing publication derivative')
                if not jpg_path.is_file() or not preview_path.is_file():
                    continue
                jpg_size = jpg_path.stat().st_size
                episode_total_bytes += jpg_size
                width_height = jpeg_dimensions(jpg_path)
                if width_height is None or width_height[0] != NAVER_WIDTH:
                    errors.append(f'{jpg_path}: invalid JPEG or width is not {NAVER_WIDTH}px')
                if jpg_size > NAVER_FILE_LIMIT:
                    errors.append(f'{jpg_path}: exceeds the 5MB Naver per-file limit')
                preview_dimensions = jpeg_dimensions(preview_path)
                if preview_dimensions is None or preview_dimensions[0] != 390:
                    errors.append(f'{preview_path}: invalid JPEG or width is not 390px')
                jpg_hash = hashlib.sha256(jpg_path.read_bytes()).hexdigest()
                preview_hash = hashlib.sha256(preview_path.read_bytes()).hexdigest()
                if artifacts.get('jpgSha256') != jpg_hash or artifacts.get('mobile390Sha256') != preview_hash:
                    errors.append(f'{review_path}: {cut_id} publication derivative hashes are stale')
                if artifacts.get('pngSha256') != png_hash:
                    errors.append(f'{review_path}: {cut_id} publication record is not bound to current PNG')
                row = export_rows.get((episode_id, jpg_path.name))
                if row is None:
                    errors.append(f'{csv_path}: missing row for {episode_id}/{jpg_path.name}')
                else:
                    try:
                        if (int(row.get('width_px', 0)) != NAVER_WIDTH
                                or int(row.get('height_px', 0)) != width_height[1]
                                or int(row.get('bytes', 0)) != jpg_size):
                            errors.append(f'{csv_path}: width/bytes mismatch for {episode_id}/{jpg_path.name}')
                    except (TypeError, ValueError):
                        errors.append(f'{csv_path}: invalid width/bytes for {episode_id}/{jpg_path.name}')
                reviewed_total += 1
            if episode_total_bytes > NAVER_EPISODE_LIMIT:
                errors.append(f'{episode_id}: exported episode exceeds the 50MB Naver limit')
        except Exception as exc:
            errors.append(f'{review_path}: {exc}')
            continue

        if episode_id == '07-07':
            for key in ('script', 'storyboard', 'explanation'):
                path = (folder / data.get(key, '')).resolve()
                if not path.is_relative_to(root) or not path.is_file():
                    errors.append(f'{manifest_path}: missing current {key} at {data.get(key)}')
            if review.get('naver_export_check') != 'passed':
                errors.append(f'{review_path}: Naver export check is not passed')
            source_audit_path = folder / 'visual_source_audit.json'
            try:
                source_audit = json.loads(source_audit_path.read_text(encoding='utf-8-sig'))
                source_cuts = source_audit.get('cuts', [])
                if source_audit.get('status') != 'passed' or [cut.get('cut') for cut in source_cuts] != cut_ids:
                    errors.append(f'{source_audit_path}: source/visual review must pass for every cut in order')
                for cut in source_cuts:
                    cut_id = cut.get('cut', '')
                    image_path = folder / 'scroll' / f'{cut_id}.png'
                    if (cut.get('status') != 'passed' or cut.get('imageVisualMatches') is not True
                            or not cut.get('sourcePage') or not cut.get('sourceClaims')
                            or cut.get('pngSha256') != hashlib.sha256(image_path.read_bytes()).hexdigest()):
                        errors.append(f'{source_audit_path}: {cut_id} lacks current direct source/image evidence')
            except Exception as exc:
                errors.append(f'{source_audit_path}: {exc}')
            script_path = (folder / data.get('script', '')).resolve()
            if script_path.is_file():
                banned = re.compile(r'(?:\uad50\uc7ac|\uad50\uacfc\uc11c|\ucc45|\uc6d0\ubb38|\ud398\uc774\uc9c0)')
                for number, utterance in enumerate(re.findall(r'[\u201c\u300c]([^\u201d\u300d]+)[\u201d\u300d]', script_path.read_text(encoding='utf-8-sig')), 1):
                    if banned.search(utterance):
                        errors.append(f'{script_path}: reader-facing quoted segment {number} mentions a source')

        if episode_id != '07-08':
            narrative_path = folder / 'webtoon_narrative_audit.json'
            try:
                narrative = json.loads(narrative_path.read_text(encoding='utf-8-sig'))
                cuts = narrative.get('cuts', [])
                accepted_status = (narrative.get('status') == 'passed' if episode_id == '07-07'
                                   else str(narrative.get('status', '')).startswith('pass-current-master'))
                if not accepted_status:
                    errors.append(f'{narrative_path}: current-master narrative status is not passed')
                if [cut.get('cut') for cut in cuts] != cut_ids:
                    errors.append(f'{narrative_path}: narrative review must cover every current PNG in order')
                for cut in cuts:
                    if cut.get('status') != 'pass' or cut.get('dialogueIsInBalloons') is not True:
                        errors.append(f'{narrative_path}: {cut.get("cut")} narrative/balloon gate is pending')
                    if cut.get('labelsAreSecondaryToAction') is not True or cut.get('unsupportedDramaticImplication') is not False:
                        errors.append(f'{narrative_path}: {cut.get("cut")} source/story boundary is not passed')
                    progression = cut.get('panelProgression', {})
                    if not (progression.get('passes_two_beat_gate') is True
                            or progression.get('twoDistinctSequentialBeats') is True):
                        errors.append(f'{narrative_path}: {cut.get("cut")} needs two reviewed sequential beats')
                    if episode_id == '07-07':
                        if not cut.get('sourcePage') or not cut.get('sourceClaim'):
                            errors.append(f'{narrative_path}: {cut.get("cut")} source page/claim is missing')
                        for key in ('exactVisibleDialogueMatchesScript', 'sourceScanVerified'):
                            if cut.get(key) is not True:
                                errors.append(f'{narrative_path}: {cut.get("cut")} {key} is pending')
                        required_true = ('narrativeComicPass', 'balloonsIntegratedWithScene',
                                         'balloonTextSpeakerTailVerified', 'charactersInteract', 'dialogueBalloonFit',
                                         'sourceClaimVisible', 'characterConsistency', 'mobile390Readable')
                        for key in required_true:
                            if cut.get(key) is not True:
                                errors.append(f'{narrative_path}: {cut.get("cut")} {key} is pending')
                        if not isinstance(cut.get('panelCount'), int) or cut['panelCount'] < 2:
                            errors.append(f'{narrative_path}: {cut.get("cut")} needs at least two visual beats')
                        if not isinstance(cut.get('storyBeats'), list) or len(cut['storyBeats']) < 2:
                            errors.append(f'{narrative_path}: {cut.get("cut")} storyBeats must list two actions')
                        for key in ('sceneGoal', 'obstacle', 'characterChoice', 'visibleConsequence',
                                    'characterAction', 'emotionalBeat', 'inspectedAt'):
                            if not cut.get(key):
                                errors.append(f'{narrative_path}: {cut.get("cut")} {key} is missing')
                        if any(cut.get(key) is not False for key in ('expositionCardDominant', 'teachingBoardDominant')):
                            errors.append(f'{narrative_path}: {cut.get("cut")} explanatory devices dominate the action')
                        ratio = cut.get('speechAreaRatio')
                        if not isinstance(ratio, (int, float)) or ratio > 0.55:
                            errors.append(f'{narrative_path}: {cut.get("cut")} text area ratio is missing or above 55%')
                        for key, image_path in (
                            ('pngSha256', folder / 'scroll' / f'{cut.get("cut")}.png'),
                            ('jpgSha256', root / 'upload_ready' / 'naver_challenge' / episode_id / f'{cut.get("cut")}.jpg'),
                            ('mobile390Sha256', folder / 'review_390' / f'{cut.get("cut")}.jpg'),
                        ):
                            expected_hash = cut.get(key)
                            if not image_path.is_file() or expected_hash != hashlib.sha256(image_path.read_bytes()).hexdigest():
                                errors.append(f'{narrative_path}: {cut.get("cut")} {key} is missing or stale')
            except Exception as exc:
                errors.append(f'{narrative_path}: {exc}')

    expected_manifest_rows = {
        (episode_id, f'{episode_id}-{index:03d}.jpg')
        for episode_id in episode_ids
        for index in range(1, {'07-07': 11, '07-08': 19, '07-09': 15, '07-10': 7, '07-11': 18}[episode_id] + 1)
    }
    actual_manifest_rows = {key for key in export_rows if key[0] in episode_ids}
    expected_total = sum({'07-07': 11, '07-08': 19, '07-09': 15, '07-10': 7, '07-11': 18}[item]
                         for item in episode_ids)
    chapter_statuses = []
    for number in range(1, 12):
        status_path = root / 'chapters' / f'07-{number:02d}' / 'chapter.json'
        try:
            status_data = json.loads(status_path.read_text(encoding='utf-8-sig'))
            if status_data.get('status') == 'complete':
                chapter_statuses.append(status_data.get('id', status_path.parent.name))
        except Exception as exc:
            errors.append(f'{status_path}: {exc}')
    expected_complete_prefix = [f'07-{number:02d}' for number in range(1, len(chapter_statuses) + 1)]
    if chapter_statuses != expected_complete_prefix:
        errors.append(f'Chapter 7 completion statuses are not a sequential Topic prefix: {chapter_statuses}')
    if actual_manifest_rows != expected_manifest_rows:
        errors.append(f'{csv_path}: target batch rows do not exactly match the {expected_total} expected JPGs')
    if reviewed_total != expected_total:
        errors.append(f'publication batch expected {expected_total} verified cuts, found {reviewed_total}')

    reader_path = root / 'docs' / 'readers' / 'book_reader_07.html'
    if not reader_path.is_file():
        errors.append('missing docs/readers/book_reader_07.html')
    else:
        reader = reader_path.read_text(encoding='utf-8-sig')
        if 'id="episode-07-07"' not in reader:
            errors.append('docs/readers/book_reader_07.html: expected next in-progress Topic 07 anchor is missing')
    return {
        'scope': scope or 'all',
        'release_episodes': episode_ids,
        'reviewed_pngs': reviewed_total,
        'errors': errors,
        'webtoon_ready': not errors,
        'chapter_progress': {'release_pngs': reviewed_total, 'requested_pngs': expected_total},
    }


def validate_frozen_art_reconciliation(root, manifest, data, review, segments):
    """Validate reconciled frozen art or an explicitly archived replacement-art review."""
    episode_id = data.get('id', manifest.parent.name)
    if not re.fullmatch(r'06-1[5-9]|07-0[1-7]', episode_id):
        return False, []
    audit = (review or {}).get('noNewArtAudit', {})
    if not audit:
        return False, []

    errors = []
    audit_path = manifest.parent / 'webtoon_review.json'
    mode = audit.get('mode')
    replacement_mode = mode == 'replacement-art-reconciliation'
    if mode not in {'frozen-art-reconciliation', 'replacement-art-reconciliation'} or audit.get('status') != 'passed':
        errors.append(f'{audit_path}: supported artwork reconciliation mode/status must pass')
    if replacement_mode:
        if audit.get('artworkChanged') is not True:
            errors.append(f'{audit_path}: replacement-art reconciliation must record artworkChanged=true')
        expected_replacements = {
            '06-15': ['06-15-004', '06-15-007'],
            '06-16': ['06-16-011'],
            '06-18': ['06-18-004', '06-18-005', '06-18-007'],
            '06-19': ['06-19-011'],
        }.get(episode_id, [])
        replacements = audit.get('replacementCuts', {})
        if list(replacements) != expected_replacements:
            errors.append(f'{audit_path}: replacementCuts must match the explicitly reviewed episode cuts')
        for cut_id in expected_replacements:
            replacement = replacements.get(cut_id, {})
            active_png = manifest.parent / 'scroll' / f'{cut_id}.png'
            for key in ('originalArchive', 'replacementArtifact'):
                relpath = replacement.get(key)
                artifact = (root / relpath).resolve() if relpath else None
                if not artifact or not artifact.is_file() or not artifact.is_relative_to(root.resolve()):
                    errors.append(f'{audit_path}: {cut_id} {key} must point to a preserved in-project artifact')
            original = (root / replacement['originalArchive']).resolve() if replacement.get('originalArchive') else None
            generated = (root / replacement['replacementArtifact']).resolve() if replacement.get('replacementArtifact') else None
            if original and original.is_file() and replacement.get('originalPngSha256') != hashlib.sha256(original.read_bytes()).hexdigest():
                errors.append(f'{audit_path}: {cut_id} archived original PNG hash is stale')
            if generated and generated.is_file():
                generated_hash = hashlib.sha256(generated.read_bytes()).hexdigest()
                if replacement.get('replacementPngSha256') != generated_hash:
                    errors.append(f'{audit_path}: {cut_id} replacement artifact hash is stale')
                if active_png.is_file() and generated_hash != hashlib.sha256(active_png.read_bytes()).hexdigest():
                    errors.append(f'{audit_path}: {cut_id} replacement artifact does not match the active PNG')
            for key in ('sourceClaimPreserved', 'exactTextVerified', 'characterConsistency', 'speakerTailVerified', 'mobile390Inspected'):
                if replacement.get(key) is not True:
                    errors.append(f'{audit_path}: {cut_id} {key} must be passed')
    elif audit.get('artworkChanged') is not False:
        errors.append(f'{audit_path}: frozen-art reconciliation must confirm artworkChanged=false')
    if not audit.get('reviewedAt') or not audit.get('sourceReviewBasis'):
        errors.append(f'{audit_path}: reconciliation date and source-review basis are required')
    for key in ('scriptCutInventoryMatches', 'storyboardCutInventoryMatches'):
        if audit.get(key) is not True:
            errors.append(f'{audit_path}: {key} must be true')

    source_path = audit.get('sourceImagePath')
    source_image = (root / source_path).resolve() if source_path else None
    if not source_image or not source_image.is_file() or not source_image.is_relative_to(root.resolve()):
        errors.append(f'{audit_path}: a verified source scan image inside the project is required')
    else:
        expected_source_hash = audit.get('sourceImageSha256')
        actual_source_hash = hashlib.sha256(source_image.read_bytes()).hexdigest()
        if not expected_source_hash or expected_source_hash != actual_source_hash:
            errors.append(f'{audit_path}: source scan image hash is missing or stale')

    pngs = [p for p in segments if p.suffix.lower() == '.png']
    expected_ids = [p.stem for p in pngs]
    records = audit.get('perCut', {})
    if list(records) != expected_ids:
        errors.append(f'{audit_path}: perCut must cover all frozen PNGs in order')
    for cut_id in expected_ids:
        record = records.get(cut_id, {})
        for key in ('sourcePage', 'sourceClaims', 'narrativeProgression'):
            if not record.get(key):
                errors.append(f'{audit_path}: {cut_id} is missing {key}')
        for key in ('imageVisualMatches', 'sourceClaimReviewed', 'scriptAndStoryboardAligned',
                    'visibleLetteringCheckedAt390px', 'speakerAndTailChecked',
                    'narrativeProgressionReviewed'):
            if record.get(key) is not True:
                errors.append(f'{audit_path}: {cut_id} {key} is not passed')
        if not isinstance(record.get('sequentialPanelBeats'), int) or record['sequentialPanelBeats'] < 2:
            errors.append(f'{audit_path}: {cut_id} needs at least two reviewed story beats')
        for key, image_path in (
            ('pngSha256', manifest.parent / 'scroll' / f'{cut_id}.png'),
            ('jpgSha256', root / 'upload_ready' / 'naver_challenge' / episode_id / f'{cut_id}.jpg'),
            ('mobile390Sha256', manifest.parent / 'review_390' / f'{cut_id}.jpg'),
        ):
            if not image_path.is_file():
                errors.append(f'{audit_path}: {cut_id} is missing {image_path.relative_to(root)}')
                continue
            digest = hashlib.sha256(image_path.read_bytes()).hexdigest()
            if record.get(key) != digest:
                errors.append(f'{audit_path}: {cut_id} {key} is missing or stale')
    return not errors, errors


def check(root=ROOT, scope=None):
    errors = []
    warnings = []
    draft_assets = []

    if not (root / 'docs' / 'GOAL.md').is_file():
        errors.append('missing docs/GOAL.md')
    character_reference = root / 'chapters' / 'canonical_character_reference.png'
    if not character_reference.is_file() and not (root / 'docs' / 'CHARACTER_SHEET.md').is_file():
        errors.append('missing canonical character reference')

    all_manifests = sorted((root / 'chapters').glob('*/chapter.json'))
    manifests = [m for m in all_manifests
                 if re.fullmatch(r'\d{2}-\d{2}', m.parent.name)
                 and (scope is None or m.parent.name.startswith(scope))]
    if scope is not None and not manifests:
        errors.append(f'no episode manifests matched scope {scope!r}')

    for manifest in manifests:
        try:
            data = json.loads(manifest.read_text(encoding='utf-8-sig'))
            if not data.get('id'):
                errors.append(f'{manifest}: missing id')
            if not data.get('title'):
                errors.append(f'{manifest}: missing title')
            if not (data.get('source_pages') or data.get('sourcePage')):
                errors.append(f'{manifest}: missing source page mapping')
            for key in ('script', 'storyboard', 'explanation'):
                filename = data.get(key, f'{key}.md')
                if not (manifest.parent / filename).is_file():
                    errors.append(f'{manifest}: missing file {filename}')
        except Exception as exc:
            errors.append(f'{manifest}: {exc}')
            continue

        scroll_dir = manifest.parent / 'scroll'
        segments = sorted(
            p for p in scroll_dir.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES
        ) if scroll_dir.is_dir() else []
        episode_id = data.get('id', manifest.parent.name)
        # Reader-facing dialogue must explain concepts directly without naming the source book.
        if re.fullmatch(r'06-1[5-9]|07-(?:0[1-9]|1[01])', episode_id):
            # "책" is also the last syllable of "정책" (investment policy),
            # a valid reader-facing finance term. Keep detecting book mentions
            # while excluding this known compound-word false positive.
            source_reference_terms = re.compile(r'(?:\uad50\uc7ac|\uad50\uacfc\uc11c|(?<!\uc815)\ucc45|\uc6d0\ubb38|\ud398\uc774\uc9c0)')
            for key in ('script', 'storyboard'):
                dialogue_path = manifest.parent / data.get(key, f'{key}.md')
                if not dialogue_path.is_file():
                    continue
                dialogue_content = dialogue_path.read_text(encoding='utf-8-sig')
                quoted_dialogue = re.findall(r'[\u201c\u300c]([^\u201d\u300d]+)[\u201d\u300d]', dialogue_content)
                for dialogue_no, utterance in enumerate(quoted_dialogue, 1):
                    if source_reference_terms.search(utterance):
                        errors.append(
                            f'{dialogue_path}: reader-facing quoted text must not mention a book/source '
                            f'(quoted segment {dialogue_no}: {utterance})'
                        )

        actual_scroll_assets = [f'scroll/{p.name}' for p in segments if p.suffix.lower() == '.png']
        declared_scroll_assets = data.get('scrollAssets', [])
        if data.get('status') == 'complete' and sorted(declared_scroll_assets) != sorted(actual_scroll_assets):
            errors.append(f'{manifest}: scrollAssets must match the PNG files in scroll/')
        if len(segments) < 2:
            warnings.append(f'{manifest.parent}: needs at least two sequential images in scroll/')
        else:
            expected = [f'{episode_id}-{i:03d}' for i in range(1, len(segments) + 1)]
            actual = [p.stem for p in segments]
            if actual != expected:
                warnings.append(f'{manifest.parent}: scroll images must be named 001, 002, ... without gaps')

        review_file = manifest.parent / 'webtoon_review.json'
        review = None
        try:
            review = json.loads(review_file.read_text(encoding='utf-8-sig'))
            pending_review = [key for key in REVIEW_KEYS if review.get(key) != 'passed']
            for key in pending_review:
                warnings.append(f'{review_file}: {key} review is not passed')
            if data.get('status') == 'complete' and pending_review:
                errors.append(f'{manifest}: cannot be complete while required webtoon reviews are pending')
        except Exception:
            warnings.append(f'{manifest.parent}: missing valid webtoon_review.json')
            if data.get('status') == 'complete':
                errors.append(f'{manifest}: cannot be complete without a valid webtoon_review.json')

        frozen_art_ready, frozen_art_errors = validate_frozen_art_reconciliation(
            root, manifest, data, review, segments
        )
        errors.extend(frozen_art_errors)

        # Episodes with an explicit claim-level audit must not be completed from
        # episode-level labels alone. Keep legacy episodes without this file intact.
        source_review_value = data.get('sourceContentReview')
        if source_review_value:
            source_review_path = manifest.parent / source_review_value
            try:
                source_review = json.loads(source_review_path.read_text(encoding='utf-8-sig'))
                claim_states = [
                    claim.get('status')
                    for cut in source_review.get('cuts', [])
                    for claim in cut.get('claims', [])
                ]
                uncovered = source_review.get('uncoveredSourceClaims', [])
                mismatched_cuts = [
                    cut.get('cut') for cut in source_review.get('cuts', [])
                    if cut.get('status') in {'mismatch', 'uncovered'}
                ]
                claim_pending = source_review.get('status') != 'passed' or any(state != 'passed' for state in claim_states) or bool(uncovered) or bool(mismatched_cuts)
                if claim_pending:
                    warnings.append(f'{source_review_path}: claim-level source review is pending or has uncovered/mismatched claims')
                if data.get('status') == 'complete' and claim_pending:
                    errors.append(f'{manifest}: cannot be complete while claim-level source review is pending or mismatched')
            except Exception as exc:
                warnings.append(f'{source_review_path}: missing or invalid claim-level source review ({exc})')
                if data.get('status') == 'complete':
                    errors.append(f'{manifest}: cannot be complete without a valid claim-level source review')

        # Chapter 7 episodes 10 onward were reopened after the user flagged a
        # possible mismatch between the artwork and its lesson. Historical
        # episode/review labels are insufficient; require a fresh per-cut
        # inspection record tied to the actual saved artwork.
        if episode_id in {'07-10', '07-11'}:
            visual_audit_path = manifest.parent / 'visual_source_audit.json'
            try:
                visual_audit = json.loads(visual_audit_path.read_text(encoding='utf-8-sig'))
                audit_cuts = visual_audit.get('cuts', [])
                expected_cut_ids = [p.stem for p in segments if p.suffix.lower() == '.png']
                audited_cut_ids = [cut.get('cut') for cut in audit_cuts]
                if visual_audit.get('status') != 'passed':
                    errors.append(f'{visual_audit_path}: visual-source audit must pass before Chapter 7 release')
                if audited_cut_ids != expected_cut_ids:
                    errors.append(f'{visual_audit_path}: audit must list every actual PNG cut in scroll order')
                for cut in audit_cuts:
                    if cut.get('status') != 'passed' or cut.get('imageVisualMatches') is not True:
                        errors.append(f'{visual_audit_path}: {cut.get("cut")} lacks a passed direct image/source inspection')
                    if not cut.get('sourcePage') or not cut.get('sourceClaims'):
                        errors.append(f'{visual_audit_path}: {cut.get("cut")} must cite its source page and claims')
                    cut_id = cut.get('cut', '')
                    png_path = manifest.parent / 'scroll' / f'{cut_id}.png'
                    jpg_path = root / 'upload_ready' / 'naver_challenge' / episode_id / f'{cut_id}.jpg'
                    if not cut.get('inspectedAt'):
                        errors.append(f'{visual_audit_path}: {cut_id} must record the direct inspection date')
                    for key, image_path in (('pngSha256', png_path), ('jpgSha256', jpg_path)):
                        if not image_path.is_file():
                            errors.append(f'{visual_audit_path}: {cut_id} is missing audited image {image_path.relative_to(root)}')
                            continue
                        expected_hash = cut.get(key)
                        actual_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
                        if not expected_hash:
                            errors.append(f'{visual_audit_path}: {cut_id} has no {key} fingerprint')
                        elif expected_hash != actual_hash:
                            errors.append(f'{visual_audit_path}: {cut_id} {key} is stale; re-inspect the changed image')
            except Exception as exc:
                errors.append(f'{visual_audit_path}: missing or invalid mandatory visual-source audit ({exc})')

        # Chapter 6 Topics 15-19 were reopened for a complete source-first
        # redraw. Legacy completion labels and legacy art do not satisfy this
        # gate. A fresh claim-to-image audit must match the current PNG/JPGs.
        if re.fullmatch(r'06-1[5-9]', episode_id) and not frozen_art_ready:
            visual_audit_path = manifest.parent / 'visual_source_audit.json'
            try:
                visual_audit = json.loads(visual_audit_path.read_text(encoding='utf-8-sig'))
                audit_cuts = visual_audit.get('cuts', [])
                planned_count = data.get('plannedCutCount')
                if not isinstance(planned_count, int) or planned_count < 1:
                    errors.append(f'{manifest}: plannedCutCount must be set from the approved source-first script')
                    expected_cut_ids = []
                else:
                    expected_cut_ids = [f'{episode_id}-{i:03d}' for i in range(1, planned_count + 1)]
                actual_cut_ids = [p.stem for p in segments if p.suffix.lower() == '.png']
                audited_cut_ids = [cut.get('cut') for cut in audit_cuts]
                if visual_audit.get('sourcePdf') not in {'책_투자자산운용사_p1195.pdf', '../../책_투자자산운용사_p1195.pdf'}:
                    errors.append(f'{visual_audit_path}: audit must identify the user-selected p1195 source PDF')
                if visual_audit.get('status') != 'passed':
                    errors.append(f'{visual_audit_path}: fresh cut-level source/visual audit must pass before release')
                if actual_cut_ids != expected_cut_ids:
                    errors.append(f'{manifest}: new PNGs must match the approved plannedCutCount in sequence')
                if audited_cut_ids != expected_cut_ids:
                    errors.append(f'{visual_audit_path}: audit must list every planned cut in sequence')
                for cut in audit_cuts:
                    cut_id = cut.get('cut', '')
                    if cut.get('status') != 'passed' or cut.get('imageVisualMatches') is not True:
                        errors.append(f'{visual_audit_path}: {cut_id} lacks a passed direct source/image comparison')
                    if cut.get('dialogueFirstLayout') is not True or cut.get('balloonsIntegratedWithScene') is not True:
                        errors.append(f'{visual_audit_path}: {cut_id} must use dialogue-first integrated balloon composition')
                    if cut.get('balloonTextSpeakerTailVerified') is not True:
                        errors.append(f'{visual_audit_path}: {cut_id} must verify exact balloon text, speaker, tail, and reading order')
                    if not cut.get('sourcePage') or not cut.get('sourceClaims'):
                        errors.append(f'{visual_audit_path}: {cut_id} must cite its p1195 page and exact source claims')
                    if not cut.get('inspectedAt'):
                        errors.append(f'{visual_audit_path}: {cut_id} must record the inspection date')
                    for key, image_path in (
                        ('pngSha256', manifest.parent / 'scroll' / f'{cut_id}.png'),
                        ('jpgSha256', root / 'upload_ready' / 'naver_challenge' / episode_id / f'{cut_id}.jpg'),
                        ('mobile390Sha256', manifest.parent / 'review_390' / f'{cut_id}.jpg'),
                    ):
                        if not image_path.is_file():
                            errors.append(f'{visual_audit_path}: {cut_id} is missing {image_path.relative_to(root)}')
                            continue
                        expected_hash = cut.get(key)
                        actual_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
                        if not expected_hash:
                            errors.append(f'{visual_audit_path}: {cut_id} has no {key} fingerprint')
                        elif expected_hash != actual_hash:
                            errors.append(f'{visual_audit_path}: {cut_id} {key} is stale; re-inspect the changed asset')
            except Exception as exc:
                errors.append(f'{visual_audit_path}: missing or invalid mandatory 06-15..06-19 redraw audit ({exc})')

        # Fresh story-first review is mandatory for the reopened Chapter 6
        # episodes and every Chapter 7 episode in the active user goal. Source
        # correctness alone does not make a static explainer slide a comic.
        if re.fullmatch(r'06-1[5-9]|07-0[1-7]', episode_id) and not frozen_art_ready:
            preproduction_path = manifest.parent / 'preproduction_gate.json'
            try:
                preproduction = json.loads(preproduction_path.read_text(encoding='utf-8-sig'))
                source_cuts = preproduction.get('cuts', [])
                source_ids = [cut.get('cut') for cut in source_cuts]
                planned_count = data.get('plannedCutCount')
                if isinstance(planned_count, int) and planned_count > 0:
                    required_source_ids = [f'{episode_id}-{i:03d}' for i in range(1, planned_count + 1)]
                else:
                    required_source_ids = source_ids
                if preproduction.get('status') != 'approved':
                    errors.append(f'{preproduction_path}: source-first preproduction gate must be approved before image generation/release')
                if not required_source_ids or source_ids != required_source_ids:
                    errors.append(f'{preproduction_path}: must lock every planned cut claim and learning purpose in order')
                for source_cut in source_cuts:
                    source_issues = []
                    for key in ('sourcePage', 'sourceClaim', 'learningPurpose'):
                        if not source_cut.get(key):
                            source_issues.append(f'{key} missing')
                    for key in ('directSourceVerified', 'scriptAligned', 'storyboardAligned'):
                        if source_cut.get(key) is not True:
                            source_issues.append(f'{key} must be true before art generation')
                    explanation_steps = source_cut.get('explanationSteps', [])
                    if len(explanation_steps) < 2:
                        source_issues.append('at least two explanationSteps required')
                    if source_cut.get('learnerRestatement') is not True:
                        source_issues.append('learnerRestatement must be true')
                    if source_issues:
                        errors.append(f'{preproduction_path}: {source_cut.get("cut", "unknown cut")} failed source-first gate: ' + '; '.join(source_issues))
            except Exception as exc:
                errors.append(f'{preproduction_path}: missing or invalid mandatory source-first gate ({exc})')

            narrative_path = manifest.parent / 'webtoon_narrative_audit.json'
            try:
                narrative = json.loads(narrative_path.read_text(encoding='utf-8-sig'))
                cuts = narrative.get('cuts', [])
                expected_ids = [p.stem for p in segments if p.suffix.lower() == '.png']
                if re.fullmatch(r'06-1[5-9]', episode_id):
                    count = data.get('plannedCutCount')
                    if isinstance(count, int) and count > 0:
                        expected_ids = [f'{episode_id}-{i:03d}' for i in range(1, count + 1)]
                if narrative.get('status') != 'passed':
                    errors.append(f'{narrative_path}: story-first webtoon audit must pass')
                if [cut.get('cut') for cut in cuts] != expected_ids:
                    errors.append(f'{narrative_path}: audit must cover every expected cut in order')
                for cut in cuts:
                    cut_id = cut.get('cut', '')
                    issues = []
                    if cut.get('status') != 'passed' or cut.get('narrativeComicPass') is not True:
                        issues.append('comic-scene approval pending')
                    if not isinstance(cut.get('panelCount'), int) or cut['panelCount'] < 2:
                        issues.append('needs at least two visual beats/panels')
                    if len(cut.get('storyBeats', [])) < 2:
                        issues.append('needs setup/action/reaction notes')
                    # A count of panels and a generic action field can still
                    # describe an explainer slide. Require a legible dramatic
                    # through-line for the scene, without requiring invented
                    # financial stakes or unsupported plot facts.
                    for key in ('sceneGoal', 'obstacle', 'characterChoice', 'visibleConsequence'):
                        if not cut.get(key):
                            issues.append(f'{key} missing; scene needs a goal/obstacle/choice/consequence')
                    if not isinstance(cut.get('panelProgression'), list) or len(cut['panelProgression']) < 2:
                        issues.append('panelProgression must describe at least two distinct visual changes')
                    elif len(set(cut['panelProgression'])) < 2:
                        issues.append('panelProgression repeats the same visual beat')
                    if cut.get('dialogueIsInBalloons') is not True:
                        issues.append('dialogue must be visibly attached to a speaker in balloons')
                    if cut.get('dialogueFirstLayout') is not True or cut.get('balloonsIntegratedWithScene') is not True:
                        issues.append('dialogue and balloon layout must be composed together, with dialogue finalized first')
                    if cut.get('balloonTextSpeakerTailVerified') is not True:
                        issues.append('exact balloon text, speaker, tail, and reading order must be visually verified')
                    if cut.get('labelsAreSecondaryToAction') is not True:
                        issues.append('labels/explanatory devices must remain secondary to character action')
                    if cut.get('unsupportedDramaticImplication') is not False:
                        issues.append('unsupportedDramaticImplication must be explicitly false')
                    for key in ('characterAction', 'emotionalBeat'):
                        if not cut.get(key):
                            issues.append(f'{key} missing')
                    for key in ('compositionVariation', 'charactersInteract', 'dialogueBalloonFit',
                                'sourceClaimVisible', 'characterConsistency', 'mobile390Readable'):
                        if cut.get(key) is not True:
                            issues.append(f'{key} pending')
                    for key in ('expositionCardDominant', 'teachingBoardDominant'):
                        if cut.get(key) is not False:
                            issues.append(f'{key} must be false')
                    ratio = cut.get('speechAreaRatio')
                    if not isinstance(ratio, (int, float)) or ratio > 0.55:
                        issues.append('dialogue/text area exceeds 55% or is unrecorded')
                    if not cut.get('inspectedAt'):
                        issues.append('inspection date missing')
                    for key, image_path in (
                        ('pngSha256', manifest.parent / 'scroll' / f'{cut_id}.png'),
                        ('jpgSha256', root / 'upload_ready' / 'naver_challenge' / episode_id / f'{cut_id}.jpg'),
                        ('mobile390Sha256', manifest.parent / 'review_390' / f'{cut_id}.jpg'),
                    ):
                        if not image_path.is_file():
                            issues.append(f'missing {image_path.relative_to(root)}')
                            continue
                        expected_hash = cut.get(key)
                        actual_hash = hashlib.sha256(image_path.read_bytes()).hexdigest()
                        if not expected_hash:
                            issues.append(f'{key} missing')
                        elif expected_hash != actual_hash:
                            issues.append(f'{key} stale; re-inspect changed art')
                    if issues:
                        errors.append(f'{narrative_path}: {cut_id} audit failed: ' + '; '.join(issues))
            except Exception as exc:
                errors.append(f'{narrative_path}: missing or invalid mandatory story-first audit ({exc})')

        # Chapter 7 Topics 08–11 have current per-cut review records. Validate
        # those records directly instead of imposing the superseded restart
        # preproduction schema or a composition-variety requirement.
        if re.fullmatch(r'07-(?:08|09|10|11)', episode_id):
            review_path = manifest.parent / 'webtoon_review.json'
            expected_ids = [p.stem for p in segments if p.suffix.lower() == '.png']
            try:
                review = json.loads(review_path.read_text(encoding='utf-8-sig'))
                if episode_id == '07-08':
                    audit = review.get('freshAudit', {})
                    records = audit.get('perCut', {})
                    if audit.get('currentPngCount') != len(expected_ids):
                        errors.append(f'{review_path}: currentPngCount does not match current PNGs')
                    if list(records) != expected_ids:
                        errors.append(f'{review_path}: freshAudit must cover all current cuts in order')
                    if 'current masters' not in audit.get('status', ''):
                        errors.append(f'{review_path}: fresh audit must identify the current masters')
                    for cut_id in expected_ids:
                        record = records.get(cut_id, {})
                        required_true = ('directScanInspected', 'scriptAndStoryboardAligned',
                                         'visibleLetteringCheckedAt390px', 'speakerAndTailChecked',
                                         'learnerRestatementInDialogue')
                        if not record.get('sourceClaim') or not record.get('narrativeProgression'):
                            errors.append(f'{review_path}: {cut_id} lacks source/narrative review notes')
                        if not isinstance(record.get('sequentialPanelBeats'), int) or record['sequentialPanelBeats'] < 2:
                            errors.append(f'{review_path}: {cut_id} needs at least two reviewed story beats')
                        for key in required_true:
                            if record.get(key) is not True:
                                errors.append(f'{review_path}: {cut_id} {key} is not passed')
                        png_path = manifest.parent / 'scroll' / f'{cut_id}.png'
                        if record.get('sha256') != hashlib.sha256(png_path.read_bytes()).hexdigest():
                            errors.append(f'{review_path}: {cut_id} current PNG review hash is stale')
                else:
                    cuts = review.get('cuts', [])
                    if [cut.get('cut') for cut in cuts] != expected_ids:
                        errors.append(f'{review_path}: cut review must cover every current PNG in order')
                    if 'review' not in review.get('status', ''):
                        errors.append(f'{review_path}: episode review status is not a reviewed state')
                    for cut in cuts:
                        cut_id = cut.get('cut', '')
                        mobile = cut.get('mobile390px', {})
                        image = cut.get('image', {})
                        if not cut.get('sourcePage') or not cut.get('claim'):
                            errors.append(f'{review_path}: {cut_id} lacks source page/claim')
                        for key in ('exactVisibleDialogue', 'speakerTailOrder', 'characterConsistency',
                                    'narrativeProgression', 'disposition'):
                            if not cut.get(key):
                                errors.append(f'{review_path}: {cut_id} lacks {key}')
                        if mobile.get('width') != 390 or mobile.get('inspected') is not True or mobile.get('readable') is not True:
                            errors.append(f'{review_path}: {cut_id} 390px readability review is not passed')
                        png_path = manifest.parent / 'scroll' / f'{cut_id}.png'
                        if image.get('sha256') != hashlib.sha256(png_path.read_bytes()).hexdigest():
                            errors.append(f'{review_path}: {cut_id} current PNG review hash is stale')
                    narrative_path = manifest.parent / 'webtoon_narrative_audit.json'
                    narrative = json.loads(narrative_path.read_text(encoding='utf-8-sig'))
                    narrative_cuts = narrative.get('cuts', [])
                    if not str(narrative.get('status', '')).startswith('pass-current-master'):
                        errors.append(f'{narrative_path}: current-master narrative review must pass')
                    if [cut.get('cut') for cut in narrative_cuts] != expected_ids:
                        errors.append(f'{narrative_path}: narrative audit must cover all current cuts in order')
                    for cut in narrative_cuts:
                        cut_id = cut.get('cut', '')
                        for key in ('dialogueIsInBalloons', 'labelsAreSecondaryToAction',
                                    'dialogueFirstLayout', 'balloonsIntegratedWithScene',
                                    'balloonTextSpeakerTailVerified', 'mobile390pxReadable'):
                            if cut.get(key) is not True:
                                errors.append(f'{narrative_path}: {cut_id} {key} is not passed')
                        if cut.get('unsupportedDramaticImplication') is not False:
                            errors.append(f'{narrative_path}: {cut_id} unsupported dramatic implication is not ruled out')
                        if cut.get('status') != 'pass':
                            errors.append(f'{narrative_path}: {cut_id} narrative review is not passed')

                for cut_id in expected_ids:
                    record = (review.get('freshAudit', {}).get('perCut', {}).get(cut_id, {})
                              if episode_id == '07-08' else
                              next((item for item in review.get('cuts', []) if item.get('cut') == cut_id), {}))
                    artifacts = record.get('publicationArtifacts', {})
                    for key, image_path in (
                        ('jpgSha256', root / 'upload_ready' / 'naver_challenge' / episode_id / f'{cut_id}.jpg'),
                        ('mobile390Sha256', manifest.parent / 'review_390' / f'{cut_id}.jpg'),
                    ):
                        if not image_path.is_file():
                            errors.append(f'{review_path}: {cut_id} missing publication derivative {image_path.relative_to(root)}')
                        elif artifacts.get(key) != hashlib.sha256(image_path.read_bytes()).hexdigest():
                            errors.append(f'{review_path}: {cut_id} {key} is missing/stale')
            except Exception as exc:
                errors.append(f'{review_path}: missing or invalid current Chapter 7 publication review ({exc})')

        if data.get('format') != 'naver-webtoon-vertical-scroll':
            warnings.append(f'{manifest}: format must be naver-webtoon-vertical-scroll')

    for image in sorted((root / 'chapters').glob('*/*.png')):
        if scope is not None and not image.parent.name.startswith(scope):
            continue
        try:
            with image.open('rb') as stream:
                header = stream.read(24)
            if header[:8] != b'\x89PNG\r\n\x1a\n':
                draft_assets.append(f'{image}: invalid PNG header')
                continue
            width, height = struct.unpack('>II', header[16:24])
            draft_assets.append(f'{image}: {width}x{height} preserved as a legacy page draft')
        except Exception as exc:
            draft_assets.append(f'{image}: image dimension check failed: {exc}')

    return len(manifests), errors, warnings, draft_assets


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Check investment comic project assets and reviews.')
    parser.add_argument('--scope', help='Limit episode checks to a folder prefix, e.g. 08- or 09-.')
    parser.add_argument('--release-episodes', help='Comma-separated, explicitly authorized episode batch for publication checks.')
    args = parser.parse_args()

    if args.release_episodes:
        release_episodes = [item.strip() for item in args.release_episodes.split(',') if item.strip()]
        chapter7_batch = all(re.fullmatch(r'07-(?:07|08|09|10|11)', item) for item in release_episodes)
        chapter8_batch = all(re.fullmatch(r'08-(?:0[1-9]|10)', item) for item in release_episodes)
        if (not release_episodes or len(set(release_episodes)) != len(release_episodes)
                or not (chapter7_batch or chapter8_batch)
                or (args.scope and any(not item.startswith(args.scope) for item in release_episodes))):
            parser.error('--release-episodes must be a unique reviewed Chapter 7 or 8 batch matching --scope')
        result = validate_release_batch(ROOT, args.scope or '07-', release_episodes)
        result['format'] = 'Naver Webtoon only'
        result['note'] = 'The release check covers only the requested batch; status changes are valid only after their own gates and sequential-prefix check pass.'
        print(json.dumps(result, ensure_ascii=False))
        raise SystemExit(0 if result['webtoon_ready'] else 1)

    count, errors, warnings, draft_assets = check(scope=args.scope)
    chapter_progress, chapter_errors = validate_chapter_scope(
        ROOT,
        args.scope,
        [m for m in sorted((ROOT / 'chapters').glob('*/chapter.json'))
         if re.fullmatch(r'\d{2}-\d{2}', m.parent.name)
         and args.scope and m.parent.name.startswith(args.scope)],
    )
    errors.extend(chapter_errors)
    ready = not errors and not warnings
    result = {
        'scope': args.scope or 'all',
        'episodes_checked': count,
        'errors': errors,
        'format': 'Naver Webtoon only',
        'webtoon_ready': ready,
        'webtoon_warnings': warnings,
        'preserved_draft_assets': draft_assets,
        'chapter_progress': chapter_progress,
        'note': 'Scoped checks do not hide warnings from other chapters. Verify current Naver creator upload requirements before publication.',
    }
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if ready else 1)
