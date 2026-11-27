from pathlib import Path
import re, json, html, textwrap
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Preformatted
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from PIL import Image as PILImage, ImageOps, ImageDraw
from pypdf import PdfReader
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).parent
OUT=ROOT/'output/pdf/Generative_AI_WhatsApp_Demo_Project_Report_2026_27.pdf'
OUT.parent.mkdir(parents=True,exist_ok=True)
W,H=A4
M=49
CW=W-2*M
NAVY=colors.HexColor('#182F43'); TEAL=colors.HexColor('#176F66')
MUTED=colors.HexColor('#526371'); PALE=colors.HexColor('#F0F5F5')
LINE=colors.HexColor('#CDD7DB'); INK=colors.HexColor('#20272D')
styles={
 'body':ParagraphStyle('body',fontName='Times-Roman',fontSize=12.1,leading=17.2,textColor=INK,alignment=TA_JUSTIFY,spaceAfter=11),
 'small':ParagraphStyle('small',fontName='Helvetica',fontSize=8.8,leading=12.1,textColor=MUTED,spaceAfter=7),
 'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=9.0,leading=12.1,textColor=INK),
 'headcell':ParagraphStyle('headcell',fontName='Helvetica-Bold',fontSize=8.8,leading=12,textColor=colors.white),
 'sub':ParagraphStyle('sub',fontName='Helvetica-Bold',fontSize=11.5,leading=15.5,textColor=TEAL,spaceAfter=7),
 'caption':ParagraphStyle('caption',fontName='Helvetica',fontSize=8.5,leading=11.5,textColor=MUTED,alignment=TA_CENTER,spaceAfter=9),
 'code':ParagraphStyle('code',fontName='Courier',fontSize=8.7,leading=12.5,textColor=NAVY),
 'center':ParagraphStyle('center',fontName='Times-Roman',fontSize=12,leading=17,alignment=TA_CENTER,textColor=INK),
}

def esc(s): return html.escape(str(s),quote=False)
def clean(s):
 return str(s).replace('\u2019',"'").replace('\u2018',"'").replace('\u2013','-').replace('\u2014','-').replace('\u2011','-').replace('\u2026','...').replace('\u00a0',' ')

class Report:
 def __init__(self):
  self.c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
  self.c.setTitle('Generative AI - WhatsApp Business Automation - Local Demo')
  self.c.setAuthor('Mohammed Shehriyaar F; Mohammed Alishan; Mohammed Muteeb Ahmed')
  self.c.setSubject('Generative AI Open Ended Experiment Report, VVCE, 2026-27')
  self.n=0; self.y=0; self.logs=[]; self.toc=[]
 def page(self,chapter,title,section=None):
  if self.n:
   self.logs.append({'page':self.n,'bottom':round(self.y,1)})
   self.c.showPage()
  self.n+=1
  c=self.c
  c.setStrokeColor(LINE); c.setLineWidth(.6)
  c.line(M,H-39,W-M,H-39)
  c.setFont('Helvetica-Bold',8); c.setFillColor(NAVY)
  c.drawString(M,H-29,'GENERATIVE AI | OPEN ENDED EXPERIMENT')
  c.setFont('Helvetica',8); c.setFillColor(MUTED)
  c.drawRightString(W-M,H-29,'DEMO MODE | 2026-27')
  c.line(M,40,W-M,40)
  c.setFont('Helvetica',7.5)
  c.drawString(M,28,'Department of ISE | VVCE, Mysuru')
  c.drawRightString(W-M,28,f'{self.n:02d}')
  self.y=H-62
  c.setFillColor(TEAL); c.setFont('Helvetica-Bold',9)
  c.drawString(M,self.y,chapter.upper()); self.y-=29
  c.setFillColor(NAVY); c.setFont('Times-Bold',23)
  c.drawString(M,self.y,clean(title)); self.y-=25
  if section:self.toc.append((section,self.n))
  c.bookmarkPage('p'+str(self.n))
  return self
 def flow(self,f,space=9):
  w,h=f.wrap(CW, self.y-53)
  if self.y-h<54: raise RuntimeError(f'Overflow on page {self.n}: {self.y-h:.1f}; {str(f)[:100]}')
  f.drawOn(self.c,M,self.y-h);self.y-=h+space
 def p(self,t,kind='body'):self.flow(Paragraph(clean(t),styles[kind]),0 if self.n==4 else 3.5)
 def sub(self,t):self.flow(Paragraph(clean(t),styles['sub']),0 if self.n==4 else 3.5)
 def note(self,label,text):
  self.table([[f'<b>{label}</b><br/>{text}']],[CW],head=False,bg=True)
 def table(self,rows,widths=None,head=True,bg=False,font=9,pad=None):
  if pad is None:pad={3:14,5:14,6:10,7:12,8:15,9:10,11:11,12:15,13:8,14:12,15:11,16:15,17:14,18:11,19:10,20:13,21:14,22:12,24:10,26:11,29:10}.get(self.n,7)
  widths=widths or [CW/len(rows[0])]*len(rows[0])
  cells=[]
  for i,row in enumerate(rows):
   st=styles['headcell'] if head and i==0 else styles['cell']
   if font!=9 and not(head and i==0):st=ParagraphStyle('tiny',parent=st,fontSize=font,leading=font+2.5)
   cells.append([Paragraph(clean(str(t)),st) for t in row])
  t=Table(cells,colWidths=widths,hAlign='LEFT')
  commands=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad),('LINEBELOW',(0,0),(-1,-1),.35,LINE)]
  if head:commands += [('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE])]
  if bg:commands += [('BACKGROUND',(0,0),(-1,-1),PALE),('BOX',(0,0),(-1,-1),.6,LINE)]
  t.setStyle(TableStyle(commands));self.flow(t,11)
 def code(self,s,caption):
  lines=clean(textwrap.dedent(s).strip()).splitlines()
  if any(len(x)>92 for x in lines):raise RuntimeError('Code line too long')
  p=Preformatted('\n'.join(lines),styles['code'])
  t=Table([[p]],colWidths=[CW]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('BOX',(0,0),(-1,-1),.6,LINE),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),12),('BOTTOMPADDING',(0,0),(-1,-1),12)]))
  self.flow(t,6);self.p(caption,'caption')
 def image(self,path,width=None,maxh=420):
  im=PILImage.open(path);w,h=im.size;scale=min((width or CW)/w,maxh/h)
  obj=Image(str(path),width=w*scale,height=h*scale)
  aw,ah=obj.wrap(CW,maxh)
  if self.y-ah<54:raise RuntimeError(f'Image overflow {self.n}')
  obj.drawOn(self.c,M+(CW-aw)/2,self.y-ah);self.y-=ah+8
 def diagram(self,rows,caption):
  # Architecture/state diagrams: readable vector text, no fabricated interface images.
  for i,row in enumerate(rows):
   count=len(row);gap=12;bw=(CW-gap*(count-1))/count
   ps=[Paragraph(clean('<b>'+label+'</b><br/>'+desc),styles['cell']) for label,desc in row]
   bh=max(p.wrap(bw-20,100)[1] for p in ps)+22
   if self.y-bh<54:raise RuntimeError('Diagram overflow')
   for j,p in enumerate(ps):
    x=M+j*(bw+gap);self.c.setFillColor(PALE);self.c.setStrokeColor(LINE);self.c.roundRect(x,self.y-bh,bw,bh,7,fill=1,stroke=1)
    ph=p.wrap(bw-20,bh)[1];p.drawOn(self.c,x+10,self.y-(bh+ph)/2)
   self.y-=bh
   if i<len(rows)-1:
    self.c.setStrokeColor(TEAL);self.c.setLineWidth(1)
    mid=M+CW/2;self.c.line(mid,self.y-3,mid,self.y-15)
    self.c.line(mid-3,self.y-12,mid,self.y-15);self.c.line(mid+3,self.y-12,mid,self.y-15)
    self.y-=21
  self.y-=8;self.p(caption,'caption')
 def bars(self,labels,values,caption,unit='',maxval=None):
  maxval=maxval or max(values);labelw=145;plotw=CW-labelw-55
  for label,val in zip(labels,values):
   self.y-=26
   c=self.c;c.setFillColor(INK);c.setFont('Helvetica',9);c.drawString(M,self.y+3,clean(label))
   c.setFillColor(PALE);c.roundRect(M+labelw,self.y,plotw,14,3,fill=1,stroke=0)
   c.setFillColor(TEAL);c.roundRect(M+labelw,self.y,plotw*val/maxval,14,3,fill=1,stroke=0)
   c.setFont('Helvetica-Bold',9);c.drawString(M+labelw+plotw+10,self.y+3,str(val)+unit)
  self.y-=16;self.p(caption,'caption')
 def done(self):
  self.logs.append({'page':self.n,'bottom':round(self.y,1)})
  self.c.save();(WORK/'layout-log.json').write_text(json.dumps(self.logs,indent=2))

