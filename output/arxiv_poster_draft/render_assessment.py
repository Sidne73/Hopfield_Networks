"""Render the publication assessment Markdown as a readable PDF.

Uses the bundled document Python (ReportLab). Does not alter manuscript data.
"""
from pathlib import Path
import re
from html import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'pdf/arxiv_poster_draft/publication_assessment.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportBody',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=7,textColor=colors.HexColor('#202a31')))
styles.add(ParagraphStyle(name='ReportTitle',fontName='Helvetica-Bold',fontSize=21,leading=25,spaceAfter=15,textColor=colors.HexColor('#14536b')))
styles.add(ParagraphStyle(name='ReportHeading',fontName='Helvetica-Bold',fontSize=13,leading=17,spaceBefore=13,spaceAfter=8,keepWithNext=True,textColor=colors.HexColor('#14536b')))
styles.add(ParagraphStyle(name='CellBody',parent=styles['ReportBody'],fontSize=8.3,leading=11,spaceAfter=0))
styles.add(ParagraphStyle(name='CellHead',parent=styles['CellBody'],fontName='Helvetica-Bold',textColor=colors.white))

def inline(text):
    tokens=[]
    def link(m):
        tokens.append(f'<link href="{escape(m.group(2),quote=True)}" color="#125f91">{escape(m.group(1))}</link>')
        return f'ZZLINK{len(tokens)-1}ZZ'
    text=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',link,text)
    text=escape(text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'`([^`]+)`',r'<font name="Courier" size="8.1">\1</font>',text)
    for i,value in enumerate(tokens):text=text.replace(f'ZZLINK{i}ZZ',value)
    return text

story=[]
lines=(HERE/'publication_assessment.md').read_text(encoding='utf-8').splitlines()
i=0
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('|'):
        table=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r'[-: ]+',x) for x in cells):table.append(cells)
            i+=1
        count=len(table[0]); available=170*mm
        ratios={2:[.28,.72],3:[.17,.36,.47],5:[.07,.21,.22,.25,.25]}[count]
        paragraphs=[[Paragraph(inline(cell),styles['CellHead'] if r==0 else styles['CellBody']) for cell in row] for r,row in enumerate(table)]
        t=Table(paragraphs,colWidths=[available*x for x in ratios],repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#14536b')),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f0f4f6'),colors.white]),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),
            ('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),
            ('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),.5,colors.white)]))
        story.extend([t,Spacer(1,9)])
        continue
    if line.startswith('# '):story.append(Paragraph(inline(line[2:]),styles['ReportTitle']))
    elif line.startswith('## '):story.append(Paragraph(inline(line[3:]),styles['ReportHeading']))
    else:story.append(Paragraph(inline(line),styles['ReportBody']))
    i+=1

def footer(canvas,doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#cad7dd'))
    canvas.line(20*mm,16*mm,190*mm,16*mm)
    canvas.setFont('Helvetica',8)
    canvas.setFillColor(colors.HexColor('#53656f'))
    canvas.drawString(20*mm,11*mm,'PUBLICATION ASSESSMENT | Two-memory poster results | September 2026')
    canvas.drawRightString(190*mm,11*mm,str(doc.page))
    canvas.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=(210*mm,297*mm),leftMargin=20*mm,rightMargin=20*mm,topMargin=19*mm,bottomMargin=23*mm,
    title='Publication assessment: the current poster results',author='Scientific assessment prepared for author review')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
