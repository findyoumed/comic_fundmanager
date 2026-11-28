"""Render one planned chapter with the existing reader design and completed art only."""
from pathlib import Path
from html import escape
import argparse
import json
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def load_plan(chapter):
    path = ROOT / 'docs' / f'CHAPTER_{chapter}_PLAN.md'
    text = path.read_text(encoding='utf-8-sig')
    heading = next((line[2:].strip() for line in text.splitlines() if line.startswith('# ')), '')
    match = re.match(r'제\d+장\s+(.+?)(?:\s+제작 계획)?$', heading)
    if not match:
        raise ValueError(f'{path.name}: expected a chapter title heading.')
    topics = []
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) >= 5 and re.fullmatch(rf'{chapter}-\d{{2}}', cells[4]):
            topics.append((cells[4], cells[1]))
    expected = [f'{chapter}-{number:02d}' for number in range(1, len(topics) + 1)]
    if not topics or [episode for episode, _ in topics] != expected:
        raise ValueError(f'{path.name}: Topic rows must be consecutive from 01.')
    return match.group(1), topics


def render(chapter):
    title, topics = load_plan(chapter)
    completed = []
    for path in sorted((ROOT / 'chapters').glob(f'{chapter}-*/chapter.json')):
        if not re.fullmatch(rf'{chapter}-\d{{2}}', path.parent.name):
            continue
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        if data.get('status') == 'complete':
            completed.append(data)
    completed_ids = [data.get('id') for data in completed]
    planned_ids = [episode for episode, _ in topics]
    if completed_ids != planned_ids[:len(completed_ids)]:
        raise ValueError(f'Completed episodes must form a sequential prefix: {completed_ids}')
    done = {data['id']: data for data in completed}

    toc, articles = [], []
    for episode, topic in topics:
        label = f'<span class="toc-number">{episode}</span><span>{escape(topic)}</span>'
        if episode in done:
            toc.append(f'<li class="toc-item is-done"><a class="toc-link" href="#episode-{episode}">{label}<span class="toc-status">완성 · 읽기</span></a></li>')
        else:
            toc.append(f'<li class="toc-item"><span class="toc-link">{label}<span class="toc-status">제작 예정</span></span></li>')

    for data in completed:
        episode = data['id']
        folder = ROOT / 'chapters' / episode
        images = []
        for index, asset in enumerate(data['scrollAssets'], 1):
            path = (folder / asset).resolve()
            if not path.is_relative_to(folder.resolve()) or not path.is_file():
                raise FileNotFoundError(f'{episode}: invalid or missing scroll asset {asset}')
            with Image.open(path) as image_file:
                width, height = image_file.size
            images.append(f'<img src="../../chapters/{episode}/{escape(asset, quote=True)}" alt="{escape(data["title"], quote=True)} · {index}번째 세로 컷" loading="lazy" width="{width}" height="{height}">')
        explanation_path = (folder / data.get('explanation', 'explanation.md')).resolve()
        explanation = ''
        if explanation_path.is_relative_to(ROOT) and explanation_path.is_file():
            explanation_text = explanation_path.read_text(encoding='utf-8-sig')
            paragraphs = [p.strip() for p in explanation_text.split('\n\n') if p.strip() and not p.startswith('#')]
            explanation = '<section class="explanation"><h3>개념 해설</h3>' + ''.join(
                '<p>' + escape(p.replace('`', '')) + '</p>' for p in paragraphs
            ) + '</section>'
        articles.append(
            f'<article class="episode" id="episode-{episode}"><header class="episode-head">'
            f'<p class="episode-overline">TOPIC {episode[-2:]} · 완성</p><h2>{escape(data["title"])}</h2>'
            f'<p class="source">원전 연결: {escape(data["sourcePage"])}</p></header>'
            f'<div class="comic">' + '\n'.join(images) +
            f'</div>{explanation}</article>'
        )
    if len(completed) < len(topics):
        upcoming = topics[len(completed)][0]
        articles.append(f'<section class="upcoming" id="episode-{upcoming}"><h2>다음 회차 · {upcoming}</h2><p>그림과 검수를 마친 회차를 순서대로 추가합니다.</p></section>')

    reader_dir = ROOT / 'docs' / 'readers'
    template_path = reader_dir / 'book_reader.html'
    if not template_path.is_file():
        available = sorted(reader_dir.glob('book_reader_*.html'))
        if not available:
            raise FileNotFoundError('No existing reader design template was found.')
        template_path = available[-1]
    template = template_path.read_text(encoding='utf-8-sig')
    style_match = re.search(r'<style>(.*?)</style>', template, re.S)
    if not style_match:
        raise ValueError('book_reader.html has no style template.')
    style = style_match.group(1)
    style = re.sub(r'(\.progress span\s*\{[^}]*?width:)\s*[^;]+;', rf'\g<1> {len(completed)/len(topics)*100:.2f}%;', style)
    page = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)} · 만화교과서</title><style>{style}</style></head><body>