r=Report()

# 01 - Title page. Institutional identity is taken from the supplied reference.
r.page('','',None)
c=r.c
c.setFillColor(colors.white);c.rect(M-1,H-123,CW+2,37,fill=1,stroke=0)
c.setStrokeColor(NAVY);c.setLineWidth(1);c.rect(34,54,W-68,H-108,fill=0)
def ct(y,t,font='Times-Roman',size=12,color=INK):
 c.setFont(font,size);c.setFillColor(color);c.drawCentredString(W/2,y,clean(t))
ct(H-84,'VIDYAVARDHAKA COLLEGE OF ENGINEERING','Times-Bold',17,NAVY)
ct(H-103,'Autonomous Institute, Affiliated to','Times-Roman',10)
ct(H-118,'Visvesvaraya Technological University, Belagavi','Times-Roman',10)
logo=WORK/'college-logo-0.jp2'
if logo.exists():
 im=PILImage.open(logo).convert('RGB');im.save(WORK/'college-logo.png')
 c.drawImage(str(WORK/'college-logo.png'),W/2-44,H-221,width=88,height=88,preserveAspectRatio=True,anchor='c',mask='auto')
ct(H-245,'OPEN ENDED EXPERIMENT REPORT','Times-Bold',13)
ct(H-266,'GENERATIVE AI','Times-Bold',17,TEAL)
ct(H-296,'AI-Powered WhatsApp','Times-Bold',23,NAVY)
ct(H-324,'Business Automation','Times-Bold',23,NAVY)
ct(H-347,'Titan Watches - Local Demonstration','Times-Italic',13)
ct(H-374,'Submitted in partial fulfillment of the requirements for','Times-Roman',10.5)
ct(H-392,'Bachelor of Engineering','Times-Bold',12)
ct(H-410,'in Information Science and Engineering','Times-Bold',12)
ct(H-441,'Submitted by','Times-Bold',11)
names=[('MOHAMMED SHEHRIYAAR F','4VV24IS414'),('MOHAMMED ALISHAN','4VV24IS413'),('MOHAMMED MUTEEB AHMED','4VV23IS123')]
for i,(name,usn) in enumerate(names):
 y=H-465-i*23;c.setFont('Times-Bold',11);c.setFillColor(INK);c.drawString(76,y,name);c.drawRightString(W-76,y,usn)
ct(H-553,'Under the guidance of','Times-Roman',11)
ct(H-575,'Prof. R Kasturi Rangan','Times-Bold',14,NAVY)
ct(H-596,'Faculty Guide, VVCE, Mysuru','Times-Roman',11)
ct(H-638,'DEPARTMENT OF INFORMATION SCIENCE','Times-Bold',12)
ct(H-657,'AND ENGINEERING','Times-Bold',12)
ct(H-681,'MYSURU - 570002','Times-Roman',11)
ct(H-707,'Academic Year 2026-27','Times-Bold',12,TEAL)
r.y=75

# 02
r.page('Preliminary pages','Project evaluation and particulars')
r.p('This report presents an Open Ended Experiment in <b>Generative AI</b>. The evaluation record identifies the submitted work and its evidence. Assessment marks and institutional approval are reserved for the faculty evaluator.')
r.table([['Particular','Recorded detail'],['Course','Generative AI'],['Project','AI-Powered WhatsApp Business Automation'],['Implementation scope','Local demonstration using a fictional Titan Watches catalog'],['Faculty guide','Prof. R Kasturi Rangan'],['Academic year','2026-27'],['Department','Information Science and Engineering, VVCE, Mysuru']],[120,CW-120])
r.sub('Student team')
r.table([['Student name','USN']]+[[a.title(),b] for a,b in names],[CW-125,125])
r.sub('Assessment record')
r.table([['Assessment component','Maximum','Status'],['Implementation / demonstration','5','Faculty assessment pending'],['Report / viva voce','5','Faculty assessment pending'],['Total','10','Not yet awarded']],[CW-190,65,125])
r.p('The two five-mark components retain the supplied report template. They do not assert a newly verified course regulation. No marks, signature, evaluation date or institutional approval have been fabricated.','small')
r.note('Submission scope','Only the local WhatsApp demonstration is documented. Private Instagram workflows, administrator addresses, credentials and real customer records are excluded.')

# 03
r.page('Preliminary pages','Abstract')
r.p('Small businesses receive product questions, address details and order requests through conversational channels, while their product information often changes separately. This project demonstrates a Generative AI assistant connected to a live, editable watch catalog and a deterministic checkout workflow. The objective is to explain products in natural language while keeping business facts, customer consent and order acceptance under explicit software control.')
r.p('The local demonstration uses React interfaces, a Node.js service and SQLite persistence. Fifty fictional luxury-inspired watches are organized into five editable categories. English requests are routed to a supervised SmallThinker-21B-A3B-Instruct quantized model running through llama.cpp. Hindi, Hinglish and other detected non-Latin requests use administrator-managed API providers. Keyword-ranked retrieval supplies selected current product details, a complete product index and recent conversation context to the generator. This is integration of a pretrained model; no model is trained from scratch.')
r.p('Customers may ask about a watch before selecting it in the catalog. Checkout collects a structured address, optionally attaches a customer-confirmed location pin, and prepares a WhatsApp message containing an opaque checkout reference. An order is created only when that reference is received from the matching customer number and the server revalidates current prices and availability. Generated text cannot mark an order confirmed or paid.')
r.p('During report preparation, all 25 automated demo tests passed and the client build completed. The tests isolate external AI and messaging services with controlled substitutes; they establish application behavior rather than universal language accuracy or live delivery reliability. Available archived screenshots document the shared connection interface. Fresh catalog and checkout captures remain pending browser access. The report states these limits explicitly.')
r.table([['Implementation indicator','Verified scope'],['Catalog seed','50 fictional watches; 5 categories; 49 available'],['Automated validation','25 passed; 0 failed'],['Persistence','Local SQLite with JSON application payloads'],['Order acceptance','Matching-phone confirmation, transactional and repeat-safe']],[160,CW-160])
r.p('<b>Keywords:</b> Generative AI; grounded generation; multilingual routing; mixture of experts; WhatsApp automation; SQLite; structured checkout; location consent.','small')

# 04
r.page('Preliminary pages','Contents and figure guide')
contents=[['Section','Pages'],['1. Introduction','5-6'],['2. Existing system and Generative AI basis','7-8'],['3. System analysis and design','9-12'],['4. System development','13-17'],['5. Testing and validation','18-19'],['6. Results and discussion','20-21'],['7. Code snippets','22-23'],['8. Application snapshots','24-25'],['Conclusion and future enhancements','26'],['Bibliography','27'],['Appendix A: complete catalog fixture','28'],['Appendix B: demonstration protocol','29']]
r.table(contents,[CW-75,75])
r.sub('Figures and evidence')
r.table([['Figure','Description','Page'],['1.1','Customer journey and approval boundary','6'],['3.1','Logical application architecture','10'],['3.2','Storage relationships','11'],['3.3','Checkout state transitions','12'],['4.1','Model setup and generation lifecycle','15'],['6.1','Catalog category counts','20'],['6.2','Quantized weight size and laptop resources','21'],['8.1','Archived desktop connection interface','24'],['8.2','Archived mobile connection interface','25']],[55,CW-100,45],font=8.5)
r.p('<b>Reading guide.</b> Chapters 1-4 explain the implemented system. Chapters 5-6 distinguish measured checks, fixture statistics and open limitations. Chapter 7 gives code-based evidence. Chapter 8 identifies screenshot provenance. Appendices provide the complete synthetic catalog and a repeatable classroom demonstration sequence.','small')

