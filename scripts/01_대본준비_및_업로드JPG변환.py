"""Prepare and export episodes from their reviewed production specification."""
# [LOG: 20261126_1251]
from pathlib import Path
import argparse
import csv
import json
import re
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
COMMON = ('Use case: illustration-story. Finished Korean vertical-scroll educational webtoon, portrait 1024x1536. '
          'Use the approved text-free character reference for identity and watercolor ink style; never copy any text from a reference image. '
          'Use the canonical trio consistently: sister with long low ponytail, beige jacket, black top, brown wide pants, no freckles; '
          'short stocky boyfriend with spiky brown-black hair, thick eyebrows, orange hoodie, dark cargo pants; '
          'girlfriend with short bob, freckles, half-lidded eyes, cream shirt, teal overalls. Do not substitute a new analyst character. '
          '2-4 spacious vertically stacked scenes with clear gutters, large accurate Korean lettering legible at phone width. '
          'Lettering-block-first, single-pass composition is mandatory: lock each speaker?s exact dialogue, line breaks, font size, line spacing, and text width first; then size and shape each balloon around that already-laid-out text block with generous margins. Never draw a blank/fixed balloon first and squeeze text into it. Once text and balloon geometry fit, render the final Korean lettering, balloons, tails, characters, actions, and scene together in this same image. Never add speech balloons or lettering in a separate pass. If lettering is wrong or cramped, adjust line breaks and composition, then regenerate the entire cut. '
          'Do not render source-page metadata, watermarks, speaker name prefixes, production instructions, or invented numbers. '
          'A small footer may show only the cut ID supplied for this image. '
          'All economic arrows and visual metaphors must agree with labels; no guaranteed returns. ')


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def prepare(folder):
    spec = json.loads((folder/'production.json').read_text(encoding='utf-8-sig'))
    assert not (folder/'chapter.json').exists(), 'Existing episode must be edited explicitly'
    (folder/'scroll').mkdir(exist_ok=True)
    lines = [f'# {spec["id"]} {spec["title"]}', '', '## 학습 목표', '', spec['goal'], '', '## 이야기 갈등', '', spec['conflict'], '', '## 원전 확인', '', spec['sourceDetails'], '']
    board = [f'# {spec["id"]} 세로 스크롤 콘티', '']
    prompts = []
    for i, cut in enumerate(spec['cuts'], 1):
        cut_id = f'{spec["id"]}-{i:03}'
        lines += [f'### {cut_id}.png — {cut["title"]}', '- 원전: '+cut['source'], '- 장면: '+cut['scene']]
        lines += ['- '+d['speaker']+': “'+d['text']+'”' for d in cut.get('dialogue', [])]
        lines += ['- 표시 문구: '+x for x in cut.get('labels', [])]+['']
        board += [f'{i:02}. {cut["title"]}', cut['scene'], '']
        dialogue = ' '.join('Bubble spoken by '+d['speaker']+' (DO NOT render speaker name): '+json.dumps(d['text'],ensure_ascii=False)+'.' for d in cut.get('dialogue', []))
        prompt = COMMON + 'Scene: '+cut['scene']+'. '+dialogue+' Exact caption/diagram labels: '+json.dumps(cut.get('labels',[]),ensure_ascii=False)+'. '
        prompt += ('First cut title: '+json.dumps(cut['title'],ensure_ascii=False)+'. ' if i==1 else 'No episode title banner. ')
        prompt += cut.get('constraints','')
        prompts.append({'cut':cut_id,'prompt':prompt})
    (folder/'script.md').write_text('\n'.join(lines),encoding='utf-8')
    (folder/'storyboard.md').write_text('\n'.join(board),encoding='utf-8')
    (folder/'explanation.md').write_text(spec['explanation']+'\n',encoding='utf-8')
    write_json(folder/'image_prompts.json',prompts)
    (folder/'image_prompts.md').write_text('# 이미지 프롬프트\n\n내장 image_gen 사용. 캐릭터 외형 참조는 ../../assets/canonical_character_reference.png이며, 인물 외형만 제공하고 글자·경제 사실은 제공하지 않는다. 전체 컷별 프롬프트는 image_prompts.json에 보관한다.\n',encoding='utf-8')
    data = {k:spec[k] for k in ['id','title','sourceChapter','sourceTopic','sourcePage','sourceDetails']}
    data.update(sourceStatus='source-verified',format='naver-webtoon-vertical-scroll',episodeGoal=spec['goal'],script='script.md',storyboard='storyboard.md',explanation='explanation.md',imagePrompts='image_prompts.md',status='script-ready-art-pending',plannedCutCount=len(prompts),scrollAssets=[],review='webtoon_review.json',exportDirectory=f'../../upload_ready/naver_challenge/{spec["id"]}',exportManifest='../../upload_ready/NAVER_EXPORT_MANIFEST.csv')
    write_json(folder/'chapter.json',data)
    write_json(folder/'webtoon_review.json',{**{k:'pending' for k in ['mobile_readability','scroll_flow','character_consistency','source_accuracy','naver_export_check']},'notes':'원전 시각 대조와 대본·콘티 확정. 그림 검토 전.'})
    print(f'Prepared {spec["id"]}: {len(prompts)} cuts')


