import json,secrets,threading,os,random
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
Q=[('Name something people forget when leaving home.','Keys:35,Phone:30,Wallet:16,Glasses:10,Lunch:6,Umbrella:3'),('Name something you find in a kitchen.','Fridge:30,Stove:25,Plates:17,Knives:12,Microwave:10,Kettle:6'),('Name something people do before sleeping.','Brush teeth:30,Check phone:25,Shower:17,Watch TV:12,Read:10,Pray:6'),('Name a reason someone might be late.','Traffic:40,Overslept:25,Car trouble:15,Lost keys:9,Weather:6,Wrong directions:5'),('Name something you take to the beach.','Towel:30,Sunscreen:25,Swimsuit:20,Water:12,Sunglasses:8,Umbrella:5'),('Name something children dislike eating.','Broccoli:32,Spinach:23,Fish:17,Peas:12,Onions:10,Beans:6'),('Name something you do at an airport.','Check in:28,Wait:25,Security:20,Shop:12,Eat:10,Board:5'),('Name something people lose in a sofa.','Remote:32,Coins:25,Phone:18,Keys:12,Snacks:8,Pen:5'),('Name something you buy for a birthday.','Cake:35,Gift:30,Balloons:15,Card:10,Candles:6,Flowers:4'),('Name something that makes a loud noise.','Thunder:30,Fireworks:24,Car horn:18,Alarm:13,Dog:9,Drums:6'),('Name something people do on vacation.','Swim:28,Sightsee:25,Relax:20,Shop:12,Eat:10,Take photos:5'),('Name something you see in a living room.','Sofa:35,TV:28,Table:15,Carpet:10,Lamp:8,Clock:4'),('Name something people order for delivery.','Pizza:36,Burgers:24,Chicken:16,Sushi:10,Groceries:8,Dessert:6'),('Name something you wear in winter.','Coat:35,Sweater:25,Scarf:15,Gloves:12,Boots:8,Hat:5'),('Name something you might find in a school bag.','Books:30,Pencils:25,Notebook:18,Lunch:12,Water bottle:10,Eraser:5')]
Q=[(q,[(a.split(':')[0],int(a.split(':')[1])) for a in s.split(',')]) for q,s in Q]
rooms={}; lock=threading.RLock()
class H(BaseHTTPRequestHandler):
 def sendj(self,x,status=200):
  b=json.dumps(x).encode(); self.send_response(status); self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.path.split('?')[0]=='/':
   self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(Path(__file__).with_name('index.html').read_bytes());return
  self.sendj({'error':'Not found'},404)
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length',0));assert 0<n<16000,'Invalid request'; d=json.loads(self.rfile.read(n)); a=d['action']; token=d.get('token','');code=d.get('code','').upper()
   with lock:
    if a=='create':
     assert len(rooms)<500,'Server room limit';code=secrets.token_hex(3).upper();token=secrets.token_urlsafe(24);rooms[code]={'host':token,'players':{},'order':random.sample(range(len(Q)),len(Q)),'round':0,'revealed':[],'scores':[0,0],'bank':0,'strikes':0,'buzz':None,'active':0,'phase':'lobby','guesses':[]};return self.sendj({'code':code,'token':token})
    assert code in rooms,'Room not found';r=rooms[code]; host=token==r['host']; p=r['players'].get(token);q,answers=Q[r['order'][r['round']]];mult=min(3,1+r['round']//2)
    if a=='join':
     assert len(r['players'])<30,'Room full';token=secrets.token_urlsafe(20);r['players'][token]={'name':str(d['name'])[:24],'team':int(d['team'])%2};return self.sendj({'token':token})
    if a=='state':
     s={k:v for k,v in r.items() if k not in ['host','players','order','guesses']};s.update(question=q if r['phase']!='lobby' else 'Waiting for the host',answers=[{'text':v if i in r['revealed'] or host else '', 'points':pt if i in r['revealed'] or host else 0,'shown':i in r['revealed']} for i,(v,pt) in enumerate(answers)],players=list(r['players'].values()),mult=mult,me=p,guesses=r['guesses'] if host else []);return self.sendj(s)
    if a in ['buzz','guess']:
     assert p and r['phase']=='play','Not playing'
     if a=='buzz' and r['buzz'] is None:r['buzz']=p.copy()
     if a=='guess' and len(r['guesses'])<100:r['guesses'].append(dict(p,answer=str(d['answer'])[:120]))
    else:
     assert host,'Host only'
     if a=='start' and r['phase']=='lobby':r['phase']='play'
     elif a=='reveal':
      i=int(d['index']);assert r['phase']=='play' and 0<=i<len(answers),'Invalid answer'
      if i not in r['revealed']:r['revealed'].append(i);r['bank']+=answers[i][1]*mult
     elif a=='strike' and r['phase']=='play':r['strikes']=min(3,r['strikes']+1)
     elif a=='resetbuzz':r['buzz']=None
     elif a=='active':r['active']=int(d['team'])%2
     elif a=='award' and r['phase']=='play':r['scores'][int(d['team'])%2]+=r['bank'];r['bank']=0;r['phase']='awarded';r['revealed']=list(range(len(answers)))
     elif a=='next' and r['phase']=='awarded':
      if r['round']+1>=len(Q):r['phase']='finished'
      else:r.update(round=r['round']+1,revealed=[],bank=0,strikes=0,buzz=None,guesses=[],phase='play',active=1-r['active'])
     elif a=='finish':r['phase']='finished'
    self.sendj({'ok':True})
  except Exception as e:self.sendj({'error':str(e)},400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),H).serve_forever()