# 05
r.page('Chapter 1 | Introduction','Background and objectives')
r.sub('1.1 Context and problem statement')
r.p('A customer asking which watch suits daily use expects a relevant answer, a current price and a simple way to complete the request. In a manual workflow, the operator searches product details, repeats policy information and transcribes addresses from chat. Incomplete messages and changed prices can produce inconsistent promises or duplicate orders.')
r.p('A language model can make the conversation more natural, but fluent text is not sufficient evidence that a product exists, a price is current or an order is authorized. The project therefore joins probabilistic language generation to catalog retrieval, validation rules, persistent queues and an explicit confirmation boundary. The model explains; the application validates and records.')
r.sub('1.2 Aim')
r.p('Develop a demonstrable, mobile-oriented WhatsApp business application that answers product questions using current business facts, collects checkout details clearly and accepts an order through a verified inbound confirmation message.')
r.table([['Objective','Implemented mechanism'],['Relevant explanations','Current product index, selected detailed facts, business policies and recent turns'],['Multilingual assistance','English local inference; Hindi / Hinglish and detected other scripts through shared APIs'],['Reliable order state','Server pricing, request deduplication, matching-phone confirmation and transactions'],['Simple delivery details','Two main form groups, plain labels, optional extras and optional confirmed pin'],['Operator control','Pause, approval drafts, takeover, queues, status and event records'],['Reproducible demonstration','Local SQLite, editable fixture, automated tests and isolated demo runtime']],[125,CW-125])
r.sub('1.3 Academic relevance')
r.p('The experiment applies prompt design, context selection, model serving, language routing and evaluation to a practical business task. Its central lesson is that Generative AI quality depends on the surrounding data and control flow, not parameter count alone. No new training dataset, fine-tuned checkpoint or validated accuracy percentage is claimed.')

# 06
r.page('Chapter 1 | Introduction','Scope and customer journey')
r.p('Titan Watches is the demonstration business. Its names, specifications, prices and artwork are illustrative fixtures supplied by the project; the application is not an official Titan sales system. Product categories and catalog publication are editable, so the fixture can demonstrate the same operations available in the shared business interface.')
r.diagram([
 [('1. Ask about a watch','Customer starts a WhatsApp inquiry; current catalog facts enter the AI context.')],
 [('2. Choose in the catalog','Browse categories, inspect products and add desired quantities to the bag.')],
 [('3. Review delivery details','Enter name, number and address; optionally confirm a location pin.')],
 [('4. Return to WhatsApp','The catalog prepares a reference message. The customer must tap Send.')],
 [('5. Accept on the server','Match sender, expiry and current prices before creating one local order.')]
], 'Figure 1.1. Customer journey. Only the final verified inbound message accepts the order.')
r.table([['Inside this report','Outside the demonstrated claim'],['Local business workspace, catalog and checkout','Private Instagram automation and production tenant management'],['Pretrained inference and provider integration','Training a new 21B model or guaranteeing error-free answers'],['Order acceptance with pending payment','Real payment capture, shipping or postal-address verification']],[CW/2,CW/2])
r.p('Local storage does not make every feature offline. WhatsApp communication and API-based generation require internet access. A localhost catalog link can be opened on the demonstration PC; another phone cannot reach that PC through its own localhost address. A public HTTPS origin is required for wider customer access.','small')

# 07
r.page('Chapter 2 | Existing system','Limitations and proposed solution')
r.p('The baseline considered here is a typical manual or fixed-reply business workflow. This is a design comparison, not a surveyed sample of businesses. Static answers may handle greetings but cannot reliably explain changing specifications or reconcile an address, a selected product and a final confirmation.')
r.table([['Concern','Manual / fixed-reply workflow','Implemented demonstration'],['Product knowledge','Operator remembers details or uses copied replies.','Current catalog facts are injected into each relevant prompt.'],['Language variation','Separate reply templates become difficult to maintain.','A routing layer selects local or administrator-managed generation.'],['Prices and availability','Quoted text may become outdated.','Checkout and confirmation reprice against current stored data.'],['Address collection','Details arrive in several unrelated messages.','A structured form stores mandatory fields and optional map coordinates.'],['Confirmation','A message such as "okay" may be interpreted inconsistently.','An exact checkout reference and matching sender are required.'],['Reliability','Retries can create repeated replies or orders.','Transport deduplication, persistent jobs and repeat-safe confirmation.'],['Human control','Escalation happens outside the system.','Pause, approval and takeover are explicit workspace controls.']],[73,202,CW-275],font=8.7)
r.sub('2.1 Why generative assistance is useful')
r.p('Customers can ask comparisons, describe occasions or use informal language rather than navigating a fixed decision tree. The assistant can explain supplied facts conversationally and ask a clarifying question when essential details are absent. It should not infer movement, materials or warranty merely from an attractive product name.')
r.sub('2.2 Proposed operating principle')
r.p('Combine natural-language assistance with explicit forms and narrow state transitions. Keep the catalog editable, preserve conversation history, make connection failures visible and allow an operator to intervene. This reduces ambiguity while retaining a conversational experience. It does not eliminate the need for review or external-service monitoring.')

# 08
r.page('Chapter 2 | Generative AI basis','Model, grounding and routing')
r.sub('2.3 Language generation')
r.p('A pretrained language model generates a continuation from the context it is given. The project supplies role instructions, business policies, product facts and recent turns as a structured conversation. Modern transformer language models provide the technical background [1]; this application consumes a pretrained model rather than implementing or training that architecture.')
r.sub('2.4 Mixture-of-experts model choice')
r.p('The configured local checkpoint is SmallThinker-21B-A3B-Instruct in Q4_0 GGUF form. Its published model family uses a mixture-of-experts design [2,3]. Approximately 3B active parameters per token does not mean that the complete 21B model occupies only 3B parameters of storage. The project downloads roughly 12.23 GB of quantized weights and serves them with llama.cpp [4]. The demo uses native partial GPU offload, CPU resources and memory mapping; it does not implement the research engine\'s specialist low-memory execution path.')
r.sub('2.5 Grounding with live catalog information')
r.p('The retrieval component uses deterministic keyword scoring. It selects four products for detailed context and includes an index of all 50 names, categories and prices. This is a retrieval-grounded prompt, not a vector database or a semantic-embedding search implementation. Retrieval-augmented generation provides useful research context [5], but the present implementation uses a simpler ranking method that can miss paraphrases.')
r.sub('2.6 Routing, context and evaluation')
r.p('A lightweight heuristic sends English to local inference and recognized Hindi, Hinglish or non-Latin text to shared API providers. Recent customer turns help route short acknowledgements. This decision can be wrong for names, mixed languages or unusual transliteration. Prompt constraints and automated workflow tests improve control but cannot prove factual accuracy across all conversations.')
r.table([['Term','Meaning in this project'],['Prompt engineering','Role, factual boundaries, response length and checkout restrictions'],['Inference','Generating replies from existing model weights'],['Grounding','Supplying relevant live records instead of relying only on model memory'],['Evaluation','Workflow tests plus future human review of answer quality']],[120,CW-120])