def resolve_cut_count(data, files):
    """Determine expected cut count from plannedCutCount or actual scroll PNG count."""
    planned = data.get('plannedCutCount')
    if planned:
        return int(planned)
    return len(files)


def update_manifest(rows_to_upsert, replace_all=False):
    """Update upload_ready/NAVER_EXPORT_MANIFEST.csv with exported JPG metadata."""
    manifest = ROOT / 'upload_ready/NAVER_EXPORT_MANIFEST.csv'
    manifest.parent.mkdir(parents=True, exist_ok=True)
    if replace_all or not manifest.is_file():
        final_rows = rows_to_upsert
    else:
        old = list(csv.DictReader(manifest.open(encoding='utf-8-sig', newline='')))
        updated_eps = {r['episode'] for r in rows_to_upsert}
        final_rows = [r for r in old if r['episode'] not in updated_eps] + rows_to_upsert

    final_rows.sort(key=lambda r: (r['episode'], r['filename']))
    temp = manifest.with_suffix('.csv.new')
    with temp.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=['episode', 'filename', 'width_px', 'height_px', 'bytes'],
            quoting=csv.QUOTE_ALL,
        )
        writer.writeheader()
        writer.writerows(final_rows)
    temp.replace(manifest)


def export_episode(folder, update_csv=True):
    """Export ordered PNG masters of one episode to 690px-wide Naver Challenge JPGs."""
    chapter_file = folder / 'chapter.json'
    if chapter_file.is_file():
        data = json.loads(chapter_file.read_text(encoding='utf-8-sig'))
        ep = data.get('id') or folder.name
    else:
        data = {}
        ep = folder.name

    files = sorted((folder / 'scroll').glob('*.png'))
    if not files:
        raise FileNotFoundError(f'{ep}: scroll 폴더에 PNG 이미지가 없습니다.')

    expected_count = resolve_cut_count(data, files)
    expected_stems = [f'{ep}-{i:03}' for i in range(1, expected_count + 1)]
    if [p.stem for p in files] != expected_stems:
        raise ValueError(
            f'{ep}: Incomplete or unordered masters (expected {len(expected_stems)} files, found {len(files)})'
        )

    dest = ROOT / 'upload_ready/naver_challenge' / ep
    dest.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in files:
        im = Image.open(p).convert('RGB')
        im = im.resize((690, round(im.height * 690 / im.width)), Image.Resampling.LANCZOS)
        target = dest / (p.stem + '.jpg')
        im.save(target, 'JPEG', quality=90, optimize=True, progressive=True)
        rows.append(
            dict(
                episode=ep,
                filename=target.name,
                width_px=im.width,
                height_px=im.height,
                bytes=target.stat().st_size,
            )
        )

    assert all(r['bytes'] < 5242880 for r in rows), f'{ep}: 5MB 초과 파일이 있습니다.'
    assert sum(r['bytes'] for r in rows) < 52428800, f'{ep}: 에피소드 총 용량이 50MB를 초과합니다.'

    if update_csv:
        update_manifest(rows, replace_all=False)
        print(json.dumps({'episode': ep, 'files': len(rows), 'bytes': sum(r['bytes'] for r in rows)}))
    return rows


def export(folder):
    export_episode(folder, update_csv=True)


def export_all():
    """Export all episodes in chapters/ that have complete sequential scroll PNGs."""
    chapters_root = ROOT / 'chapters'
    all_rows = []
    exported_eps = []
    skipped = []

    for folder in sorted(chapters_root.iterdir()):
        if not folder.is_dir() or not re.fullmatch(r'\d{2}-\d{2}', folder.name):
            continue
        scroll_dir = folder / 'scroll'
        if not scroll_dir.is_dir() or not list(scroll_dir.glob('*.png')):
            skipped.append((folder.name, 'PNG 없음'))
            continue
        try:
            rows = export_episode(folder, update_csv=False)
            all_rows.extend(rows)
            exported_eps.append(folder.name)
        except Exception as exc:
            skipped.append((folder.name, str(exc)))

    update_manifest(all_rows, replace_all=True)
    print(
        json.dumps(
            {
                'exportedEpisodes': len(exported_eps),
                'totalFiles': len(all_rows),
                'totalBytes': sum(r['bytes'] for r in all_rows),
                'skipped': skipped,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('operation', choices=['prepare', 'export'])
    parser.add_argument('episode', help="에피소드 ID (예: 07-08) 또는 일괄 변환 시 'all'")
    args = parser.parse_args()
    if args.operation == 'export' and args.episode == 'all':
        export_all()
    else:
        folder = (ROOT / 'chapters' / args.episode).resolve()
        assert folder.parent == (ROOT / 'chapters').resolve(), 'Invalid episode path'
        {'prepare': prepare, 'export': export}[args.operation](folder)
