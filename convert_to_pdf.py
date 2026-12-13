# -*- coding: utf-8 -*-
"""
DDPM_Rapor.docx dosyasini PDF'e cevirir:
1) mammoth ile HTML'e donusturur (gorseller base64 olarak gomulu)
2) Windows'un kendi Edge tarayicisini headless modda kullanarak PDF basar
"""
import subprocess
import os

import mammoth

HERE = os.path.dirname(os.path.abspath(__file__))
DOCX = os.path.join(HERE, "DDPM_Rapor.docx")
HTML = os.path.join(HERE, "DDPM_Rapor.html")
PDF = os.path.join(HERE, "DDPM_Rapor.pdf")

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

with open(DOCX, "rb") as f:
    result = mammoth.convert_to_html(f)

body = result.value

css = """
<style>
@page { size: A4; margin: 2cm; }
body {
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    font-size: 12pt;
    line-height: 1.45;
    color: #111;
}
h1 {
    font-size: 16pt;
    border-bottom: 2px solid #333;
    padding-bottom: 4px;
    margin-top: 24px;
}
h2 { font-size: 13.5pt; margin-top: 18px; }
p { text-align: justify; margin: 8px 0; }
p:has(img) { text-align: center; }
p:has(img) + p { text-align: center; font-style: italic; font-size: 10.5pt; color: #444; }
img { max-width: 100%; }
table { border-collapse: collapse; }
td { border: 1px solid #999; padding: 4px 8px; }
ul { margin: 8px 0; }
li { margin: 3px 0; }
</style>
"""

html = (
    "<!DOCTYPE html><html><head><meta charset='utf-8'>"
    "<title>DDPM Raporu</title>" + css + "</head><body>"
    + body + "</body></html>"
)

with open(HTML, "w", encoding="utf-8") as f:
    f.write(html)

url = "file:///" + HTML.replace("\\", "/")
subprocess.run(
    [EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
     "--print-to-pdf=" + PDF, url],
    check=True, timeout=180,
)

size_mb = os.path.getsize(PDF) / 1024 / 1024
print("PDF yazildi:", PDF, f"({size_mb:.2f} MB)")
for msg in result.messages:
    print("UYARI:", msg)
