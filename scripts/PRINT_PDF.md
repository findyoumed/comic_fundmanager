# 만화를 인쇄용 HTML / PDF로 만들기

프로젝트 폴더의 `make_pdf.bat`를 더블클릭하고 `05-01` 같은 완료 회차 번호를 입력하세요. Python 3.9 이상과 Edge 또는 Chrome이 필요합니다. 추가 Python 패키지는 필요하지 않습니다.

PowerShell에서는 프로젝트 폴더에서 실행합니다.

```powershell
python .\scripts\make_print_html.py 05-01 --pdf
```

결과는 `output/pdf/05-01_print.pdf`입니다. 기존 파일이 있으면 덮어쓰지 않습니다. 다른 이름을 지정하려면:

```powershell
python .\scripts\make_print_html.py 05-01 --pdf --output "output/pdf/05-01_new.pdf"
```

HTML만 만들어 브라우저에서 열려면:

```powershell
python .\scripts\make_print_html.py 05-01 --open
```

브라우저에서 Ctrl+P → PDF로 저장을 선택할 수도 있습니다. A4 세로, 머리글/바닥글 끄기를 사용하세요.

회차의 `chapter.json`에 기록된 원화 순서와 기존 해설을 사용합니다. A4 여백 10mm, 만화 한 컷당 한 페이지이며 앞에 제목·학습목표, 뒤에 해설이 들어갑니다. 과거 11쪽 샘플과 표지 구성은 다르며 현재의 검토된 본문을 사용합니다. 미완료 회차는 출력하지 않습니다.

HTML과 브라우저 프로필 등 중간 파일은 Windows 임시 폴더의 `comic-print-*`에 생성됩니다. HTML을 나중에 다시 열려면 해당 임시 폴더가 남아 있어야 합니다. 스크립트는 `tmp`가 아닌 `scripts`에 보관합니다. 기존 `만화.pdf`와 원화는 수정하지 않습니다.