# 09
r.page('Chapter 3 | Analysis and design','Requirements and constraints')
r.table([['ID','Functional requirement','Evidence in the implementation'],['FR1','Edit and publish a business catalog.','Shared catalog/dashboard; local products and settings.'],['FR2','Answer product inquiries with live facts.','Prompt builders consume current catalog and profile.'],['FR3','Manage automation and human intervention.','Rules, delays, approvals, pause and takeover.'],['FR4','Collect address and explicit consent.','Validated checkout contract; optional confirmed coordinates.'],['FR5','Accept an order from the correct sender.','Exact reference parser and transaction-based confirmation.'],['FR6','Expose operational state clearly.','Provider status, queue state, logs and usage records.'],['FR7','Persist work across restarts.','SQLite records and processing-job recovery.']],[38,193,CW-231],font=8.7)
r.sub('3.1 Non-functional requirements')
r.p('The interface prioritizes narrow screens, clear labels and readable inputs. The service must reject malformed requests, protect workspace data, withhold provider keys and preserve failed work for review. Responsiveness includes truthful loading indicators: a slow model should be shown as busy rather than replaced with a misleading instant response.')
r.sub('3.2 Software and hardware')
r.table([['Layer','Used by the demo'],['Client','React 19.2.6, TypeScript 5.9.3, shared business components and CSS'],['Build / service','Vite 8.3.5; Node.js with node:sqlite DatabaseSync support'],['Persistence / validation','SQLite, JSON payloads, Zod 3.25.76 shared contracts'],['Model serving','Native Windows llama.cpp b12032 CUDA 12.4 runtime'],['Target laptop','Intel Core i7, 11th generation; 16 GB RAM; RTX 3050 with 4 GB VRAM']],[105,CW-105],font=8.7)
r.p('These hardware values are the user-supplied deployment target, not a new benchmark measurement. Sufficient local storage and download bandwidth are required for the model and runtime. The demo is a web application; separate mobile application packaging is outside this report\'s evidence.','small')

# 10
r.page('Chapter 3 | Analysis and design','Logical system architecture')
r.diagram([
 [('Customer interface','Public catalog, product inquiry, bag, address form and review.'),('Local operator interface','Business dashboard, automation, connection, queue and approval controls.')],
 [('Node.js demo service','Local session checks, input validation, catalog API, checkout API and background processing.')],
 [('AI orchestration','Language route, live context, generation, failure handling and usage.'),('Messaging and order worker','Linked WhatsApp transport, replay deduplication and verified confirmation.')],
 [('English model','Supervised llama.cpp on loopback.'),('Shared providers','Server-side API keys; Hindi / Hinglish route.'),('SQLite','Catalog, settings, threads, jobs, checkouts, orders and events.')]
], 'Figure 3.1. Logical architecture. Arrows show request/control progression, not every network call.')
r.sub('3.3 Separation of responsibilities')
r.p('React renders business and customer views. The service decides which APIs are public and which require a local operator session. AI orchestration selects relevant facts and a generation route; messaging workers control delivery and conversation ordering. The data layer prices items and accepts orders within a transaction. No browser component or generated sentence is authoritative for final order state.')
r.sub('3.4 External trust boundaries')
r.p('The local model receives prompt data through a private loopback service. Shared AI providers receive the relevant context needed for their route and may process it remotely. WhatsApp transports messages outside the local machine. Optional map tiles are loaded from an external map service after the user chooses to open the map. Credentials remain on the server, but data flow to these services must still be considered.')
r.note('Demo boundary','The demo is one local business, not evidence of production multi-tenant isolation. It reuses actual business components while keeping its own database and model runtime outside the production application.')
r.p('This architecture lets the presenter inspect a failed generation, review a draft and retry controlled work without granting the model direct authority over checkout records. The operator remains responsible for external-service readiness and unresolved business questions.','small')

# 11
r.page('Chapter 3 | Analysis and design','Data model and relationships')
r.p('The application uses relational SQLite tables with explicit keys and JSON text payloads [6,7]. This combines structured lookup and lifecycle fields with flexible business records. Persistence supplies the reliable catalog, conversation and order state needed by the Generative AI workflow.')
r.table([['Table','Key / explicit fields','Purpose'],['products; settings','Product ID; settings ID','Editable catalog, profile and automation configuration.'],['threads; customers','Thread ID; customer phone','Conversation history and customer records.'],['jobs','ID, thread_id, status, attempts, available_at','Persisted generation/delivery work and retry state.'],['checkouts','Reference, unique request_key, status, order_id','Pending quote and link to the accepted order.'],['orders','Order ID','Accepted item snapshot, customer and delivery details.'],['events; ai_usage','Event ID; provider, time, latency, tokens','Operational history and generation usage.'],['rule_usage; local_sessions','Unique job ID; token hash and expiry','Rule limits and local operator authentication.']],[100,176,CW-276],font=8.5)
r.diagram([
 [('Customer / thread','Phone identity and conversation context.')],
 [('Queued job','Thread ID associates work with its conversation.'),('Pending checkout','Unique request key and opaque checkout reference.')],
 [('Generated or reviewed reply','Delivered through the messaging worker.'),('Accepted order','Checkout order_id points to the created order.')]
], 'Figure 3.2. Application relationships. Lines are logical; not all are SQL foreign-key constraints.')
r.p('WAL mode and a busy timeout support concurrent local work. Confirmation uses an immediate transaction. On restart, unfinished jobs without a reply return to pending; ambiguous delivery states are held for review to avoid sending the same reply again automatically. A database backup and local-device protections remain necessary.','small')

# 12
r.page('Chapter 3 | Analysis and design','Order state and consistency')
r.diagram([
 [('BROWSING','Customer explores current products and asks questions.')],
 [('PENDING_CHAT','Validated bag and address are stored with a 24-hour reference.')],
 [('RECEIVED CONFIRMATION','Exact reference arrives through WhatsApp from the matching number.')],
 [('REVALIDATE','Check expiry, publication, current item price and stock inside a transaction.')],
 [('CONFIRMED','One order is created. Payment stays pending; address stays unverified.')]
], 'Figure 3.3. Successful checkout progression. Browser review alone stops at PENDING_CHAT.')
r.table([['Condition','Server behavior'],['Repeated browser request, same key and payload','Return the existing pending checkout result.'],['Same request key, changed payload','Reject and require a new checkout request.'],['Wrong phone, expired reference or stale price','Reject acceptance and direct the customer to correct or renew checkout.'],['Repeated valid confirmation','Return the existing order instead of creating a duplicate.']],[CW/2,CW/2],font=8.7)
r.p('A prepared WhatsApp link does not send a message automatically. The customer must open the conversation and tap Send. The system treats order acceptance, payment settlement, address verification and delivery completion as separate facts. This prevents an AI assurance or a page redirect from silently advancing a financial or fulfilment state.','small')

# 13
r.page('Chapter 4 | System development','Modules, startup and APIs')
r.p('The entry point starts the local service and supervises model readiness. The business view imports the shared Storefront and BusinessDashboard rather than maintaining a static imitation. The demo adapter supplies local persistence and API routes. Updated products, settings and conversation activity are reflected in subsequent workspace reads.')
r.table([['Module','Responsibility'],['server.mjs; local-server.mjs','Startup, HTTP policy, local sessions, public routes and worker scheduling.'],['data-store.mjs','Schema, catalog snapshots, quotes, transactions and order persistence.'],['automation.mjs','Rules, delays, queue lanes, takeover, approval and delivery handling.'],['hybrid-ai.mjs; admin-ai.mjs','Language route, context construction and server-side provider access.'],['local-model.mjs; model-supervisor.mjs','Download verification, native model process and readiness reporting.'],['src/BusinessApp.tsx','Shared dashboard/catalog integration and local runtime status.']],[174,CW-174],font=8.7)
r.sub('4.1 Public and operator routes')
r.table([['API route under /demo-api','Access / behavior'],['GET catalog; GET checkout-status','Public catalog facts or minimal opaque-reference status.'],['POST checkout','Public, validated request; server-priced pending quote.'],['GET auth; POST session','Session status; same-machine local operator session creation.'],['GET workspace; GET / POST connect','Operator session required; workspace and linked-device actions.'],['POST workspace','Operator session required; controlled business mutations.']],[CW/2,CW/2],font=8.5)
r.p('The seeded customer catalog path is <b>/catalog/titan-watches</b>; publication settings determine the active slug. The workspace can open that catalog directly. Client refresh runs at four-second intervals when visible, while automation processing is scheduled in the background. This is polling-based near-real-time behavior, not a claim of instantaneous synchronization.')
r.note('Production exclusion','Demo startup and model setup refuse production hosting environments. The demo folder and data are excluded from the production application. Report preparation did not reset live customer data or alter administrator provider settings.')

