"""Generate the two-page submission PDF from the audited frozen results."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'LinkPatram_2Page_Report.pdf'
W,H=A4
INK='#20372D'; GREEN='#28563F'; MUTED='#52665A'; LINE='#D6DFD2'; PAPER='#F6F5EF'; ACC='#A55332'
c=canvas.Canvas(str(OUT),pagesize=A4)
c.setTitle('LinkPatram | Technical submission');c.setAuthor('Anand V')


def box(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)


def text(x,y,s,font='Helvetica',size=10,color=INK):
    c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,H-y,s)


def rule(y):box(42,y,W-84,.65,LINE)


def para(x,y,w,s,size=10.5,leading=15,color=INK):
    style=ParagraphStyle('body',fontName='Helvetica',fontSize=size,leading=leading,textColor=HexColor(color))
    p=Paragraph(s,style);_,h=p.wrap(w,800);p.drawOn(c,x,H-y-h);return y+h


def top(page,section):
    box(0,0,W,H,PAPER);text(42,34,'LINKPATRAM  /  BHARATGEN PATRAM INNOVISION',size=8,color=GREEN)
    text(415,34,'TRACK 02  /  READ & RETRIEVE',size=7,color=MUTED);rule(45)
    rule(797);text(42,813,'Anand V  ·  Technical submission',size=8,color=MUTED)
    text(497,813,f'{section}  /  {page}',size=8,color=MUTED)


def heading(y,num,title):
    text(42,y,num,size=9,color=ACC);text(69,y,title,'Times-Roman',19,GREEN)


def table(y,headers,rows,widths):
    x=42;box(x,y,sum(widths),25,GREEN)
    for label,w in zip(headers,widths):text(x+7,y+16,label,size=8,color='#FFFFFF');x+=w
    y+=25
    for i,row in enumerate(rows):
        if i%2==0:box(42,y,sum(widths),25,'#E9EDE3')
        x=42
        for label,w in zip(row,widths):text(x+7,y+16,label,size=9,color=INK);x+=w
        y+=25
    return y


top(1,'METHOD')
text(42,93,'LinkPatram','Times-Roman',42,GREEN)
text(43,118,'Reference-aware document retrieval for Bharat','Times-Italic',19,INK)
para(43,137,495,'A research prototype for finding and answering questions across long public documents, including Tamil questions over English PDFs.',12,17,MUTED)
rule(185)
heading(213,'01','The problem')
para(43,225,505,'A policy paragraph may point to an annexure dozens of pages later. Retrieving two independently ranked pages can omit the table that contains the answer. LinkPatram follows explicit references and lets the reader inspect the original pages supporting a response.')
heading(305,'02','How the system works')
box(42,321,511,84,'#E5EBE0')
for x,title,sub in [(53,'01  Read','Patram page images'),(179,'02  Link','Reference graph'),(304,'03  Retrieve','BM25 + Param2'),(432,'04  Answer','Patram + citations')]:
    text(x,348,title,'Helvetica-Bold',11,GREEN);text(x,365,sub,size=8,color=MUTED)
for x in (163,288,414):text(x,348,'›','Helvetica',15,ACC)
para(43,414,500,'The index stores page text and document links. Hybrid ranking combines lexical and semantic retrieval. A graph step can replace the second result with a resolved reference. Patram reads the selected page images and returns 1-based image citations. The application validates their range.',10.5,15)
heading(502,'03','Evidence from BharatCrossRef-v2')
para(43,514,500,'60 English and Tamil questions across 9 public PDFs. Of these, 52 are answerable. All methods receive at most two evidence pages. Complete evidence requires every labelled page.',10.5,15)
text(43,567,'ALL EVIDENCE@2',size=8,color=GREEN)
text(426,567,'EXACT MATCH',size=8,color=MUTED)
for i,(label,value,em) in enumerate([
        ('BM25',36.5,32.7),('Hybrid baseline',57.7,59.6),
        ('Hybrid + graph',63.5,63.5),('Adaptive + graph',69.2,61.5)]):
    y=582+i*27
    text(43,y+12,label,size=9,color=INK)
    box(165,y+3,217,12,'#E0E5DA')
    box(165,y+3,217*value/100,12,GREEN if i>=2 else '#718878')
    text(165+217*value/100+5,y+12,f'{value:.1f}%',size=8,color=INK)
    text(442,y+12,f'{em:.1f}%',size=9,color=INK)
text(165,698,'Bar scale  0–100%',size=7,color=MUTED)
para(43,706,500,'For 16 cross-reference queries, adaptive retrieval found all evidence in 14 cases, compared with 8 for the hybrid baseline. Tamil AllEvidence@2 reached 19/26 with adaptive retrieval.',10,14,MUTED)
c.showPage()
top(2,'RESULTS')
heading(82,'04','Independent document test')
para(43,96,500,'Two ISRO brochures, 20 pages and 14 English questions. Twelve questions are answerable. The image-only condition uses 120 dpi rasterizations of digital originals. These are synthetic stress tests.',10.5,15)
table(153,['Reader / condition','All evidence@2','Answer EM'],[
    ['PyMuPDF / raster','3/12 (25.0%)','Not evaluated'],['Tesseract / raster','12/12 (100%)','Not evaluated'],
    ['Patram / raster, hybrid + graph','12/12 (100%)','11/12 (91.7%)']], [235,145,131])
para(43,263,500,'Patram and Tesseract tie on retrieval in this small test. Only Patram was used for visual answering. Hybrid + graph had abstention F1 of 1.000 on two unanswerable controls. The full run took 1,107.5 seconds on Kaggle T4 × 2.',10.5,15)
heading(343,'05','Failures and limits')
y=para(43,357,500,'<b>Arithmetic.</b> ISRO-12 required adding 1,480.7 kg and 3,895 kg. The model returned 4,835.7 kg instead of 5,375.7 kg, despite retrieving both pages. A checked addition prototype is implemented; a fresh GPU result is pending.',10.5,15)
y=para(43,y+10,500,'<b>Generalization.</b> The ISRO set has no explicit reference jumps. It cannot establish a graph benefit. The BharatCrossRef development and test splits share six pages. Its paired 95% bootstrap interval for the hybrid graph gain in complete evidence is 0.000 to 0.135.',10.5,15)
para(43,y+10,500,'<b>Public benchmark.</b> On two MMLongBench-Doc documents, strict answer exact match was 0/11. Entity formatting, chart reading and a question requiring five pages contributed to failures. Citation format validity does not establish factual correctness.',10.5,15)
heading(534,'06','Reproduce and inspect')
para(43,548,500,'The repository includes saved predictions, source hashes, model revisions, evaluation scripts and the local Evidence Studio. The studio replays recorded answers. Its upload view performs CPU text analysis. GPU inference is available through the Kaggle notebook.',10.5,15)
box(42,605,511,70,'#E5EBE0')
text(54,624,'ONE-COMMAND CHECK',size=8,color=GREEN)
text(54,641,'python run_evaluation.py',font='Courier',size=10,color=INK)
text(54,657,'Archived predictions and metrics are checked locally.',font='Helvetica',size=9,color=INK)
para(43,682,500,'<b>Code and evaluation</b>  <link href="https://github.com/ANAND060218/LinkPatram" color="#28563F">github.com/ANAND060218/LinkPatram</link><br/><b>Live Evidence Studio</b>  <link href="https://linkpatram.onrender.com" color="#28563F">linkpatram.onrender.com</link>  (backup: <link href="https://anand060218.github.io/LinkPatram/" color="#28563F">anand060218.github.io/LinkPatram</link>)<br/><b>Demo video (YouTube)</b>  <link href="https://youtu.be/Ns7fOR4rD6A" color="#28563F">youtu.be/Ns7fOR4rD6A</link><br/><b>Models</b>  BharatGen Patram 1.5–7B and Param2-Embedding-1.4B<br/><b>Sources</b>  Union Budget, RBI, PM-KISAN, ISRO and MMLongBench-Doc. Details in repository.',9.5,14,MUTED)
c.showPage();c.save()
print(OUT)
