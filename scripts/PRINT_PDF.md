# 인쇄용 PDF 만들기

프로젝트 루트에서 `make_pdf.bat`을 실행하고 회차 번호를 입력하세요. 예: `04-01`.
회차를 입력하지 않으면 `04-01`을 사용합니다.

PowerShell에서는 다음처럼 실행할 수 있습니다.

```powershell
python .\scripts\06_인쇄용_PDF_만들기.py 04-01 --pdf
```

PDF는 `output/pdf/04-01_print.pdf`에 생성됩니다. 같은 이름의 파일이 이미 있으면 덮어쓰지 않으므로, 다른 경로를 지정하려면 `--output`을 사용하세요.

```powershell
python .\scripts\06_인쇄용_PDF_만들기.py 04-01 --pdf --output ".\output\pdf\04-01-print-copy.pdf"
```