# 14
r.page('Chapter 4 | System development','Grounded prompt construction')
r.sub('4.2 Selecting relevant products')
r.p('The query combines the current message with the two most recent incoming customer turns. Common filler words are removed and remaining terms are deduplicated. Each product is scored against its ID/name and its category, description and features. Product order resolves ties consistently.')
r.note('Implemented relevance score','For each query term: add 8 if it occurs in the product ID or name; otherwise add 1 if it occurs in category, description or features. Sum the contributions and select the four highest-scoring products.')
r.table([['Context component','Bound used in local prompt preparation'],['Detailed product facts','4 ranked products; description up to 500 characters and up to 8 features each.'],['Complete catalog index','Every product ID, name, category, currency, price and availability flag.'],['Business knowledge / instructions','Up to 1,600 / 1,000 characters.'],['Selected business policy fields','Up to 400 characters per selected field.'],['Conversation / current message','Last 4 turns up to 500 characters each; current text up to 2,000.']],[165,CW-165],font=8.8)
r.sub('4.3 Behavioral restrictions')
r.p('The system prompt instructs the assistant to answer from supplied facts, ask when information is missing and avoid inferring specifications from names. It requests English replies of at most five short sentences, approximately 140 words, on the local route. It also prohibits generated claims that an order, payment, delivery or address has already been verified. These are instructions, not mathematical guarantees of compliant output.')
r.sub('4.4 Example inquiry')
r.p('For "Explain Heritage Classic before I order," the ID/name match raises that product above generic results. Its current price, availability, description and listed features are supplied. A question about a specification absent from the record should produce a clarification or referral to the catalog rather than an invented specification. This example illustrates intended processing; it is not a transcript of a new live model evaluation.')
r.p('The catalog-link filter limits generated URLs to the active catalog origin and path. This reduces arbitrary links, but a URL filter is not a full factuality or prompt-injection defense. Semantic retrieval, evidence attribution and adversarial prompt evaluation remain useful improvements.','small')

# 15
r.page('Chapter 4 | System development','Language routes and model lifecycle')
r.p('The router checks explicit English instructions, non-Latin scripts and sets of strong or weak romanized Hindi words. Short acknowledgements can inherit a recent customer language. Distinct processing lanes allow local generation, shared API work and verified checkout confirmations to progress independently while preserving sequence within a conversation.')
r.diagram([
 [('Node application starts','Validate the demo environment and select verified local model artifacts.')],
 [('Prepare runtime','Resume exact download ranges, verify SHA256 and install the native runtime.')],
 [('Load on loopback','Start llama.cpp with a fresh private runtime key and bounded resources.')],
 [('Ready / generating','Show actual state; English jobs wait during preparation without spending retries.')],
 [('Shutdown / failure','Stop the supervised child process; retain queued work and visible error state.')]
], 'Figure 4.1. Local-model lifecycle. Download, verification, loading and successful reply are distinct states.')
r.table([['Default control','Configured value'],['Context and concurrency','4,096 tokens; one local generation slot'],['Partial GPU / CPU','12 offloaded layers; 6 CPU threads'],['Batches','128 logical batch; 64 micro-batch'],['Request lifetime','Bounded ten-minute local inference timeout']],[150,CW-150],font=8.5)
r.p('English does not silently fall back to a paid provider. The Hindi/Hinglish route can use configured provider fallbacks server-side. Both routes require actual successful calls before a first reply is reported as verified. Configuration presence alone does not establish that a model or key currently works.','small')

# 16
r.page('Chapter 4 | System development','Checkout and simple location entry')
r.sub('4.5 Address form designed for clarity')
r.p('The address interface divides the main task into two numbered groups: "Your name and phone" and "Your address." It uses short labels, examples and readable inputs. The customer enters name, WhatsApp number, house/building, road, area, PIN code, city and state. Landmark, alternate number and delivery instructions are optional extras. India is the supported country in the current validation contract.')
r.table([['Customer action','What the application does'],['Choose items and quantities','Send product IDs and quantities; ignore client-supplied price claims.'],['Fill the address','Trim and validate required fields, phone format and six-digit Indian PIN.'],['Optionally locate the entrance','Request a fresh high-accuracy position or allow manual map placement.'],['Confirm the chosen pin','Require explicit confirmation; address changes invalidate that confirmation.'],['Check the order and consent','Save a pending checkout and show the prepared WhatsApp confirmation.']],[151,CW-151],font=8.8)
r.sub('4.6 Accuracy without false promises')
r.p('The browser watches fresh device positions, keeps the best reported accuracy and stops when the target of 25 metres is reached or the 25-second collection limit expires. The target is a stop condition, not a guarantee. Indoor use, permissions and device hardware can reduce accuracy. Manual pin placement stores the chosen coordinates without pretending to have measured GPS accuracy [8].')
r.p('Opening the optional map loads external map tiles after a privacy notice. A sufficiently close street-level view is required for manual selection. Customers may instead type an address without attaching a pin. The stored record preserves the coordinate source, capture time and confirmation where supplied, but the application still marks the postal address as unverified and needing review.')
r.sub('4.7 Privacy at the handoff')
r.p('The WhatsApp redirect contains only the opaque checkout reference and confirmation text, not a full address in the URL. The matching incoming number binds the stored checkout to the customer. This reduces URL leakage while allowing a simple catalog-to-chat order flow. Local SQLite still contains customer information and must be treated as sensitive.')

# 17
r.page('Chapter 4 | System development','Security and operational boundaries')
r.table([['Risk','Current control','Residual limitation'],['Anonymous workspace access','Operator session with hashed token storage; HTTP-only, SameSite=Strict cookie; local access.','Local operator entry is intended for a trusted same-machine demo.'],['Request tampering','Exact-origin checks on mutations, strict Zod schemas and server pricing.','Public checkout remains an externally supplied request requiring abuse monitoring.'],['Secret exposure','Provider keys read server-side; private model key; blocked data/runtime paths.','Local host compromise can still expose files or process memory.'],['Repeated order acceptance','Unique request key and transactional confirmation.','Transport and customer identity still depend on linked messaging state.'],['Ambiguous message delivery','Persist failed/unknown sends and hold for review.','Exactly-once delivery cannot be guaranteed across external transport failures.'],['AI hallucination or injection','Live facts, restricted role, output links and deterministic order controls.','No comprehensive adversarial or multilingual factuality benchmark has been run.']],[102,205,CW-307],font=8.5)
r.sub('4.8 HTTP and storage policy')
r.p('The demo checks allowed hosts, protects private routes and limits request sizes. Public and private request rate limits differ, and AI testing has its own limit. Sensitive file paths, database files and model-runtime artifacts are not served as static content. The content security policy limits sources, allows the required map frame and restricts framing by unrelated origins; current inline allowances mean it is not a strict nonce-only policy.')
r.p('The database is local SQLite without a demonstrated at-rest encryption layer. Full delivery addresses must not be treated as encrypted merely because the provider keystore is encrypted. Operating-system access control, safe backups, retention policy and deletion controls are still important. Shared APIs and messaging also mean the system cannot be described as fully offline.')
r.note('Security claim boundary','These controls are supported by the inspected code and controlled demo tests. This report is not a penetration-test certificate, production readiness approval or proof of isolation across every production tenant.')

