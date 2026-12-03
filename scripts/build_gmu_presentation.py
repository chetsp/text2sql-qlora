"""Apply GMU styling extracted from the user-provided reference PDF.
Project text, native charts/tables and diagrams stay editable; branding is a background image.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE_TYPE
from docx import Document
from docx.shared import Inches as DI,Pt as DP
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'presentation';AS=O/'assets/gmu-template'
r=Presentation(O/'text2sql-qlora-explained.pptx')
GREEN='00563F';GOLD='FFCC33';INK='151515'
color_map={'0073B9':GREEN,'153F60':GREEN,'278260':GREEN,'7356A4':'8A6200','61707C':'474747','151D25':INK,'F1F6FA':'F3F7F4','E8F2F8':'EDF5F0','F0F4F8':'F4F6F5','B8CBD9':'B8C9BF'}
def textbox(s,x,y,w,h,value,size=24,color=INK,bold=False,center=False):
 sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=tf.margin_right=0;tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(value.split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.font.name='Arial';p.font.size=Pt(size);p.font.color.rgb=RGBColor.from_string(color);p.font.bold=bold;p.space_after=Pt(6);p.alignment=PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
 return sh

def recolor(color):
 try:
  old=str(color.rgb)
  if old in color_map:color.rgb=RGBColor.from_string(color_map[old])
 except (AttributeError,TypeError):pass

def background(s,name):
 sh=s.shapes.add_picture(str(AS/f'{name}.png'),0,0,width=r.slide_width,height=r.slide_height)
 s.shapes._spTree.remove(sh._element);s.shapes._spTree.insert(2,sh._element)

titles={1:'A small model must connect English questions to database schemas',2:'Methodology: separate learning, model selection and final testing',3:'QLoRA: task adaptation with a smaller training footprint',4:'Architecture: train adapters, then generate SQL without updates',5:'Training setup: frozen base, SQL-only loss and small updates',6:'Evaluation: different SQL can return the same answer',7:'A. Held-out results: QLoRA adds 13.58 percentage points',8:'B. Adapter design: higher rank does not always help',9:'C. Data and prompts: more data helped; more structure did not',10:'D. Error analysis: better joins, but regressions remain',11:'E. SQL complexity: nested queries improve; multiple joins regress',12:'Questions? · Recorded model demonstration'}
for idx,s in enumerate(r.slides):
 if idx==0:
  for sh in list(s.shapes):s.shapes._spTree.remove(sh._element)
  background(s,'title')
  textbox(s,1.0,3.15,11.45,1.9,'Parameter-Efficient Fine-Tuning of a Small Language Model\nfor Text-to-SQL Generation with QLoRA:\nAn Empirical Study',28,'FFFFFF',True)
  textbox(s,3.45,5.55,8.8,.55,'Chetana Patel · Solo project',23,'FFFFFF')
  textbox(s,3.45,6.18,8.8,.8,'CS 747: Deep Learning\nFall 2026',19,'FFFFFF')
  continue
 # Remove the previous deck's blue top/bottom bars; add the actual reference branding.
 for sh in list(s.shapes)[:2]:s.shapes._spTree.remove(sh._element)
 for sh in s.shapes:
  if sh.has_text_frame:
   for p in sh.text_frame.paragraphs:
    recolor(p.font.color)
    for run in p.runs:recolor(run.font.color)
  if sh.has_table:
   for row in sh.table.rows:
    for cell in row.cells:
     try:recolor(cell.fill.fore_color)
     except (TypeError,AttributeError):pass
     for p in cell.text_frame.paragraphs:
      recolor(p.font.color)
      for run in p.runs:recolor(run.font.color)
  if sh.has_chart:
   for j,ser in enumerate(sh.chart.series):
    col=GREEN if j%2==0 else 'C39200'
    ser.format.line.color.rgb=RGBColor.from_string(col)
    try:ser.format.fill.solid();ser.format.fill.fore_color.rgb=RGBColor.from_string(col)
    except (TypeError,AttributeError):pass
    try:
     for point in ser.points:point.format.fill.solid();point.format.fill.fore_color.rgb=RGBColor.from_string(col)
    except (TypeError,AttributeError):pass
  try:recolor(sh.fill.fore_color)
  except (TypeError,AttributeError):pass
  try:recolor(sh.line.color)
  except (TypeError,AttributeError):pass
  if sh.has_text_frame and 'slides 14–25' in sh.text:sh.text=sh.text.replace('slides 14–25','slides 15–26')
 # Text boxes have no border; retain outlines only on the actual diagram cards.
 for sh in s.shapes:
  if sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
   sh.line.fill.background();sh.fill.background()
 # First remaining textbox is the editable title.
 title=next(sh for sh in s.shapes if sh.has_text_frame)
 old=title.text
 if idx in titles:title.text=titles[idx]
 title.left=Inches(.67);title.top=Inches(.56);title.width=Inches(12.1);title.height=Inches(.85)
 for p in title.text_frame.paragraphs:
  p.font.name='Arial';p.font.size=Pt(25 if len(title.text)<75 else 23);p.font.bold=True;p.font.color.rgb=RGBColor.from_string(INK)
 background(s,'content')
# Appendix divider matches the dark source section slide.
s=r.slides.add_slide(r.slide_layouts[6]);background(s,'appendix')
textbox(s,9.1,4.85,3.45,.7,'Appendix',30,'FFFFFF',True)
s.notes_slide.notes_text_frame.text='TECHNICAL BACKUP SECTION\nThese slides support questions after the main talk. They are hidden in the default slideshow. The PDF includes them. GMU branding was extracted from the user-provided PDF; project content remains editable.'
s._element.set('show','0')
ids=r.slides._sldIdLst;last=ids[-1];ids.remove(last);ids.insert(13,last)
# Clear old page labels and write current numbering outside the GMU corner emblem.
for i,s in enumerate(r.slides):
 if i in [0,13]:continue
 for sh in list(s.shapes):
  if sh.has_text_frame and sh.text.strip().isdigit() and sh.top>Inches(6.9):s.shapes._spTree.remove(sh._element)
 textbox(s,11.65,7.02,.65,.23,str(i+1),10,'555555')
assert len(r.slides)==26
r.core_properties.title='Text-to-SQL with QLoRA | GMU presentation';r.core_properties.author='Chetana Patel'
r.save(O/'text2sql-qlora-gmu.pptx')
d=Document();sec=d.sections[0];sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=DI(.8)
d.styles['Normal'].font.name='Arial';d.styles['Normal'].font.size=DP(11)
d.add_heading('GMU presentation: speaking notes and Q&A',0)
d.add_paragraph('Chetana Patel | 13 main slides, followed by an appendix divider and 12 technical backup slides. About 10–11 minutes for the main talk and a brief demo. Backup slides are hidden in PowerPoint and included in the full PDF.')
for i,s in enumerate(r.slides):
 title=next((sh.text for sh in s.shapes if sh.has_text_frame and sh.text.strip() and not sh.text.strip().isdigit()),'Slide')
 d.add_heading(f'Slide {i+1}: {title}',1)
 d.add_paragraph(s.notes_slide.notes_text_frame.text)
d.save(O/'text2sql-qlora-gmu-speaking-guide.docx')
print('Created GMU-style presentation: 26 slides, editable content, speaker notes and Word guide.')
