from pathlib import Path
from io import BytesIO
import json, re, textwrap, html
from PIL import Image as PILImage, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Preformatted
from pypdf import PdfReader
import pdfplumber, pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).parent
OUT=ROOT/'output/pdf/Generative_AI_WhatsApp_Demo_Project_Report_2026_27.pdf'
W,H=595.56,842.04
L,R=90,523.4
CW=R-L
TITLE='WhatsApp Business Automation'
for name,file in [('TNR','times.ttf'),('TNRB','timesbd.ttf'),('TNRI','timesi.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
pdfmetrics.registerFontFamily('TNR',normal='TNR',bold='TNRB',italic='TNRI',boldItalic='TNRB')
S={
 'body':ParagraphStyle('body',fontName='TNR',fontSize=12,leading=18.5,alignment=TA_JUSTIFY),
 'sub':ParagraphStyle('sub',fontName='TNRB',fontSize=14,leading=18),
 'cell':ParagraphStyle('cell',fontName='TNR',fontSize=10.7,leading=14.3),
 'hc':ParagraphStyle('hc',fontName='TNRB',fontSize=10.7,leading=14.3),
 'small':ParagraphStyle('small',fontName='TNR',fontSize=10.8,leading=15),
 'caption':ParagraphStyle('caption',fontName='TNR',fontSize=12,leading=16,alignment=TA_CENTER),
 'code':ParagraphStyle('code',fontName='Courier',fontSize=8.6,leading=12.7),
}
def clean(x):return str(x).replace('\u2019',"'").replace('\u2018',"'").replace('\u2013','-').replace('\u2014','-').replace('\u2011','-').replace('\u2026','...')
def e(x):return html.escape(clean(x),quote=False)

class Template:
 def __init__(self):
  OUT.parent.mkdir(parents=True,exist_ok=True)
  self.c=canvas.Canvas(str(OUT),pagesize=(W,H));self.n=0;self.y=0;self.sections=[];self.log=[]
  self.c.setTitle('WhatsApp Business Automation - Generative AI Open Ended Experiment')
  self.c.setAuthor('Mohammed Shehriyaar F; Mohammed Alishan; Mohammed Muteeb Ahmed')
 def next(self,chapter=None,title=None):
  if self.n:self.log.append((self.n,round(self.y,1)));self.c.showPage()
  self.n+=1;c=self.c
  if self.n>1:
   c.setFont('TNR',12);c.setFillColor(colors.black);c.drawString(L,H-46,TITLE)
   c.rect(L,H-52.6,CW,3,fill=1,stroke=0)
   c.rect(L,H-53.3,CW,.7,fill=1,stroke=0)
   c.rect(L,H-54,CW,.7,fill=1,stroke=0)
   c.rect(L,H-774.6,CW,3,fill=1,stroke=0)
   c.rect(L,H-771.6,CW,.7,fill=1,stroke=0)
   c.rect(L,H-770.9,CW,.7,fill=1,stroke=0)
   c.setFont('TNRB',10);c.drawString(L,H-791,'Dept. of ISE, VVCE, Mysuru')
   c.drawCentredString(315,H-791,'2026-27')
   p={2:'i',3:'ii',4:'iii',5:'iv'}.get(self.n,str(self.n-5))
   c.drawRightString(R,H-791,'pg. '+p)
  self.y=H-67
  if chapter:
   c.setFont('TNRB',18);c.drawString(L,H-71,'CHAPTER '+str(chapter))
  if title:
   c.setFont('TNRB',16);c.drawCentredString((L+R)/2,H-100,title)
   self.y=H-130
  elif chapter:self.y=H-98
  c.bookmarkPage('page'+str(self.n))
 def divider(self,chapter,title):
  self.next(chapter)
  c=self.c;c.setFont('TNRB',24)
  size=24
  while pdfmetrics.stringWidth(title,'TNRB',size)>CW:size-=.5
  c.setFont('TNRB',size);c.drawCentredString((L+R)/2,H-405,title)
  self.y=H-435
 def flow(self,obj,gap=9):
  _,height=obj.wrap(CW,750)
  if self.y-height<80:raise RuntimeError(f'Page {self.n} overflow: {self.y-height:.1f} '+str(obj)[:80])
  obj.drawOn(self.c,L,self.y-height);self.y-=height+gap
 def p(self,text,small=False):self.flow(Paragraph(clean(text),S['small' if small else 'body']),10)
 def sub(self,text):
  self.sections.append((text,self.n-5))
  self.flow(Paragraph(clean(text),S['sub']),11)
 def bullets(self,items):
  for text in items:
   p=Paragraph('- '+clean(text),S['body']);self.flow(p,4)
  self.y-=5
 def table(self,rows,widths=None,caption=None,font=10.7):
  if caption:self.caption(caption)
  widths=widths or [CW/len(rows[0])]*len(rows[0])
  data=[]
  for i,row in enumerate(rows):
   st=ParagraphStyle('tbl',parent=S['hc' if i==0 else 'cell'],fontSize=font,leading=font+3.5)
   data.append([Paragraph(clean(str(t)),st) for t in row])
  t=Table(data,colWidths=widths)
  t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.5,colors.black),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eeeeee')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
  self.flow(t,13)
 def caption(self,t):self.flow(Paragraph(clean(t),S['caption']),8)
 def code(self,source,caption):
  self.caption(caption)
  lines=clean(textwrap.dedent(source).strip()).splitlines()
  if any(len(s)>79 for s in lines):raise RuntimeError('Code exceeds reference column width')
  p=Preformatted('\n'.join(lines),S['code'])
  t=Table([[p]],colWidths=[CW]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#f5f5f5')),('BOX',(0,0),(-1,-1),.5,colors.black),('LEFTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]));self.flow(t,14)
 def diagram(self,rows,caption):
  for i,row in enumerate(rows):
   gap=12;bw=(CW-gap*(len(row)-1))/len(row)
   ps=[Paragraph('<b>'+clean(a)+'</b><br/>'+clean(b),S['cell']) for a,b in row]
   h=max(p.wrap(bw-18,300)[1] for p in ps)+22
   for j,p in enumerate(ps):
    x=L+j*(bw+gap);self.c.setFillColor(colors.white);self.c.setStrokeColor(colors.black);self.c.rect(x,self.y-h,bw,h,fill=1,stroke=1)
    ph=p.wrap(bw-18,h)[1];p.drawOn(self.c,x+9,self.y-(h+ph)/2)
   self.y-=h
   if i<len(rows)-1:
    mid=(L+R)/2;self.c.line(mid,self.y-2,mid,self.y-17);self.c.line(mid-3,self.y-14,mid,self.y-17);self.c.line(mid+3,self.y-14,mid,self.y-17);self.y-=22
  self.y-=10;self.caption(caption)
 def pic(self,path,height,caption):
  im=PILImage.open(path);iw,ih=im.size;sc=min(CW/iw,height/ih);dw,dh=iw*sc,ih*sc
  if self.y-dh<80:raise RuntimeError('Figure overflow')
  Image(str(path),width=dw,height=dh).drawOn(self.c,L+(CW-dw)/2,self.y-dh);self.y-=dh+8;self.caption(caption)
 def finish(self):
  self.log.append((self.n,round(self.y,1)));self.c.save()

t=Template()

# 1: same cover sequence, colors, border and institutional logo as reference.
t.next();c=t.c
c.setLineWidth(2.2);c.rect(80,51,453,746,fill=0,stroke=1)
c.setLineWidth(.5);c.rect(83,54,447,740,fill=0,stroke=1)
center=306.7
def ct(top,text,size=14,bold=False,col=colors.black):
 c.setFillColor(col);c.setFont('TNRB' if bold else 'TNR',size);c.drawCentredString(center,H-top-size*.8,clean(text))
ct(55.4,'VIDYAVARDHAKA COLLEGE OF ENGINEERING',16,True)
ct(82.9,'Autonomous Institute, Affiliated to Visvesvaraya Technological',13,True)
ct(107,'University, Belagavi',13,True)
logo=PILImage.open(WORK/'college-logo-0.jp2').convert('RGBA')
white=PILImage.new('RGBA',logo.size,'white');white.alpha_composite(logo);white.convert('RGB').save(WORK/'reference-logo-white.png')
c.drawImage(str(WORK/'reference-logo-white.png'),center-52,H-266,width=104,height=129,preserveAspectRatio=True,mask='auto')
ct(282.9,'Open Ended Experiment Report for Generative AI',14)
ct(308.2,'On',14)
ct(333.4,'"WhatsApp Business Automation"',14,True,colors.HexColor('#9e420f'))
ct(357.7,'Submitted in partial fulfillment for the award of degree of',13)
ct(383.1,'Bachelor of Engineering',14,True)
ct(408.3,'In',14)
ct(433.8,'Information Science and Engineering',14,True,colors.HexColor('#00b84c'))
ct(459.2,'Submitted by',14)
ct(484.7,'MOHAMMED SHEHRIYAAR F (4VV24IS414)',13,True,colors.red)
ct(507.9,'MOHAMMED ALISHAN (4VV24IS413)',13,True,colors.red)
ct(531.1,'MOHAMMED MUTEEB AHMED (4VV23IS123)',13,True,colors.red)
ct(555.3,'Under the Guidance of',13)
ct(578.4,'Prof. R Kasturi Rangan',14,True,colors.HexColor('#2a7bb8'))
ct(602.1,'Faculty Guide',13,True)
ct(624.8,'Department of Computer Science and Engineering',12.5,True)
ct(647.1,'VVCE, Mysuru',13,True)
ct(687.1,'DEPARTMENT OF INFORMATION SCIENCE AND ENGINEERING',12.5,True)
ct(711.1,'VIDYAVARDHAKA COLLEGE OF ENGINEERING',13,True)
ct(735.1,'MYSURU-570002',12,True)
ct(756.6,'2026-27',12,True);t.y=70

# 2: evaluation table and fields retained, with the third student added.
t.next(title='EVALUATION SHEET')
c.setFont('TNRB',14);c.drawCentredString(center,H-132,'OPEN ENDED EXPERIMENT');t.y=H-166
for s in ['<b>Subject:</b> Generative AI','<b>Project:</b> WhatsApp Business Automation','<b>Faculty:</b> Prof. R Kasturi Rangan','<b>Faculty Department:</b> Computer Science and Engineering','<b>Academic Year:</b> 2026-27']:t.p(s)
t.table([['USN','Student Name','Presentation<br/>(5 Marks)','Report<br/>(5 Marks)','Total<br/>(10 Marks)'],['4VV24IS414','Mohammed<br/>Shehriyaar F','','',''],['4VV24IS413','Mohammed<br/>Alishan','','',''],['4VV23IS123','Mohammed<br/>Muteeb Ahmed','','','']],[85,112,83,70,CW-350],font=10.3)
t.y-=20;t.p('Remarks');t.y-=40;t.p('Faculty Signature');t.y-=15;t.p('Date')

# 3: abstract only, as in reference.
t.next(title='ABSTRACT')
t.p('WhatsApp Business Automation demonstrates a Generative AI assistant for a watch business using an editable catalog, a local business workspace and a controlled order workflow. The demo uses React, Node.js and local SQLite storage. English inquiries use a supervised SmallThinker-21B-A3B-Instruct quantized model through llama.cpp; detected Hindi, Hinglish and other scripts use administrator-managed API providers. Current product facts, business policies and recent messages ground the generated answers. Customers select watches in the catalog, enter a structured delivery address and return to WhatsApp with a prepared checkout reference. Only receipt of that reference from the matching phone can create an order. Twenty-five automated demo tests passed and the client build completed. The tests use controlled external-service substitutes; live multilingual accuracy and end-to-end delivery still require separate checks.')
t.p('<b>Keywords:</b> Generative AI, grounded generation, WhatsApp automation, multilingual routing, local inference, catalog, structured checkout.')

# Two contents pages retain every original section position and page number.
toc1=[('Evaluation Sheet','i'),('Abstract','ii'),('CHAPTER 1 INTRODUCTION',1),('1.1 Background of the Study',2),('1.2 Purpose of the Project',2),('1.3 Objectives',2),('1.4 Scope of the Project',3),('1.5 Academic Relevance to Generative AI',3),('CHAPTER 2 EXISTING SYSTEM',4),('2.1 Overview of the Existing System',5),('2.2 Limitations of the Existing Workflow',5),('2.3 Need for a Structured Application',5),('2.4 Proposed System',6),('2.5 Benefits of the Proposed Approach',6),('CHAPTER 3 SYSTEM ANALYSIS AND DESIGN',7),('3.1 Problem Statement',8),('3.2 Functional Requirements',8),('3.3 Main Actors',8),('3.4 Software Requirements',9),('3.5 Nonfunctional Requirements',9),('3.6 Development Constraints',9),('3.7 Application Architecture',10),('3.8 Collection Design',11),('3.9 Embedding and Referencing',11),('3.10 Document Relationship Model',12),('3.11 Hardware Requirements',13),('CHAPTER 4 SYSTEM DEVELOPMENT',14),('4.1 Overview of Development',15),('4.2 Applying the Document Model',15),('4.3 CRUD Operations',15),('4.4 Ticket Lifecycle and Draft Recovery',16),('4.5 Schema Validation',17),('4.6 Indexing Strategy',17),('4.7 Controlled Updates',17),('4.8 AI Usage Aggregation',18),('4.9 Worked Example',18),('4.10 Owner and Customer Interfaces',19),('4.11 Responsive Desktop Layout',19)]
toc2=[('4.12 Payment State and Data Exposure',19),('4.13 Technologies Used',20),('4.14 Project Directory Structure',20),('4.15 Accessibility and Usability',21),('4.16 Development Challenges and Resolutions',21),('CHAPTER 5 TESTING AND VALIDATION',22),('5.1 Introduction to Testing',23),('5.2 Executed Interface Checks',23),('5.3 Database Verification Plan',24),('5.4 Recording Database Results',24),('5.5 Boundary Conditions',25),('5.6 Mixed Language Types',25),('5.7 Access and Display Checks',25),('5.8 Scope of the Reported Tests',25),('5.9 Testing Methodology',26),('5.10 Acceptance Criteria',26),('5.11 Validation and User Feedback',26),('CHAPTER 6 RESULTS AND DISCUSSION',27),('6.1 Summary of Outputs',28),('6.2 Catalog and Processing Counts',28),('6.3 Desktop Presentation',28),('6.4 Generative AI Design Outcomes',29),('6.5 Limitations',29),('6.6 Discussion',29),('CHAPTER 7 CODE SNIPPETS',30),('7.1 Local Model and Database Connection',31),('7.2 Order Document',32),('7.3 Schema Validation',33),('7.4 CRUD Query Examples',34),('7.5 Indexes and Controlled Completion',35),('7.6 AI Context Selection Pipeline',36),('7.7 Desktop Interface Styling',37),('CHAPTER 8 SNAPSHOTS',38),('CONCLUSION',43),('FUTURE ENHANCEMENTS',45),('BIBLIOGRAPHY',47)]
for title,rows in [('TABLE OF CONTENTS',toc1),('TABLE OF CONTENTS CONTINUED',toc2)]:
 t.next(title=title);t.y=H-113
 c=t.c;c.setFillColor(colors.black);c.setFont('TNRB',12);c.drawString(L,t.y,'Contents');c.drawRightString(R,t.y,'Page');t.y-=23
 for label,pg in rows:
  c.setFont('TNRB' if label.startswith('CHAPTER') or label in ['CONCLUSION','FUTURE ENHANCEMENTS','BIBLIOGRAPHY'] else 'TNR',11.5)
  c.drawString(L,t.y,label);c.setFont('TNR',11.5);c.drawRightString(R,t.y,str(pg));t.y-=16

# 6 / logical 1
t.divider(1,'INTRODUCTION')
# 7 / 2
t.next(1,'INTRODUCTION')
t.sub('1.1 Background of the Study')
t.p('A WhatsApp business receives questions about products, prices, availability and delivery. When these details are answered from memory or copied messages, changes can be missed and customers may receive inconsistent information. A natural-language assistant can help, provided that it uses current business facts and leaves important order decisions to validated software.')
t.p('WhatsApp Business Automation connects a local operator workspace, an editable watch catalog and a messaging worker. The demonstration business is Titan Watches, with fifty fictional luxury-inspired products. The project is presented for Generative AI, focusing on pretrained inference, contextual grounding, language routing and controlled actions.')
t.sub('1.2 Purpose of the Project')
t.p('The purpose is to connect product inquiries with a clear catalog-to-chat order flow. The assistant explains supplied facts, while structured checkout collects the address and the service verifies the final confirmation. Business data and customer records remain in the local SQLite database.')
t.sub('1.3 Objectives')
t.bullets(['Answer product questions using current catalog facts and recent conversation context.','Support local English generation and shared-provider Hindi/Hinglish replies.','Collect delivery details simply and accept each valid order only once.'])
# 8 / 3
t.next();t.sub('1.4 Scope of the Project')
t.p('The system is a local demonstration of the WhatsApp business experience. The operator edits products, categories, profile details, automation and approval settings. Customers browse the catalog, ask questions, select items and complete a structured address form. A WhatsApp number must be connected for live message receipt and delivery.')
t.p('The model is pretrained SmallThinker-21B-A3B-Instruct, served in quantized form. This project integrates inference and application controls; it does not train a new model. English stays on the local route, while detected Hindi, Hinglish and other scripts use configured server-side API providers. These external features require internet access.')
t.p('The seed catalog, watch artwork and specifications are fictional and do not represent official Titan inventory. A local catalog link is intended for this PC demonstration. Public customer access requires a reachable HTTPS origin. Private Instagram automation and production tenant administration are outside this report.')
t.sub('1.5 Academic Relevance to Generative AI')
t.bullets(['Prompt design supplies business rules, factual boundaries and response guidance.','Retrieval selects relevant current product facts before generation.','Language routing combines a local model with managed API providers.','Persistent queues and approval controls separate generation from delivery.','Testing distinguishes workflow correctness from open-ended answer quality.'])
# 9 / 4
t.divider(2,'EXISTING SYSTEM')
# 10 / 5
t.next(2,'EXISTING SYSTEM');t.sub('2.1 Overview of the Existing System')
t.p('In a typical manual business workflow, the owner reads each WhatsApp message, searches the catalog, quotes a price and asks for an address. Product questions and order details may be spread across several messages. Staff need to remember which information has been confirmed and whether an order has already been recorded.')
t.p('Fixed-reply automation can answer greetings but struggles with product comparisons, informal language and changing specifications. A fluent model answer can also be misleading if the application does not supply current facts. This comparison describes the design problem; it is not a survey of external businesses.')
t.sub('2.2 Limitations of the Existing Workflow')
t.bullets(['Copied replies can contain old prices or availability.','Delivery details can be incomplete or separated across messages.','Retries and informal acknowledgements can cause duplicate or ambiguous orders.','Failures and pending approvals may be difficult to trace.'])
t.sub('2.3 Need for a Structured Application')
t.p('A shared catalog and checkout record give the customer and operator a common reference. The application can supply product facts to the assistant, collect required fields once and accept an order only after a verified incoming confirmation. Persistent jobs make unfinished work visible instead of silently losing it.')
# 11 / 6
t.next();t.sub('2.4 Proposed System')
t.p('The proposed system separates customer browsing from operator management. The customer asks about watches, selects products and reviews delivery details. The operator manages the business and automation. The local service supplies current facts, generates replies through the appropriate language route and controls checkout acceptance.')
t.table([['Task','Existing practice','Proposed behaviour'],['Explain products','Copied replies or memory','Grounded AI response from current catalog'],['Record a selection','Unstructured chat request','Validated catalog bag and pending checkout'],['Collect address','Repeated chat questions','Simple structured form and optional pin'],['Confirm an order','Interpret an acknowledgement','Exact reference from matching phone'],['Handle failures','Manual follow-up','Persistent queue, visible error and review'],['Track activity','Separate notes','Threads, events and AI usage records']],[90,130,CW-220],'Table 2.1 Existing and proposed workflow')
t.sub('2.5 Benefits of the Proposed Approach')
t.p('The assistant can explain supplied product facts naturally while the application preserves prices and state. The owner can inspect queued work and approval drafts. Address data is collected consistently, and repeated confirmations return the same order. These benefits depend on validation, persistence and reliable external-service configuration as well as interface design.')
# 12 / 7
t.divider(3,'SYSTEM ANALYSIS AND DESIGN')
# 13 / 8
t.next(3,'SYSTEM ANALYSIS AND DESIGN');t.sub('3.1 Problem Statement')
t.p('The application must answer product questions without inventing business facts and preserve an unambiguous record of selected items, delivery details and customer confirmation. It must distinguish a generated answer from an accepted order, a confirmed order from a payment and a supplied coordinate from a verified address.')
t.sub('3.2 Functional Requirements')
t.bullets(['Allow the operator to edit products, prices, categories and availability.','Use live business facts and recent history when generating replies.','Route English locally and recognized Hindi/Hinglish to shared APIs.','Support rules, delays, approval drafts, pause and human takeover.','Collect structured address details and optional confirmed coordinates.','Accept the correct sender\'s checkout reference once, with current prices.','Preserve conversations, queued work, events and usage locally.'])
t.sub('3.3 Main Actors')
t.p('The business operator manages the local workspace. The customer uses WhatsApp and the public catalog. The application service validates requests, the model/provider adapter generates text, and the linked messaging worker receives and sends messages. Provider credentials belong in server configuration and never in a customer-facing response.')
# 14 / 9
t.next();t.sub('3.4 Software Requirements')
t.table([['Component','Role in the project'],['React and TypeScript','Shared business dashboard and customer catalog'],['Node.js and Vite','Local HTTP service and client build'],['SQLite / node:sqlite','Persistent local records and transactions'],['SmallThinker / llama.cpp','Pretrained local English inference'],['Managed AI providers','Server-side Hindi/Hinglish generation'],['Zod and a modern browser','Request contracts, forms and optional geolocation']],[150,CW-150],'Table 3.1 Technology responsibilities')
t.sub('3.5 Nonfunctional Requirements')
t.p('Failed work should remain recoverable. Conversation order should be preserved while different generation routes progress independently. The interface should use readable mobile controls and truthful loading states. The server should reject malformed input, protect private workspace data and keep credentials out of browser responses.')
t.sub('3.6 Development Constraints')
t.p('The target laptop has limited GPU memory, so local inference uses partial offload and can be slow. Language routing is heuristic and retrieval uses keywords. External messaging and APIs depend on connectivity. Available screenshots are archived shared-component captures; fresh catalog and checkout capture is unavailable in the current session. Automated tests isolate external services rather than proving live delivery.')
# 15 / 10
t.next();t.sub('3.7 Application Architecture')
t.p('The design separates customer catalog, operator workspace, application service, generation routes, messaging worker and SQLite storage. The service validates requests and supplies current data to permitted clients. The model explains facts; order acceptance remains a server-side operation.')
t.diagram([[('Customer Catalog','Products, bag, address and review'),('Owner Workspace','Catalog, automation, approvals and status')],[('Application Service','Session checks, validation, quotes and controlled updates')],[('AI Routing','Local English model or shared provider'),('WhatsApp Worker','Receive, queue, deliver and confirm')],[('Local SQLite','Catalog, settings, threads, jobs, checkouts, orders and events')]],'Fig 3.1 Application architecture')
t.p('The local model binds to loopback and uses a fresh private runtime key. Shared API providers receive relevant prompt context remotely. WhatsApp transports messages outside the PC. The optional map loads external tiles after a user action. Local database storage does not mean that every feature is offline.')
# 16 / 11
t.next();t.sub('3.8 Collection Design')
t.p('The application groups business records into logical collections represented by SQLite tables. JSON text payloads store flexible records, while explicit keys and state fields support lookups and consistency. SQLite is the actual local database; the demo does not depend on MongoDB.')
t.table([['Collection / table','Purpose','Important fields'],['products; settings','Catalog and business configuration','id, payload'],['threads; customers','Conversation and customer records','id / phone, payload'],['jobs','Generation and delivery queue','thread_id, status, attempts, available_at'],['checkouts','Pending quote and confirmation','reference, request_key, status, order_id'],['orders','Accepted order snapshots','id, payload'],['events; ai_usage','Activity and provider usage','id, provider, at, latency, tokens'],['rule_usage; local_sessions','Rule limits and operator sessions','job_id; token_hash, expires_at']],[112,147,CW-259],'Table 3.2 Local application collections',font=10.2)
t.sub('3.9 Embedding and Referencing')
t.p('An order embeds its accepted item snapshots and delivery details. Product IDs refer to current catalog records during quoting, while an accepted order retains its own item values. A pending checkout references the order created from it. Jobs reference their conversation thread. These are application relationships; not every link is a declared SQL foreign key.')
# 17 / 12
t.next();t.sub('3.10 Document Relationship Model')
t.diagram([[('products','Current names, prices and availability'),('settings','Business facts and automation configuration')],[('threads / customers','Customer identity and conversation history')],[('jobs','Queued generation and delivery work'),('checkouts','Validated pending selection and reference')],[('orders','Accepted item and address snapshot'),('events / ai_usage','Activity, provider calls and usage')]],'Fig 3.2 Document relationship model')
t.table([['Relationship','Reason'],['Product to checkout item','Quote using current price and availability.'],['Thread to queued job','Keep messages sequential within a conversation.'],['Checkout to order','Accept one verified confirmation without duplicate orders.'],['Session token to local operator','Protect workspace reads and mutations.']],[170,CW-170],'Table 3.3 Main application relationships')
t.p('The pending checkout contains a unique browser request key and an opaque reference. The request key handles an unchanged retry; the reference identifies the final inbound message. These identifiers have different purposes and are not interchangeable.')
# 18 / 13
t.next();t.sub('3.11 Hardware Requirements')
t.p('The following values describe the user-supplied demonstration laptop and its intended use. They are not newly measured minimum requirements or a throughput benchmark. A modern browser displays the shared customer and operator interfaces.')
t.table([['Resource','Project requirement / target'],['Processor','Intel Core i7, 11th generation; default local inference uses six threads.'],['System memory','16 GB RAM; must also accommodate the operating system and application.'],['Graphics','RTX 3050 with 4 GB VRAM; partial model offload rather than full model residence.'],['Storage','Approximately 12.23 GB of quantized weights, runtime files and local records.'],['Network','Required for initial downloads, WhatsApp and managed-provider replies.'],['Customer display','A narrow mobile screen or desktop browser for the catalog.'],['Location capability','Optional device geolocation or manual pin placement; typed address remains available.']],[115,CW-115],'Table 3.4 Hardware and operating environment')
t.p('The local checkpoint has approximately 21B total parameters and about 3B active parameters per token. Reduced active computation does not reduce the full weight file to GPU capacity. The demo uses native llama.cpp memory mapping and CPU/GPU resources, not the research model\'s specialist inference engine [1-3].')
# 19 / 14
t.divider(4,'SYSTEM DEVELOPMENT')
# 20 / 15
t.next(4,'SYSTEM DEVELOPMENT');t.sub('4.1 Overview of Development')
t.p('Development follows a shared business record: edit the catalog, receive an inquiry, select relevant facts, generate or review a reply, collect checkout details and accept a matching confirmation. The demo imports the actual shared business dashboard and storefront. Its local adapter supplies SQLite persistence and demo API routes.')
t.sub('4.2 Applying the Document Model')
t.p('Catalog items, profile settings and conversations are stored as JSON application records. A quote captures selected products and validated delivery details. Confirmation rechecks the current catalog before creating an order snapshot. This keeps a later price edit from silently changing an already accepted order.')
t.p('The model context is assembled from current records rather than copied into static response templates. The prompt includes selected product details, business policies and recent turns. Missing specifications should lead to clarification, not a claim inferred from a product name.')
t.sub('4.3 CRUD Operations')
t.bullets(['Create products, pending checkouts, messages, jobs and accepted orders.','Read permitted catalog data, workspace state and conversation context.','Update categories, profile facts, automation settings and controlled job states.','Delete expired pending checkouts or authorized test customer data while preserving business data.'])
# 21 / 16
t.next();t.sub('4.4 Ticket Lifecycle and Draft Recovery')
t.p('The customer first prepares a bag and address draft. Review precedes a pending checkout. The browser then opens a prepared WhatsApp confirmation; only the received matching reference can accept an order. Opening the link alone does not send the message or create an order.')
t.diagram([[('Draft','Choose watches and enter delivery details')],[('Review','Check quantities, current prices and consent')],[('Pending Chat','Save an opaque reference with a 24-hour lifetime')],[('Received Confirmation','Match sender, expiry, price and availability')],[('Confirmed Order','One record; payment pending; address needs review')]],'Fig 4.1 Checkout ticket lifecycle')
t.p('An unchanged request retry returns the same checkout. A changed payload with the same request key is rejected. Unfinished generation jobs remain persisted; restart recovery distinguishes unsent work from ambiguous delivery. English jobs wait during model setup without exhausting their retry budget.')
# 22 / 17
t.next();t.sub('4.5 Schema Validation')
t.p('Zod contracts require valid product IDs, positive integer quantities, a UUID request key, structured address fields and explicit consent. The address supports India and a six-digit PIN code. Device coordinates require accuracy data, while a manual pin cannot claim device accuracy. An attached pin must be confirmed.')
t.p('The service loads current products and calculates prices. A browser-supplied number is not authoritative merely because it has a valid numeric type. Phone normalization and matching bind acceptance to the checkout customer.')
t.sub('4.6 Indexing Strategy')
t.p('Primary keys identify products, threads, orders and checkout references. The checkout request_key is unique, supporting retry deduplication. Local sessions use a token hash key and expiry. Further performance indexes should be introduced after inspecting actual query plans and data volumes rather than being claimed as already measured optimizations.')
t.sub('4.7 Controlled Updates')
t.p('Confirmation runs inside BEGIN IMMEDIATE. The service checks the reference, sender, expiry, published catalog and current quote before inserting one order and updating the checkout. A repeated valid confirmation returns the existing order. Exceptions roll back the transaction. Payment and address verification remain separate states.')
t.p('Generated text cannot perform this transition. Pause, takeover and approval affect message automation, while verified confirmation follows its own controlled processing path.')
# 23 / 18
t.next();t.sub('4.8 AI Usage Aggregation')
t.p('Provider usage records contain provider, time, latency and token values returned by successful calls. Operators can inspect this activity separately from message and order counts. Model readiness, first successful reply and a configured provider are different states and should not be merged into one misleading success indicator.')
t.bullets(['Record generation route and usage after an actual successful reply.','Keep local inference and shared-provider status separate.','Preserve conversation order while independent lanes process different customers.','Treat queued, approved, delivered and unknown-delivery work distinctly.'])
t.sub('4.9 Worked Example')
t.table([['Selected watch','Quantity','Price (INR)','Line total'],['Heritage Classic','1','4,500','4,500'],['Regent Classic','1','5,875','5,875'],['Total','2','','10,375']],[165,62,94,CW-321],'Table 4.1 Demonstration checkout quantities')
t.p('These values are calculated from the unchanged seed fixture, not real sales. The customer enters synthetic address details, saves a checkout and sends the prepared reference from the matching WhatsApp number. The expected result is one order for INR 10,375, with payment pending and address verification still required.')
# 24 / 19
t.next();t.sub('4.10 Owner and Customer Interfaces')
t.p('The local owner workspace manages business details, products, automation, queues and the linked device. Operator entry is a trusted same-machine demonstration session, not public business registration. The public customer catalog displays only catalog information and provides product inquiry, bag, address and review actions.')
t.sub('4.11 Responsive Desktop Layout')
t.p('The shared interface uses mobile-oriented forms and responsive layouts for wider screens. Short labels, large inputs and visible primary actions support narrow devices. Desktop layouts give the catalog and management controls more room without changing checkout rules. The available desktop and mobile connection captures are shown in Chapter 8.')
t.p('The address form has two main groups: "Your name and phone" and "Your address." Optional landmark, alternate number and instructions remain secondary. A typed address can be used without map permission. A selected pin must be confirmed again when relevant address details change.')
t.sub('4.12 Payment State and Data Exposure')
t.p('A confirmed checkout is not proof of payment, shipping or verified delivery details. New demo orders remain payment-pending and the supplied address needs review. The redirect carries only an opaque checkout reference rather than the complete address. Provider keys remain server-side, and private data files are blocked from static delivery.')
# 25 / 20
t.next();t.sub('4.13 Technologies Used')
t.table([['Technology','Use in this project'],['React 19.2.6 / TypeScript 5.9.3','Shared business and customer interfaces.'],['Node.js / Vite 8.3.5','Local service, background work and client bundle.'],['SQLite / JSON payloads','Catalog, settings, customers, jobs and orders.'],['SmallThinker / llama.cpp','Quantized local English generation.'],['Administrator-managed APIs','Hindi/Hinglish and other detected scripts.'],['Zod / browser geolocation','Input contracts and optional location measurement.']],[165,CW-165],'Table 4.2 Technology selection and evidence')
t.sub('4.14 Project Directory Structure')
t.table([['Location','Responsibility'],['demo/server.mjs; local-server.mjs','Entry point, HTTP policy and API routes.'],['demo/data-store.mjs; seed.mjs','Local schema, business fixture and transactions.'],['demo/automation.mjs; hybrid-ai.mjs','Queues, rules, routing and grounded prompts.'],['demo/local-model.mjs','Native model preparation and supervision.'],['demo/src/BusinessApp.tsx','Adapter for shared dashboard and storefront.'],['web/whatsapp/app/catalog/','Shared catalog and address/location components.']],[195,CW-195],'Table 4.3 Main project directories',font=10.2)
# 26 / 21
t.next();t.sub('4.15 Accessibility and Usability')
t.p('The address form uses everyday labels and examples. The main fields collect name, WhatsApp number, house/building, road, area, PIN, city and state. Optional fields are secondary. Buttons describe the next action, such as "Find where I am," "Yes, deliver here" and "Check my order."')
t.p('The location watcher keeps the best fresh position and stops when the 25-metre target is reached or after 25 seconds. This target is not a guaranteed accuracy. Manual placement does not claim GPS precision. A supplied coordinate still does not verify the postal address [8]. Keyboard, focus, zoom and screen-reader behavior require explicit accessibility checks.')
t.sub('4.16 Development Challenges and Resolutions')
t.table([['Challenge','Response','Remaining work'],['Model exceeds GPU memory','Partial CPU/GPU offload and visible loading state.','Measure realistic latency and memory pressure.'],['Mixed language','Heuristic route with recent-message context.','Evaluate transliteration and ambiguous names.'],['Stale facts / duplicate orders','Live quotes, request keys and transactional acceptance.','Continue real transport failure testing.'],['Incomplete delivery details','Simple form and optional confirmed pin.','Human review and real-world address validation.'],['External-service uncertainty','Persistent queues, approvals and held ambiguous sends.','Complete live synthetic end-to-end checks.']],[105,167,CW-272],'Table 4.4 Challenges, responses and remaining work',font=10.2)
# 27 / 22
t.divider(5,'TESTING AND VALIDATION')
# 28 / 23
t.next(5,'TESTING AND VALIDATION');t.sub('5.1 Introduction to Testing')
t.p('Testing checks that current facts, customer identity and order state remain consistent while AI and external transport can fail. During preparation, the demo suite completed with 25 passed, 0 failed and 0 skipped tests. The client build completed with shared "use client" directive warnings. External services are controlled substitutes where needed, so these results do not establish live multilingual accuracy.')
t.sub('5.2 Executed Interface Checks')
t.table([['ID','Test case','Recorded result'],['UI1','Public versus workspace access','HTTP test rejects unauthenticated workspace access.'],['UI2','Unsafe files and confirmation route','Private file paths and browser acceptance are blocked.'],['UI3','Catalog-to-checkout contract','Tests use current prices, sender binding and repeat-safe acceptance.'],['UI4','Confirmed delivery pin','Coordinates and exact direction links survive the test checkout.'],['UI5','Client bundle','Build completed; browser interaction capture remains pending.']],[36,165,CW-201],'Table 5.1 Interface/API verification evidence',font=10.2)
t.p('UI1-UI4 are automated interface-contract checks, not a new manual browser walkthrough. Existing desktop and mobile screenshots document the shared connection component in a disconnected state. No fresh catalog, payment or successful linked-device image is inferred from them.')
# 29 / 24
t.next();t.sub('5.3 Database Verification Plan')
t.p('Automated checks exercise local storage and checkout in isolated test records. A fuller deployment check should also restart the actual local demo, inspect persisted records and restore a backup into a separate test location. None of these checks requires deleting the real business catalog.')
t.table([['Scenario','Evidence required'],['Save and restart','Catalog edits, queued messages and orders remain available.'],['Malformed checkout','Missing or invalid required fields are rejected before mutation.'],['Repeated request','Same key and payload recover one checkout; changed payload fails.'],['Concurrent confirmation','One accepted order for a valid reference.'],['Changed price / unavailable item','Stale acceptance is rejected against the current catalog.'],['Backup and restore','Separate restored database preserves expected record relationships.']],[150,CW-150],'Table 5.2 Required persistence validation')
t.sub('5.4 Recording Database Results')
t.p('Record the input, expected state, actual rows, timestamps and error result for each case. Distinguish isolated automated fixtures from the actual local database. The passing tests support the assertions they exercise; they do not substitute for an observed restore or a measured concurrent-load study.')
# 30 / 25
t.next();t.sub('5.5 Boundary Conditions')
t.p('Checkout needs at least one item, positive integer quantities, valid product identifiers, consent and complete required address fields. The server rejects invalid phone values, unknown references, wrong senders and expired quotes. A manually placed pin cannot claim device accuracy. A changed current price prevents stale acceptance.')
t.sub('5.6 Mixed Language Types')
t.p('English uses local inference. Non-Latin scripts and recognized romanized Hindi use shared APIs. Short acknowledgements can follow a recent customer language, while a clear English question can switch back. Automated routing checks cover these rules; informal mixed-language messages can still be misclassified.')
t.sub('5.7 Access and Display Checks')
t.p('Public catalog readers cannot read operator workspace records. The HTTP checks cover content policy, protected files and rejected browser confirmation. Local inference receives a bounded runtime environment without administrator provider credentials. Archived connection screenshots contain no live customer records or private administrator address.')
t.sub('5.8 Scope of the Reported Tests')
t.p('The evidence includes 25 automated checks and a successful client build. No new live WhatsApp inquiry-to-order session, human language-quality score, device-location accuracy measurement or production penetration test was performed for this report.')
# 31 / 26
t.next();t.sub('5.9 Testing Methodology')
t.p('The suite uses deterministic fixtures and substitute generation/transport boundaries. It checks rules, delayed work, approvals, current context, replay handling, verified acceptance and local-model supervision. This isolates application invariants without relying on a successful network call or consuming a real customer order.')
t.table([['Method','Application'],['Functional assertions','Follow controlled inquiry, checkout and acceptance paths.'],['State comparison','Inspect queued work, quote values and accepted order state.'],['Failure injection','Exercise provider errors, stale prices and ambiguous delivery.'],['Runtime checks','Verify bounded process arguments, hash/resume logic and production refusal.'],['Manual acceptance plan','Observe real English/Hindi replies, mobile form use and live handoff.']],[130,CW-130],'Table 5.3 Method and verification scope',font=10.2)
t.sub('5.10 Acceptance Criteria')
t.p('A valid inquiry should use current facts, failures should remain visible and each valid reference should create one order. Payment stays pending and supplied locations stay unverified. The live demonstration should confirm both language routes and the catalog-to-chat handoff.')
t.sub('5.11 Validation and User Feedback')
t.p('The user prioritized simple address entry, mobile usability and transparent operator controls. These requirements informed the implementation. A formal usability study with independent participants has not been conducted; future feedback should record completion errors, clarity and response quality.')
# 32 / 27
t.divider(6,'RESULTS AND DISCUSSION')
# 33 / 28
t.next(6,'RESULTS AND DISCUSSION');t.sub('6.1 Summary of Outputs')
t.p('The demo integrates a shared business dashboard and storefront with local storage, supervised English inference and shared-provider language routing. Catalog questions receive current context. Checkout creates a pending reference, and controlled acceptance checks the matching sender, expiry, price and availability.')
t.p('The automated suite passed 25 tests and the client bundle built successfully. These outputs establish tested workflow behavior under controlled conditions. They do not represent measured real sales or a new live-message success rate.')
t.sub('6.2 Catalog and Processing Counts')
t.table([['Indicator','Recorded fixture / test value'],['Seed products','50 fictional watches'],['Editable seed categories','5 categories, 10 products each'],['Available / unavailable flags','49 available; 1 unavailable'],['Seed price range','INR 4,500 to INR 33,675'],['Automated demo checks','25 passed; 0 failed; 0 skipped']],[175,CW-175],'Table 6.1 Catalog and verification counts')
t.sub('6.3 Desktop Presentation')
t.p('Desktop and mobile connection images show the shared component used by the demo. The desktop screen groups connection status and setup controls, while the mobile view retains a prominent primary action. Chapter 8 identifies each archived capture and detail crop. Fresh product and checkout states remain pending browser capture.')
# 34 / 29
t.next();t.sub('6.4 Generative AI Design Outcomes')
t.p('The application demonstrates live-context generation rather than a fixed set of canned answers. Four keyword-ranked products receive detailed context, and a complete product index is included when it fits the local prompt budget. Recent turns and policy fields support continuity. The tokenizer can remove older context or the optional index when the context window would be exceeded.')
t.p('The configured local generation uses temperature 0.25, top_p 0.9 and up to 320 output tokens. These are implementation settings, not proof of factual accuracy. The server detects incomplete local outputs and retains failed messages for retry. Generated replies cannot authorize order, payment or address state.')
t.sub('6.5 Limitations')
t.p('Keyword retrieval and heuristic language routing can miss paraphrases or mixed-language intent. The roughly 12.23 GB model file exceeds GPU memory and requires CPU/RAM support. No new latency benchmark or broad answer-quality study was executed. Shared APIs, linked messaging and optional maps depend on external services. SQLite customer records are local but not demonstrated to be encrypted at rest.')
t.sub('6.6 Discussion')
t.p('The main design lesson is to separate fluent assistance from authoritative actions. Current facts improve relevance; explicit schemas and state transitions preserve order meaning. Reliable deployment also needs measured language quality, service monitoring, backup checks and truthful reporting of what has actually been tested.')
# 35 / 30
t.divider(7,'CODE SNIPPETS')
# 36 / 31
t.next(7,'CODE SNIPPETS');t.sub('7.1 Local Model and Database Connection')
t.p('The following excerpts are taken from the local demo source and reformatted for the report column. SQLite runs locally, while the native model process receives bounded settings and a fresh runtime key. No administrator provider key appears in the browser or model arguments.')
t.code('''
import { DatabaseSync } from 'node:sqlite';

export const localModelName='SmallThinker-21B-A3B-Instruct';

export function runtimeArguments({model,port,keyFile,settings}){
  return [
    '--model',model,'--alias',localModelName,
    '--host','127.0.0.1','--port',String(port),
    '--api-key-file',keyFile,
    '--ctx-size',String(settings.context),'--parallel','1',
    '--n-gpu-layers',String(settings.gpuLayers),
    '--threads',String(settings.threads),
    '--batch-size','128','--ubatch-size','64',
    '--cache-ram','0','--no-webui','--no-slots'
  ];
}
''','Listing 7.1 Database import and native model arguments')
t.p('The default configuration uses a 4,096-token context, twelve offloaded layers and six threads. Startup verifies artifacts and supervises the native process. Readiness and the first successful reply are tracked separately. A 4 GB GPU is used for partial offload; it does not hold all model weights.')
# 37 / 32
t.next();t.sub('7.2 Order Document')
t.p('This illustrative record represents the two-watch worked example. The shape follows the accepted-order fields in the demo. Its identifiers, customer and time are synthetic; it is not an observed sale or an actual database row.')
t.code('''
const order = {
  id: 'ORD-EXAMPLE', reference: 'CK-EXAMPLE',
  customerName: 'Demo Customer',
  customerPhone: '919876543210',
  items: [
    { productId: 'titan-demo-01',
      productName: 'Heritage Classic',
      quantity: 1, unitPrice: 4500, amount: 4500 },
    { productId: 'titan-demo-02',
      productName: 'Regent Classic',
      quantity: 1, unitPrice: 5875, amount: 5875 }
  ],
  quantity: 2, subtotal: 10375, amount: 10375,
  currency: 'INR', orderStatus: 'confirmed',
  paymentMode: 'Pending', paymentStatus: 'pending',
  deliveryLocation: {
    source: 'customer', verified: false,
    needsReview: true, confidence: 'low'
  }
};
''','Listing 7.2 Illustrative order document for the worked example')
t.p('An actual accepted record also includes service-generated identifiers, thread association, timestamps and complete delivery data. Accepted product snapshots retain their meaning after later catalog edits. Confirmation alone does not verify payment or the postal address.')
# 38 / 33
t.next();t.sub('7.3 Schema Validation')
t.p('The actual shared contract validates checkout items, request identity, consent and address fields. The excerpt below reformats the checkout definition and selected pin restrictions. The full schema additionally validates every required address value.')
t.code('''
export const catalogCheckoutSchema=z.object({
  slug:z.string().min(3).max(64),
  requestKey:z.string().uuid(),
  items:z.array(z.object({
    productId:z.string().min(1).max(160),
    quantity:z.number().int().min(1).max(500)
  }).strict()).min(1).max(100),
  address:deliveryAddressSchema,
  consent:z.literal(true)
}).strict();

if(pin.source==='manual'&&pin.accuracy!==undefined)
  ctx.addIssue({code:'custom',message:
    'A manually placed pin cannot claim device accuracy.'});
if(pin.source!=='manual'&&pin.accuracy===undefined)
  ctx.addIssue({code:'custom',message:
    'Device location accuracy is required.'});
''','Listing 7.3 Reformatted shared checkout and pin validation')
t.p('Input validity is separate from business authorization. After schema parsing, the service loads current products and prices. A valid pin still needs customer confirmation and remains a supplied delivery point rather than a verified address.')
# 39 / 34
t.next();t.sub('7.4 CRUD Query Examples')
t.p('These parameterized SQLite examples describe the same local record operations used by the demo. They are illustrative service-side query forms, not new execution logs. Test deletion belongs in an isolated database; private tables must not be exposed as unrestricted browser APIs.')
t.code('''
// Create an illustrative product record.
db.prepare('INSERT INTO products(id,payload) VALUES (?,?)')
  .run(product.id,JSON.stringify(product));

// Read current product records for a permitted operation.
const rows=db.prepare('SELECT id,payload FROM products').all();
const products=rows.map(row=>JSON.parse(row.payload));

// Update a validated business record.
db.prepare('UPDATE products SET payload=? WHERE id=?')
  .run(JSON.stringify(updatedProduct),updatedProduct.id);

// Delete only an unused test product in an isolated fixture.
db.prepare('DELETE FROM products WHERE id=?')
  .run('unused-test-product');
''','Listing 7.4 Parameterized local CRUD query examples')
t.p('Workspace mutations require an operator session. Public catalog responses use a permitted catalog projection rather than returning private settings, customer records or provider credentials. Accepted orders should preserve history; they are not deleted merely because a customer changes the current bag.')
# 40 / 35
t.next();t.sub('7.5 Indexes and Controlled Completion')
t.code('''
CREATE TABLE IF NOT EXISTS checkouts(
  reference TEXT PRIMARY KEY,
  request_key TEXT UNIQUE,
  payload TEXT NOT NULL,
  status TEXT NOT NULL,
  order_id TEXT
);

// Beginning of confirmDemoCheckout; reformatted excerpt.
db.exec('BEGIN IMMEDIATE');
try {
  const row=db.prepare(
    'SELECT * FROM checkouts WHERE reference=?').get(reference);
  if(!row)throw new Error(
    'This checkout does not exist or has expired.');
  const c=JSON.parse(row.payload);
  if(normalizeCustomerPhone(c.input.address.phone)!==senderPhone)
    throw new Error('Send from the checkout WhatsApp number.');
  // Full routine checks expiry, quote and repeated acceptance,
  // inserts one order, updates checkout and commits or rolls back.
''','Listing 7.5 Checkout constraints and acceptance boundary')
t.p('The SQL schema is an actual source excerpt. The transaction opening is shortened for readability and is not a complete routine. The complete implementation handles repeated acceptance, expiry, publication, stock, current prices, commit and rollback. Its behavior is covered by controlled checkout tests.')
t.p('The unique request key supports unchanged browser retries. Sender matching and transactional acceptance prevent a second order for a repeated valid confirmation. No generated message can replace this service operation.')
# 41 / 36
t.next();t.sub('7.6 AI Context Selection Pipeline')
t.p('This source excerpt ranks current products against query terms. The query incorporates the current message and recent incoming turns. Higher-weight ID/name matches take precedence over weaker matches in category, description and feature text.')
t.code('''
const ranked=products.map((product,index)=>{
  const name=(product.id+' '+product.name).toLowerCase();
  const facts=(product.category+' '+product.description+' '+
    product.features?.join(' ')).toLowerCase();
  const score=query.reduce((n,term)=>n+
    (name.includes(term)?8:facts.includes(term)?1:0),0);
  return {product,index,score};
}).sort((a,b)=>b.score-a.score||a.index-b.index);

const selected=ranked.slice(0,4).map(({product})=>({
  ...product,
  description:String(product.description||'').slice(0,500),
  features:(product.features||[]).slice(0,8)
}));
''','Listing 7.6 Reformatted live-product context selection')
t.p('The prompt also contains business policy fields, recent turns and a complete product-name index where the local context budget permits. The local tokenizer measures the assembled prompt and removes optional older context before generation when necessary.')
t.p('This is keyword-ranked retrieval grounding, not vector similarity search or a trained recommendation model. A semantic retrieval layer could improve paraphrase handling, but would require its own evaluation against the saved catalog.')
# 42 / 37
t.next();t.sub('7.7 Desktop Interface Styling')
t.p('The excerpt below is from the applied demo stylesheet, reformatted for the report. It starts with a single-column AI status area and expands to two columns on wider screens. Shared catalog and dashboard styles provide the rest of the business interface.')
t.code('''
.demo-ai-status {
  display:grid;
  grid-template-columns:1fr;
  gap:14px;
  padding:16px;
  background:#f2f5f1;
  border-bottom:1px solid #d7e0d6;
  color:#29453a;
  font:12px/1.6 system-ui,sans-serif;
}
.demo-ai-status>div {
  display:grid;
  gap:4px;
  min-width:0;
}
@media(min-width:700px) {
  .demo-ai-status {
    grid-template-columns:1fr 1fr;
    padding:16px 22px;
  }
}
''','Listing 7.7 Excerpt from the applied responsive CSS')
t.p('The layout keeps English-model readiness and shared-provider readiness visible as separate information. Styling does not replace authentication, schema validation or model evaluation. The screenshots in the next chapter show only the archived states actually available.')
# 43 / 38
t.divider(8,'SNAPSHOTS')

# Preserve six figure slots across the original four snapshot pages.
# Every detail remains a crop of a genuine image, not a fabricated app state.
desktop=ROOT/'outputs/device-connection-desktop.png';mobile=ROOT/'outputs/device-connection-mobile.png'
def crop(name,box):
 p=WORK/(name+'.png');PILImage.open(desktop).crop(box).save(p);return p
panel=crop('reference-desktop-panel',(205,28,1060,832))
status=crop('reference-connection-status',(213,37,1055,141))
cards=crop('reference-setup-cards',(315,429,941,683))
action=crop('reference-device-action',(321,698,949,799))
# 44 / 39
t.next(8,'SNAPSHOTS')
t.pic(panel,300,'Fig 8.1 Desktop business connection screen - archived capture')
t.pic(status,118,'Fig 8.2 Connection status and refresh - detail of Fig 8.1')
# 45 / 40
t.next()
t.pic(cards,250,'Fig 8.3 Business setup and automation cards - detail of Fig 8.1')
t.y-=22
t.pic(action,125,'Fig 8.4 Device-link action - detail of Fig 8.1')
# 46 / 41
t.next()
t.pic(mobile,450,'Fig 8.5 Mobile business connection screen - archived capture')
t.p('The mobile capture shows the shared business connection component in a disconnected state. Connection status, setup information and the primary link-device action remain visible in a narrow layout. The local demo imports this same BusinessDashboard component.')
t.p('Figures 8.1 and 8.5 are existing authentic app captures. Figures 8.2-8.4 are clearly labelled detail crops of Figure 8.1. They are not separate completed checkout stages or generated interface mockups.')
# 47 / 42
t.next()
t.pic(panel,380,'Fig 8.6 Current available business-access view - archived capture')
t.p('The available business-access view explains how to connect the number used by customers. It does not show a completed connection, a live AI response or an accepted order. No account credentials or customer data were entered for this report capture.')
t.p('Fresh Titan catalog, bag, address, review and WhatsApp confirmation images could not be captured because browser access is unavailable. Existing shared-interface images are retained here with their actual provenance rather than presenting invented successful states. The synthetic catalog values are not real sales or proof of live transport.')
# 48 / 43
t.divider(None,'CONCLUSION')
# 49 / 44
t.next(title='CONCLUSION')
t.p('WhatsApp Business Automation provides a practical Generative AI application in which product explanation, catalog selection and order acceptance share current business records. The local demo uses a fictional fifty-watch catalog and reuses the business dashboard and storefront rather than maintaining a static display-only replica.')
t.p('The language layer combines pretrained local English inference with administrator-managed providers for detected Hindi, Hinglish and other scripts. Current product facts, policy information and recent conversation turns ground the prompt. This is application integration of an existing model, not a newly trained checkpoint.')
t.p('The design separates natural-language assistance from authoritative actions. The customer supplies a structured address and sends a checkout reference through WhatsApp. The service matches the sender and revalidates price, stock and expiry before creating one order. Payment remains pending and supplied delivery details remain unverified.')
t.p('The automated suite completed with 25 passing checks and the client build succeeded. These results support the tested application behavior under controlled conditions. They do not establish universal answer accuracy or live messaging success. The snapshots identify the genuine archived interface images available during preparation.')
t.p('The project shows that useful Generative AI automation depends on relevant data, narrow action boundaries and transparent failure handling. A dependable continuation should measure answer quality, observe the complete live handoff and verify recovery in the actual local environment.')
# 50 / 45
t.divider(None,'FUTURE ENHANCEMENTS')
# 51 / 46
t.next(title='FUTURE ENHANCEMENTS')
for heading,body in [
 ('1. Complete Database Verification','Restart the actual demo, inspect retained customer and order records, and restore a backup into a separate test location. Record concurrency and duplicate-confirmation behavior without treating isolated fixture checks as full deployment evidence.'),
 ('2. Strengthen Access Controls','Review device access, local data retention and at-rest protection. Recheck private routes, secret handling and permitted public responses before any production rollout. The trusted local-operator entry must not be presented as public production authentication.'),
 ('3. Improve Recovery and Notifications','Measure queue recovery, provider outages and ambiguous transport outcomes. Keep loading and retry states visible, preserve conversation order and provide controlled operator review rather than silently repeating uncertain sends.'),
 ('4. Add Useful Reporting','Create an evaluated English, Hindi and Hinglish inquiry set. Report supported-fact accuracy, unsupported claims, route errors and latency separately from catalog counts, accepted orders and provider token usage.'),
 ('5. Extend Operational Features','Complete a live synthetic inquiry-to-order demonstration and capture the actual catalog, address and chat states. Evaluate better retrieval and model serving, official messaging-channel options and packaging only after the core flow is dependable.')]:
 t.sub(heading);t.p(body)
# 52 / 47
t.divider(None,'BIBLIOGRAPHY')
# 53 / 48: exactly ten references as in source.
t.next(title='BIBLIOGRAPHY')
refs=[
 ('[1] Y. Song et al., SmallThinker: A Family of Efficient Large Language Models Natively Trained for Local Deployment, 2025.','https://arxiv.org/abs/2507.20984'),
 ('[2] Tiiny AI, SmallThinker-21BA3B-Instruct, model card.','https://huggingface.co/Tiiny/SmallThinker-21BA3B-Instruct'),
 ('[3] ggml-org, llama.cpp, inference runtime and documentation.','https://github.com/ggml-org/llama.cpp'),
 ('[4] A. Vaswani et al., Attention Is All You Need, 2017.','https://arxiv.org/abs/1706.03762'),
 ('[5] P. Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, 2020.','https://arxiv.org/abs/2005.11401'),
 ('[6] Node.js, SQLite API documentation.','https://nodejs.org/api/sqlite.html'),
 ('[7] WhatsApp Business Automation local demo source, shared business interfaces, archived captures and 25-test run, inspected November 4, 2026.',''),
 ('[8] Mozilla, Geolocation: watchPosition(), MDN Web Docs.','https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/watchPosition'),
 ('[9] React, Learn React; Vite, Getting Started.','https://react.dev/learn'),
 ('[10] Zod, Schema validation documentation.','https://zod.dev/')]
for label,url in refs:
 txt=e(label)
 if url:txt+=' [Online]. Available: <link href="'+url+'">'+e(url)+'</link>. [Accessed: November 4, 2026].'
 t.p(txt,small=True)
t.finish()

# Exact structural validation against the supplied 53-page reference.
assert t.n==53,t.n
reader=PdfReader(str(OUT));assert len(reader.pages)==53
text='\n'.join(page.extract_text() or '' for page in reader.pages)
for term in ['4VV23IS123','4VV24IS414','4VV24IS413','Prof. R Kasturi Rangan','Generative AI','2026-27']:
 assert term in text,term
assert 'Moped Momos' not in text and '2025-26' not in text and 'APPENDIX' not in text
for label,logical in toc1+toc2:
 if label[0].isdigit():
  assert any(s==label and p==logical for s,p in t.sections),(label,logical)
boundaries={6:'INTRODUCTION',9:'EXISTING SYSTEM',12:'SYSTEM ANALYSIS AND DESIGN',19:'SYSTEM DEVELOPMENT',27:'TESTING AND VALIDATION',32:'RESULTS AND DISCUSSION',35:'CODE SNIPPETS',43:'SNAPSHOTS',48:'CONCLUSION',50:'FUTURE ENHANCEMENTS',52:'BIBLIOGRAPHY'}
for physical,label in boundaries.items():assert label in reader.pages[physical-1].extract_text()
(WORK/'reference-matched-text.txt').write_text(text,encoding='utf8')
(WORK/'reference-matched-layout.json').write_text(json.dumps(t.log,indent=2))
render=WORK/'reference-matched-render';render.mkdir(exist_ok=True)
doc=pdfium.PdfDocument(str(OUT))
for i,page in enumerate(doc):page.render(scale=1.25).to_pil().save(render/f'page-{i+1:02d}.png')
for start in range(0,len(doc),12):
 sheet=PILImage.new('RGB',(1200,1275),'#dfe3e6');draw=ImageDraw.Draw(sheet)
 for j in range(start,min(start+12,len(doc))):
  im=PILImage.open(render/f'page-{j+1:02d}.png').convert('RGB');im.thumbnail((280,392))
  x=(j-start)%4*300+10;y=(j-start)//4*425+10;sheet.paste(im,(x,y));draw.text((x,y+395),str(j+1),fill='black')
 sheet.save(WORK/f'reference-matched-sheet-{start//12+1}.png')
print(json.dumps({'pdf':str(OUT),'pages':len(reader.pages),'words':len(text.split()),'bytes':OUT.stat().st_size,'layout':t.log},indent=2))
