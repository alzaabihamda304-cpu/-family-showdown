import json,secrets,threading,os,random
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
Q=[('Name something people forget when leaving home.','Keys:35,Phone:30,Wallet:16,Glasses:10,Lunch:6,Umbrella:3'),('Name something you find in a kitchen.','Fridge:30,Stove:25,Plates:17,Knives:12,Microwave:10,Kettle:6'),('Name something people do before sleeping.','Brush teeth:30,Check phone:25,Shower:17,Watch TV:12,Read:10,Pray:6'),('Name a reason someone might be late.','Traffic:40,Overslept:25,Car trouble:15,Lost keys:9,Weather:6,Wrong directions:5'),('Name something you take to the beach.','Towel:30,Sunscreen:25,Swimsuit:20,Water:12,Sunglasses:8,Umbrella:5'),('Name something children dislike eating.','Broccoli:32,Spinach:23,Fish:17,Peas:12,Onions:10,Beans:6'),('Name something you do at an airport.','Check in:28,Wait:25,Security:20,Shop:12,Eat:10,Board:5'),('Name something people lose in a sofa.','Remote:32,Coins:25,Phone:18,Keys:12,Snacks:8,Pen:5'),('Name something you buy for a birthday.','Cake:35,Gift:30,Balloons:15,Card:10,Candles:6,Flowers:4'),('Name something that makes a loud noise.','Thunder:30,Fireworks:24,Car horn:18,Alarm:13,Dog:9,Drums:6'),('Name something people do on vacation.','Swim:28,Sightsee:25,Relax:20,Shop:12,Eat:10,Take photos:5'),('Name something you see in a living room.','Sofa:35,TV:28,Table:15,Carpet:10,Lamp:8,Clock:4'),('Name something people order for delivery.','Pizza:36,Burgers:24,Chicken:16,Sushi:10,Groceries:8,Dessert:6'),('Name something you wear in winter.','Coat:35,Sweater:25,Scarf:15,Gloves:12,Boots:8,Hat:5'),('Name something you might find in a school bag.','Books:30,Pencils:25,Notebook:18,Lunch:12,Water bottle:10,Eraser:5')]
Q=[(q,[(a.split(':')[0],int(a.split(':')[1])) for a in s.split(',')]) for q,s in Q]
AR=[
('اذكر شيئاً ينساه الناس عند الخروج من المنزل','المفاتيح,الهاتف,المحفظة,النظارة,الغداء,المظلة'),
('اذكر شيئاً تجده في المطبخ','الثلاجة,الموقد,الأطباق,السكاكين,الميكروويف,الغلاية'),
('اذكر شيئاً يفعله الناس قبل النوم','تنظيف الأسنان,تصفح الهاتف,الاستحمام,مشاهدة التلفاز,القراءة,الصلاة'),
('اذكر سبباً للتأخر','الازدحام,النوم الزائد,عطل السيارة,ضياع المفاتيح,الطقس,الطريق الخطأ'),
('اذكر شيئاً تأخذه إلى الشاطئ','منشفة,واقي الشمس,ملابس السباحة,ماء,نظارة شمسية,مظلة'),
('اذكر طعاماً لا يحبه الأطفال','بروكلي,سبانخ,سمك,بازلاء,بصل,فاصوليا'),
('اذكر شيئاً تفعله في المطار','تسجيل السفر,الانتظار,التفتيش,التسوق,الأكل,الصعود للطائرة'),
('اذكر شيئاً يضيع بين وسائد الأريكة','جهاز التحكم,نقود,هاتف,مفاتيح,وجبات خفيفة,قلم'),
('اذكر شيئاً تشتريه لعيد ميلاد','كعكة,هدية,بالونات,بطاقة,شموع,زهور'),
('اذكر شيئاً يصدر صوتاً عالياً','الرعد,الألعاب النارية,بوق السيارة,المنبه,الكلب,الطبول'),
('اذكر شيئاً تفعله في الإجازة','السباحة,زيارة المعالم,الاسترخاء,التسوق,الأكل,التصوير'),
('اذكر شيئاً في غرفة المعيشة','أريكة,تلفاز,طاولة,سجادة,مصباح,ساعة'),
('اذكر شيئاً تطلب توصيله للمنزل','بيتزا,برغر,دجاج,سوشي,بقالة,حلويات'),
('اذكر شيئاً ترتديه في الشتاء','معطف,سترة,وشاح,قفازات,حذاء شتوي,قبعة'),
('اذكر شيئاً في حقيبة المدرسة','كتب,أقلام,دفتر,غداء,زجاجة ماء,ممحاة')]
QA=[(q,list(zip(a.split(','),[p for _,p in Q[i][1]]))) for i,(q,a) in enumerate(AR)]
rooms={};lock=threading.RLock()
def deck(r):return QA if r['lang']=='ar' else Q
def current(r):return deck(r)[r['order'][r['round'] if r['phase'] not in ('fast','done') else 5+r['fi']]]
def settle(r,team):
 r['scores'][team]+=r['bank'];r['bank']=0;r['revealed']=list(range(6));r['phase']='result';r['winner']=team;r['buzz']=None