# 18
r.page('Chapter 5 | Testing and validation','Automated checks and build result')
r.p('The demo test command was executed during report preparation on 4 November 2026. It completed with <b>25 passed, 0 failed, 0 skipped</b>. The client build also completed. Its bundler emitted warnings about shared "use client" directives; these were warnings rather than build failures. No new live AI or WhatsApp end-to-end success is inferred from this build.')
r.table([['Test group','Tests','Behavior checked'],['Automation and ordering','4','Rule limits, delays, group controls, pause, takeover and approval.'],['Live context and provider integration','3','Catalog inquiry history, replay deduplication, provider failures and prompt restrictions.'],['Checkout and acceptance','4','Correct sender, repeat-safe acceptance, stale price rejection, server quote and saved pin.'],['Failure preservation and HTTP policy','2','Ambiguous sends held; workspace/private files and browser confirmation protected.'],['Hybrid routing and scheduling','5','Language choice, context retrieval, usage, warming jobs and independent lanes.'],['Runtime and artifact safety','5','Bounded process arguments, supervision, resume/hash checks and production refusal.'],['Fixture and controlled cleanup','2','Fifty editable watches and preservation of business data when test customer data clears.']],[160,52,CW-212],font=8.6)
r.p('The groups classify each named test once by its principal assertion: 4 + 3 + 4 + 2 + 5 + 5 + 2 = 25. Some individual tests also exercise adjacent features. No tests were skipped, cancelled or left as TODOs.','small')
r.note('Repeatable checks','Run npm --prefix demo test for the automated suite and npm --prefix demo run build for the client bundle. The suite uses isolated test records and does not require resetting the actual local business database.')
r.sub('5.1 What the result means')
r.p('Passing tests support specified application invariants under controlled conditions. External generation and transport are replaced where necessary, allowing deterministic checks without sending real orders or consuming live provider calls. These tests do not establish customer satisfaction, language accuracy, map accuracy or live linked-device reliability.')

# 19
r.page('Chapter 5 | Testing and validation','Worked example and acceptance plan')
r.sub('5.2 Reproducible order example')
r.p('Use the synthetic customer fixture and an unchanged seeded catalog. Select one Heritage Classic at INR 4,500 and one Regent Classic at INR 5,875. The expected quote is INR 10,375. This arithmetic is derived from the seed, not observed revenue. Fill a synthetic Indian address and use a WhatsApp number controlled by the demonstrator when performing a live run.')
r.table([['Scenario','Expected result'],['Save the same request twice','One pending reference for the same request key and unchanged payload.'],['Open the prepared WhatsApp link','A draft confirmation appears; no order is accepted until Send is tapped.'],['Send from a different number','Reject the reference and require the checkout number.'],['Send correctly, then repeat','Create one confirmed order; return that order on repetition.'],['Change price after the quote','Reject stale acceptance; request a fresh checkout.'],['Complete valid acceptance','Payment pending; delivery address unverified / needs review.']],[171,CW-171])
r.sub('5.3 Live acceptance checks still required')
r.p('A classroom demonstration should verify the actual linked number, first local English reply, Hindi/Hinglish API reply, catalog inquiry link, phone handoff and observed order appearance. Repeat on a narrow screen and test denied location permission. Fresh catalog, bag, address and final chat screenshots should be captured only after these states are visible and synthetic data is used.')
r.table([['Quality dimension','Proposed manual evaluation'],['Factual accuracy','Ask named-product and missing-specification questions; compare answers with saved records.'],['Language behavior','Review English, Hindi and Hinglish for correct route, clarity and faithfulness.'],['Accessibility / location','Keyboard use, field errors, permission denial, manual pin and address-only path.'],['Reliability','Restart with queued work; verify no duplicate accepted order.']],[139,CW-139],font=8.6)
r.p('The rows above are a manual acceptance plan, not a record of completed live checks. Automated mock results and this worked example must not be presented as a measured language benchmark.','small')

# 20
r.page('Chapter 6 | Results and discussion','Catalog and functional outcomes')
r.p('The catalog seed contains 50 illustrative watches in five categories, ten products per category. The available flag is true for 49 entries and false for one entry. These are fixture statistics, not customer transactions, physical inventory or verified market prices.')
r.bars(['Men\'s collection','Women\'s collection','Automatic editions','Chronographs','Signature & unisex'],[10,10,10,10,10],'Figure 6.1. Product counts calculated from the seed; equal bars reflect the fixture design.',maxval=10)
r.table([['Category','Products','Price range (INR)'],["Men's collection",'10','4,500 - 16,875'],["Women's collection",'10','8,700 - 21,075'],['Automatic editions','10','12,900 - 25,275'],['Chronographs','10','17,100 - 29,475'],['Signature & unisex','10','21,300 - 33,675']],[205,65,CW-270])
r.sub('6.1 Demonstrated software outcomes')
r.p('The implemented modules connect a current catalog to prompt construction, save conversation jobs, expose provider state and keep checkout acceptance independent of generated text. Automated checks cover same-sender confirmation, stale prices, retries, approvals and location-data preservation. The shared interface is reused rather than reproduced as a separate static demonstration.')
r.sub('6.2 Interpretation')
r.p('The result is an integrated local application with explicit failure states. It is stronger evidence of workflow design than a screen-only mockup. However, the seeded counts and passing tests cannot show how well the assistant answers open-ended customer questions. That requires a separate, labelled evaluation set and live operator review.')

# 21
r.page('Chapter 6 | Results and discussion','Resources, performance and limits')
r.sub('6.3 Large-model resource reality')
r.p('The configured Q4_0 GGUF artifact contains 12,233,894,592 bytes: approximately 12.23 GB in decimal units or 11.39 GiB. That is a weight-file size, not the complete runtime memory footprint. Runtime buffers, context cache, operating-system memory and other applications need additional capacity. A 4 GB graphics card cannot hold the complete model.')
r.bars(['Model file (decimal GB)','Laptop RAM (nominal GB)','GPU VRAM (nominal GB)'],[12.23,16,4],'Figure 6.2. File size and user-supplied memory capacities. Values are not measured memory allocations.',unit=' GB',maxval=16)
r.p('Partial offload makes a local run possible at the cost of CPU work and potential paging. Published performance for a specially co-designed inference engine must not be transferred to this native llama.cpp setup [2,4]. No new throughput or latency benchmark was executed for this report. An earlier project README records a slow first reply, but it is not treated as a fresh measurement here.')
r.table([['Limitation','Practical implication'],['Heuristic language and keyword retrieval','Mixed-language or paraphrased questions may select a poor route or incomplete context.'],['Large model on limited memory','Initial downloads, loading and first response can be slow; status must remain visible.'],['External messaging and AI providers','Connectivity, device state, rate limits and provider failures affect service.'],['Location uncertainty','A device coordinate does not establish entrance accuracy or postal-address validity.'],['Evidence gap','Fresh end-to-end screenshots and a labelled answer-quality study remain pending.']],[154,CW-154])
r.p('Model size is not a guarantee of perfect answers. The most valuable next measurements are grounded-answer correctness, unsupported-claim rate, successful checkout completion and latency distributions across realistic English, Hindi and Hinglish inquiries.','small')