<div class="reader"><header class="masthead"><div class="brand">살면서 써먹는 경제 · 투자 만화교과서</div><div class="edition">투자자산운용사 · 제3과목 제{int(chapter)}장</div></header>
<div class="layout"><nav class="toc" aria-label="제{int(chapter)}장 목차"><h2>제{int(chapter)}장 목차</h2><p class="toc-intro">원전 Topic 순서 · 완성 회차만 열립니다</p><ol class="toc-list">{''.join(toc)}</ol></nav>
<main class="book"><header class="cover"><p class="cover-kicker">제{int(chapter)}장 · 세로 스크롤 학습만화</p><h1>{escape(title)}</h1><div class="cover-mark"><div class="progress" aria-label="{len(topics)}개 중 {len(completed)}개 완성"><span></span></div><strong>{len(completed)} / {len(topics)} 회차</strong></div></header>{''.join(articles)}<footer class="footer">원전과 연결한 세로 스크롤 학습만화</footer></main></div></div></body></html>'''
    anchors = re.findall(r'\bid="([^"]+)"', page)
    if len(anchors) != len(set(anchors)):
        raise ValueError('Duplicate reader anchors.')
    if not all(anchor in anchors for anchor in re.findall(r'href="#([^"]+)"', page)):
        raise ValueError('Reader link points to a missing anchor.')
    return page, len(completed)


def update_navigation(target):
    readers = []
    reader_dir = ROOT / 'docs' / 'readers'
    readers.extend((path.stem.removeprefix('book_reader_'), path) for path in reader_dir.glob('book_reader_*.html'))
    readers = sorted(dict(readers + [(target.stem.removeprefix('book_reader_'), target)]).items())
    links = ' · '.join(f'<a href="{path.name}">제{int(chapter_id)}장</a>' for chapter_id, path in readers if path.is_file())
    nav = f'<p id="chapter-navigation">{links}</p>'
    for _, path in readers:
        if not path.is_file():
            continue
        content = path.read_text(encoding='utf-8-sig')
        if 'id="chapter-navigation"' in content:
            content = re.sub(r'<p id="chapter-navigation">.*?</p>', nav, content)
        else:
            content = content.replace('<div class="reader">', '<div class="reader">' + nav, 1)
        path.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    chapters = sorted(path.name[8:10] for path in (ROOT / 'docs').glob('CHAPTER_*_PLAN.md') if re.fullmatch(r'CHAPTER_\d{2}_PLAN\.md', path.name))
    parser.add_argument('chapter', choices=chapters)
    parser.add_argument('--check', action='store_true', help='Validate without writing a reader')
    args = parser.parse_args()
    page, count = render(args.chapter)
    if not args.check:
        target = ROOT / 'docs' / 'readers' / f'book_reader_{args.chapter}.html'
        target.write_text(page, encoding='utf-8')
        update_navigation(target)
    print(f'Chapter {args.chapter} reader validated: {count} complete; write={not args.check}')