def next_round(r):
 if r['round']==4:
  r.update(phase='fast',fi=0,fp=0,fastscores=[],fastchoices=[],deadline=0);return
 r.update(round=r['round']+1,phase='face',revealed=[],strikes=0,bank=0,buzz=None,active=None)
class H(BaseHTTPRequestHandler):
 def sendj(self,x,status=200):
  b=json.dumps(x,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.path.split('?')[0]=='/':
   b=Path(__file__).with_name('index.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b);return
  if self.path=='/health':return self.sendj({'ok':True,'version':2})
  self.sendj({'error':'Not found'},404)
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length',0));assert 0<n<16000,'Invalid request';d=json.loads(self.rfile.read(n));a=d['action'];token=d.get('token','');code=str(d.get('code',''))
   with lock:
    if a=='create':
     assert len(rooms)<500,'Room limit';code=str(secrets.randbelow(9000)+1000)
     while code in rooms:code=str(secrets.randbelow(9000)+1000)
     token=secrets.token_urlsafe(24);rooms[code]=dict(host=token,players={},lang='ar' if d.get('lang')=='ar' else 'en',order=random.sample(range(len(Q)),10),round=0,phase='lobby',revealed=[],scores=[0,0],bank=0,strikes=0,buzz=None,active=None,winner=None,fi=0,fp=0,fastscores=[],fastchoices=[],deadline=0,rev=0,event='');return self.sendj(dict(code=code,token=token))
    assert code in rooms,'Room not found / الغرفة غير موجودة';r=rooms[code];host=secrets.compare_digest(str(token),r['host']);p=r['players'].get(token);q,answers=current(r);mult=[1,1,2,2,3][r['round']]
    if a=='join':
     assert r['phase']=='lobby','Game already started';assert len(r['players'])<30,'Room full';t=secrets.token_urlsafe(24);r['players'][t]=dict(name=str(d.get('name','Player'))[:24],team=int(d.get('team',0))%2);return self.sendj(dict(token=t))
    if a=='state':
     s={k:v for k,v in r.items() if k not in ('host','players','order','fastchoices','fastscores')};fast=r['phase'] in ('fast','done');visible=r['phase'] not in ('lobby','fast','done');s.update(question=q if visible or (fast and host) else '',answers=[dict(text=v if host or (visible and i in r['revealed']) else '',points=pt if host or (visible and i in r['revealed']) else 0,shown=visible and i in r['revealed']) for i,(v,pt) in enumerate(answers)],players=list(r['players'].values()),me=p,mult=mult,fasttotal=sum(r['fastscores']) if host or r['phase']=='done' else 0,fastchoices=r['fastchoices'] if host else [],version=2);return self.sendj(s)
    if a=='buzz':
     assert p and r['phase']=='face','Buzzer closed'
     if r['buzz'] is None:r.update(buzz=p.copy(),active=p['team'],phase='play',event='buzz',rev=r['rev']+1)
     return self.sendj({'ok':True})
    assert host,'Host only';assert d.get('rev')==r['rev'],'State changed; retry'
    if a=='start' and r['phase']=='lobby':r['phase']='face';r['event']='start'
    elif a=='reveal' and r['phase'] in ('play','steal'):
     i=int(d['index']);assert 0<=i<6 and i not in r['revealed'],'Invalid answer';r['revealed'].append(i);r['bank']+=answers[i][1]*mult;r['event']='correct'
     if r['phase']=='steal':settle(r,1-r['active'])
     elif len(r['revealed'])==6:settle(r,r['active'])
    elif a=='strike' and r['phase'] in ('play','steal'):
     r['event']='wrong'
     if r['phase']=='steal':settle(r,r['active'])
     else:
      r['strikes']+=1
      if r['strikes']==3:r['phase']='steal'
    elif a=='next' and r['phase']=='result':next_round(r);r['event']='start'
    elif a=='faststart' and r['phase']=='fast' and not r['deadline']:
     import time
     r['deadline']=time.time()+(20 if r['fp']==0 else 25);r['event']='start'
    elif a=='fastanswer' and r['phase']=='fast' and r['deadline']:
     i=int(d['index']);assert -1<=i<6,'Invalid answer'
     if r['fp']==1 and i>=0 and r['fastchoices'][r['fi']]==i:i=-1
     r['fastchoices'].append(i);r['fastscores'].append(answers[i][1] if i>=0 else 0);r['event']='correct' if i>=0 else 'wrong'
     if r['fi']==4:
      if r['fp']==1:r['phase']='done'
      else:r.update(fp=1,fi=0,deadline=0)
     else:r['fi']+=1
    else:raise ValueError('Action unavailable')
    r['rev']+=1;return self.sendj({'ok':True})
  except Exception as e:return self.sendj({'error':str(e)},400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),H).serve_forever()
