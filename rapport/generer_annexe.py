"""Produit une annexe PDF contenant l'intégralité des scripts Python du projet."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/'rapport'/'Annexe_code_source.pdf'
PATHS=['game.py','ai.py','benchmark.py','experiences_positions.py','main.py','rejouer.py',
       'generer_figures.py','tests/test_othello.py']
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
pdfmetrics.registerFont(TTFont('CodeMono',FONT))
w,h=A4
c=canvas.Canvas(str(DEST),pagesize=A4)
page=0

def header(name):
    global page
    page += 1
    c.setFont('Helvetica-Bold',11)
    c.drawString(35,h-36,'ANNEXE — CODE SOURCE INTÉGRAL')
    c.setFont('Helvetica',8)
    c.drawRightString(w-35,h-35,f'{name}')
    c.line(35,h-45,w-35,h-45)
    c.line(35,39,w-35,39)
    c.drawRightString(w-35,25,f'Page {page}')

for name in PATHS:
    path=ROOT/name
    lines=path.read_text(encoding='utf-8').splitlines()
    y=0
    current=0
    for idx,line in enumerate(lines,1):
        # Visual line numbers are reset per file; long lines are visually wrapped.
        if y == 0 or y < 60:
            if y: c.showPage()
            header(name)
            y=h-66
        prefix=f'{idx:4}  '
        maxchars=121
        chunks=[line[i:i+maxchars] for i in range(0,len(line),maxchars)] or ['']
        for j,chunk in enumerate(chunks):
            if y < 60:
                c.showPage();header(name);y=h-66
            c.setFont('CodeMono',6.85)
            c.drawString(36,y, (prefix if j==0 else '      ')+chunk)
            y-=9.25
    c.showPage()

c.save()
print('Code intégral:',DEST,'pages',page)