# 22
r.page('Chapter 7 | Code snippets','Storage and route selection')
r.p('The following excerpts come from the demo source inspected for this report. Line breaks in the storage excerpt are reformatted for legibility. They show implementation mechanisms, not a standalone replacement for the full modules.')
r.code('''
 CREATE TABLE IF NOT EXISTS checkouts(
   reference TEXT PRIMARY KEY,
   request_key TEXT UNIQUE,
   payload TEXT NOT NULL,
   status TEXT NOT NULL,
   order_id TEXT
 );
 CREATE TABLE IF NOT EXISTS local_sessions(
   token_hash TEXT PRIMARY KEY,
   expires_at INTEGER NOT NULL
 );
''','Listing 7.1. Reformatted SQL excerpt from demo/data-store.mjs.')
r.p('The opaque reference identifies a checkout. The unique request key is a separate retry identifier, so an unchanged browser request can recover its pending result. Session rows store token hashes and expiry times rather than returning a stored secret to the client.')
r.code('''
 const route=routeLanguage(text,history);
 if(route==='api'){
   const result=await cloud.reply(text,
     {...data,profile:{...data.profile,language:'auto'}},
     history,catalogUrl);
   return {...result,
     text:catalogLinksOnly(result.text,catalogUrl),route:'api'};
 }
''','Listing 7.2. Reformatted API branch from demo/hybrid-ai.mjs.')
r.p('The API branch receives the same live business data while allowing automatic reply language. The remaining branch builds bounded local context and calls the local model. Provider usage is recorded after generation. Credentials are resolved in the provider adapter and are not inserted into the local model prompt.')
r.note('Why this matters','Routing chooses the generation service; it does not change the authority of the checkout server. Both local and shared API answers remain subject to the same order-confirmation boundary.')
r.p('A model can be replaced behind this adapter without changing the browser checkout contract. Such a change still requires regression checks for prompt length, provider failures, queue sequencing and unsupported product claims.','small')

# 23
r.page('Chapter 7 | Code snippets','Validation and confirmation boundary')
r.code('''
 if(pin.source==='manual'&&pin.accuracy!==undefined)
   ctx.addIssue({code:'custom',
     message:'A manually placed pin cannot claim device accuracy.'});
 if(pin.source!=='manual'&&pin.accuracy===undefined)
   ctx.addIssue({code:'custom',
     message:'Device location accuracy is required.'});
 if((pin.source&&pin.confirmed!==true)||pin.confirmed===false)
   ctx.addIssue({code:'custom',
     message:'Confirm the delivery pin or remove it before continuing.'});
''','Listing 7.3. Reformatted pin validation, web/whatsapp/lib/checkout-contract.ts.')
r.p('Validation preserves the distinction between a measured coordinate and a manually selected coordinate. It prevents the interface from attaching an unconfirmed pin while pretending that it has the accuracy of a fresh device reading.')
r.code('''
 db.exec('BEGIN IMMEDIATE');
 try {
   const row=db.prepare(
     'SELECT * FROM checkouts WHERE reference=?').get(reference);
   if(!row)throw new Error(
     'This checkout does not exist or has expired. Please open the catalog again.');
   const c=JSON.parse(row.payload);
   if(normalizeCustomerPhone(c.input.address.phone)!==senderPhone)
     throw new Error(
       'Send the reference from the WhatsApp number entered at checkout.');
''','Listing 7.4. Beginning of confirmDemoCheckout, demo/data-store.mjs; excerpt only.')
r.p('The full routine also handles repeated confirmations, expiry, catalog validity and quote consistency before inserting the order and committing. Its error path rolls back. The listing intentionally stops before those later operations; an open transaction in this excerpt must not be copied as a complete implementation.')
r.sub('7.1 Engineering interpretation')
r.p('Schemas reject malformed input before state mutation; a transaction groups acceptance changes; sender matching supplies the customer binding. These mechanisms are testable separately from model fluency. This division allows future model replacement without delegating order authority to a probabilistic text generator.')
r.table([['Invariant','Validation consequence'],['Pin source remains truthful','Manual coordinates cannot claim measured device accuracy.'],['Confirmation remains customer-bound','A different sender cannot accept the saved reference.'],['Acceptance remains atomic','Failure rolls back the order-state mutation.']],[181,CW-181],font=8.6)

# 24
r.page('Chapter 8 | Application snapshots','Desktop connection interface')
r.p('The screenshot below is an authentic, previously saved capture of the shared WhatsApp business connection component. The local demo imports the same BusinessDashboard. It documents the disconnected state and setup controls; it is not a new capture of the Titan catalog or a completed order.')
capture=ROOT/'outputs/device-connection-desktop.png'
PILImage.open(capture).crop((205,28,1060,832)).save(WORK/'desktop-connection-figure.png')
r.image(WORK/'desktop-connection-figure.png',maxh=470)
r.p('Figure 8.1. Archived desktop screenshot, disconnected state. Only the outer page padding is cropped for legibility. Source: existing project capture; capture date unavailable.','caption')
r.p('Status and refresh controls explain the connection state. The prominent link-device button starts setup, while the four cards explain access, replies and workspace functions. No private administrator address or live customer records appear. This image does not establish successful linking or AI readiness.','small')

# 25
r.page('Chapter 8 | Application snapshots','Mobile connection interface')
r.p('This archived mobile capture shows the shared connection screen with a single-column layout and a full-width action. Fresh catalog and checkout screenshots remain pending browser access.')
# Place the genuine mobile image alongside interpretive notes.
path=ROOT/'outputs/device-connection-mobile.png';im=PILImage.open(path);iw,ih=im.size
dh=550;dw=iw/ih*dh
img=Image(str(path),width=dw,height=dh)
notes=[
 ('Connection first','The connection status remains visible above setup content.'),
 ('Plain next action','The primary link-device action is easy to identify on a narrow screen.'),
 ('Shared component','The demo imports this business dashboard component rather than a static replica.'),
 ('Evidence limit','This image shows a disconnected state only. It does not prove a live message or order.'),
 ('Next screenshots','Capture catalog, bag, address, review and inbound confirmation using synthetic details.')]
right=[]
for a,b in notes:right.extend([Paragraph(a,styles['sub']),Paragraph(b,styles['body'])])
t=Table([[img,right]],colWidths=[dw+18,CW-dw-18]);t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),0)]));r.flow(t,6)
r.p('Figure 8.2. Archived mobile screenshot of the shared connection component; original image 375 x 972 pixels. Source: existing project capture; capture date unavailable.','caption')

# 26
r.page('Conclusion and future enhancements','Findings and next steps')
r.sub('Conclusion')
r.p('The local demonstration integrates Generative AI with an editable business catalog, persistent conversations, operator controls and a structured order workflow. Its contribution is the separation between language assistance and authoritative business actions: the model can explain supplied watch facts, while server-side rules decide prices, identify the customer and accept an order.')
r.p('The implementation uses a pretrained local English model and administrator-managed providers for detected Hindi, Hinglish and other scripts. Keyword-ranked context connects generation to current products. Local SQLite supports repeat-safe checkout references, queued work and operational records. Plain address fields and an optional explicitly confirmed pin reduce the need to reconstruct delivery details from unstructured chat.')
r.p('The report records 25 passing automated tests and a successful client build. Those results support the tested workflow invariants. They do not establish universal model accuracy, instant response time, live transport reliability or production approval. The two archived shared-interface screenshots are identified accurately, and missing fresh end-to-end captures remain an evidence gap.')
r.sub('Prioritized future enhancements')
r.table([['No.','Enhancement','Expected benefit'],['1','Complete a live synthetic inquiry-to-order demonstration and capture each state.','Close the current visual and transport-evidence gap.'],['2','Create a labelled English/Hindi/Hinglish evaluation set with unsupported-fact checks.','Measure quality instead of relying on parameter count.'],['3','Benchmark latency and memory; tune serving resources using measured results.','Choose a practical local response-time target.'],['4','Improve retrieval and mixed-language routing with documented evaluation.','Handle paraphrases and ambiguous romanization better.'],['5','Add retention/encryption review, deployment hardening and official-channel planning.','Prepare a separately reviewed production rollout.']],[44,270,CW-314],font=8.7)
r.note('Final interpretation','This is an implemented local Generative AI experiment with controlled workflow checks, not a newly trained model or a claim that every response and external delivery will succeed.')

# 27
r.page('Bibliography','References and implementation sources')
styles['small']=ParagraphStyle('bibliography',parent=styles['small'],fontSize=10.7,leading=15.1,spaceAfter=9)
refs=[
 ('1','A. Vaswani et al., "Attention Is All You Need," 2017.','https://arxiv.org/abs/1706.03762'),
 ('2','Y. Song et al., "SmallThinker: A Family of Efficient Large Language Models Natively Trained for Local Deployment," arXiv:2507.20984, 2025.','https://arxiv.org/abs/2507.20984'),
 ('3','Tiiny AI, SmallThinker-21BA3B-Instruct model card and published model configuration.','https://huggingface.co/Tiiny/SmallThinker-21BA3B-Instruct'),
 ('4','ggml-org, llama.cpp: inference runtime and project documentation.','https://github.com/ggml-org/llama.cpp'),
 ('5','P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," 2020.','https://arxiv.org/abs/2005.11401'),
 ('6','Node.js, SQLite API documentation. The application uses DatabaseSync; runtime API support must match the installed Node version.','https://nodejs.org/api/sqlite.html'),
 ('7','SQLite, JSON Functions and Operators. Used as background for JSON data in SQLite; the demo stores serialized JSON text.','https://www.sqlite.org/json1.html'),
 ('8','MDN Web Docs, Geolocation: watchPosition() method.','https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/watchPosition'),
 ('9','React, Learn React; Vite, Getting Started; Zod, documentation. Project versions are recorded in Chapter 3.','https://react.dev/learn'),
 ('10','Tiiny AI, SmallThinker-21BA3B-Instruct-GGUF published quantizations. The exact local artifact size is read from the project manifest.','https://huggingface.co/Tiiny/SmallThinker-21BA3B-Instruct-GGUF'),
]
for num,label,url in refs:
 r.p(f'[{num}] {esc(label)}<br/><link href="{url}" color="#176F66">{esc(url)}</link>','small')
r.p('Additional framework references: <link href="https://vite.dev/guide/" color="#176F66">vite.dev/guide</link>; <link href="https://zod.dev/" color="#176F66">zod.dev</link>. Online references accessed 4 November 2026. Their latest documentation may differ from the pinned application versions.','small')
r.sub('Primary project evidence')
r.p('The report\'s implementation claims derive principally from the local demo source: server.mjs, local-server.mjs, data-store.mjs, automation.mjs, hybrid-ai.mjs, admin-ai.mjs, local-model.mjs, model-manifest.mjs, model-supervisor.mjs, seed.mjs and src/BusinessApp.tsx; the shared Storefront, BusinessDashboard and checkout/location contracts; and the 25-test demo run.','small')
r.p('Archived project screenshots provide Figures 8.1-8.2. Fixture counts and prices were calculated from seed.mjs. No private credentials, administrator URLs or actual customer data are reproduced. Published model performance is not reported as measured demo performance.','small')
styles['small']=ParagraphStyle('small-restored',fontName='Helvetica',fontSize=8.8,leading=12.1,textColor=MUTED,spaceAfter=7)

# 28
r.page('Appendix A','Complete synthetic catalog fixture')
r.p('All 50 seeded entries are listed below. Names and prices are fictional demonstration data. Category codes: M = Men; W = Women; A = Automatic; C = Chronograph; S = Signature/unisex. IDs are titan-demo-01 through titan-demo-50.','small')
collections=[['Heritage','Regent','Atlas','Urban','Sovereign','Legacy','Noir','Monarch','Horizon','Meridian'],['Aurelia','Celeste','Iris','Muse','Pearl','Luna','Serene','Rosette','Aria','Solstice'],['Calibre','Skeleton','Orbit','Reserve','Navigator','Opus','Kinetic','Vanguard','Eclipse','Perpetual'],['Velocity','Grand Prix','Tourer','Rally','Aero','Circuit','Sprint','Mariner','Expedition','Pilot'],['Obsidian','Ivory','Duo','Satin','Cobalt','Oyster','Verdant','Copper','Midnight','Aurora']]
suffix=['Classic','Petite','Automatic','Chronograph','Edition'];codes=['M','W','A','C','S']
rows=[['ID / product','INR / stock','ID / product','INR / stock']]
items=[]
for g,nameset in enumerate(collections):
 for o,name in enumerate(nameset):
  i=g*10+o;items.append((f'{i+1:02d} {codes[g]} - {name} {suffix[g]}',f'{4500+4200*g+1375*o:,}'+(' / No' if i==27 else ' / Yes')))
for i in range(25):rows.append([*items[i],*items[i+25]])
r.table(rows,[CW*.35,CW*.15,CW*.35,CW*.15],font=7.6,pad=5.4)
r.p('Seed price rule: INR 4,500 + (4,200 x category index) + (1,375 x item offset), with both indices starting at zero. MRP is seed price plus INR 1,500. Entry 28 is marked unavailable. Availability is a boolean fixture, not a quantity of warehouse stock.','small')

# 29
r.page('Appendix B','Classroom demonstration protocol')
r.p('Use synthetic customer details and a demonstrator-controlled WhatsApp number. These steps describe how to conduct a live run; they are not claims that the run has already been observed. Keep the model download and first-load time outside a short presentation slot where possible.')
r.table([['No.','Action','Expected visible evidence'],['1','Start the demo with npm --prefix demo start.','Local application address and truthful model preparation/readiness state.'],['2','Open http://127.0.0.1:4173 on the PC and enter the local workspace.','Business name, SQLite runtime label and separate local/API status.'],['3','Confirm profile facts, publication slug, automation settings and linked WhatsApp device.','Current catalog link and connected-device state; no provider secrets shown.'],['4','Send an English product question, then a Hindi/Hinglish question.','Actual reply, selected route, generation state and usage event.'],['5','Open the local catalog on the PC; inspect a watch and add items.','Current name, price, availability and bag total.'],['6','Fill the simple address form; optionally attach and confirm a pin.','Required-field validation, consent and review screen.'],['7','Open the prepared WhatsApp confirmation and tap Send.','Exact reference message received from the checkout number.'],['8','Inspect the accepted order, then repeat the confirmation.','One confirmed order; payment pending; address needing review.']],[34,231,CW-265],font=8.5)
r.sub('Presentation checks')
r.p('Keep real addresses, phone numbers and provider details out of screenshots. Capture catalog overview, product detail, bag, address validation, review, prepared message, received message and the order record. Record capture date and whether AI/transport were live. If a feature fails, preserve the visible error and describe it rather than substituting a success image.')
r.sub('Locality and recovery')
r.p('A localhost link is deliberately suitable for this PC demonstration. A remote phone needs a separately configured reachable HTTPS catalog origin. After interruption, inspect queue status and held sends before retrying. Do not clear business data merely to clean a presentation; use a controlled customer-only reset only when authorized and after retaining any required evidence.')

r.done()

# Text/layout checks and full visual render of the final deliverable.
reader=PdfReader(str(OUT))
assert len(reader.pages)==29,len(reader.pages)
text='\n'.join(p.extract_text() or '' for p in reader.pages)
for token in ['MOHAMMED MUTEEB AHMED','4VV23IS123','Prof. R Kasturi Rangan','2026-27','GENERATIVE AI']:
 assert token in text,token
assert 'NoSQL' not in text, 'Unexpected obsolete course heading'
assert 'Nina@123' not in text and 'automation.ninakurainservices' not in text
(WORK/'final-extracted-text.txt').write_text(text,encoding='utf8')
pdf=pdfium.PdfDocument(str(OUT))
render=WORK/'rendered';render.mkdir(exist_ok=True)
for i,page in enumerate(pdf):
 page.render(scale=1.3).to_pil().save(render/f'page-{i+1:02d}.png')
for start in range(0,len(pdf),9):
 sheet=PILImage.new('RGB',(900,1275),'#dde3e8');draw=ImageDraw.Draw(sheet)
 for j in range(start,min(start+9,len(pdf))):
  thumb=PILImage.open(render/f'page-{j+1:02d}.png').convert('RGB');thumb.thumbnail((280,390))
  x=(j-start)%3*300+10;y=(j-start)//3*425+20
  sheet.paste(thumb,(x,y));draw.text((x,y+394),f'Page {j+1:02d}',fill='black')
 sheet.save(WORK/f'final-sheet-{start//9+1}.png')
print(json.dumps({'pdf':str(OUT),'pages':len(reader.pages),'bytes':OUT.stat().st_size,'words':len(text.split()),'layout':r.logs},indent=2))
