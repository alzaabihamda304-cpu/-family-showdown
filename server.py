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
import time
EXTRA=[["Food","الطعام","Name a popular pizza topping","اذكر إضافة شائعة للبيتزا","Cheese,Pepperoni,Mushrooms,Olives,Chicken,Peppers","جبن,بيبروني,فطر,زيتون,دجاج,فلفل"],["Animals","الحيوانات","Name an animal people keep as a pet","اذكر حيواناً يربيه الناس في المنزل","Cat,Dog,Fish,Bird,Rabbit,Hamster","قط,كلب,سمك,طائر,أرنب,هامستر"],["Sports","الرياضة","Name a sport played with a ball","اذكر رياضة تستخدم الكرة","Football,Basketball,Tennis,Volleyball,Cricket,Table tennis","كرة القدم,كرة السلة,التنس,الكرة الطائرة,الكريكيت,تنس الطاولة"],["Travel","السفر","Name something packed in a suitcase","اذكر شيئاً يوضع في حقيبة السفر","Clothes,Shoes,Toothbrush,Charger,Perfume,Passport","ملابس,أحذية,فرشاة أسنان,شاحن,عطر,جواز سفر"],["Technology","التكنولوجيا","Name something people use a phone for","اذكر استخداماً للهاتف","Calls,Messages,Photos,Social media,Games,Maps","المكالمات,الرسائل,التصوير,التواصل الاجتماعي,الألعاب,الخرائط"],["Entertainment","الترفيه","Name something found at a cinema","اذكر شيئاً تجده في السينما","Popcorn,Screen,Seats,Drinks,Tickets,Speakers","فشار,شاشة,مقاعد,مشروبات,تذاكر,سماعات"],["Nature","الطبيعة","Name something seen in the sky","اذكر شيئاً تراه في السماء","Sun,Clouds,Moon,Stars,Birds,Airplane","شمس,غيوم,قمر,نجوم,طيور,طائرة"],["Family","العائلة","Name something families do together","اذكر نشاطاً تفعله العائلة معاً","Eat,Watch TV,Travel,Play games,Shop,Visit relatives","الأكل,مشاهدة التلفاز,السفر,الألعاب,التسوق,زيارة الأقارب"],["Food","الطعام","Name a fruit used in juice","اذكر فاكهة تستخدم في العصير","Orange,Mango,Apple,Strawberry,Pineapple,Lemon","برتقال,مانجو,تفاح,فراولة,أناناس,ليمون"],["School","المدرسة","Name a school subject","اذكر مادة مدرسية","Math,English,Science,Arabic,History,Art","رياضيات,إنجليزية,علوم,عربية,تاريخ,فن"],["Animals","الحيوانات","Name an animal at a zoo","اذكر حيواناً في حديقة الحيوان","Lion,Elephant,Monkey,Giraffe,Tiger,Zebra","أسد,فيل,قرد,زرافة,نمر,حمار وحشي"],["Sports","الرياضة","Name something in a gym","اذكر شيئاً في النادي الرياضي","Weights,Treadmill,Exercise bike,Mat,Mirror,Bench","أوزان,جهاز مشي,دراجة,حصيرة,مرآة,مقعد"],["Everyday","الحياة اليومية","Name something people clean every day","اذكر شيئاً ينظفه الناس يومياً","Teeth,Dishes,Hands,Floor,Kitchen,Face","أسنان,أطباق,يدين,أرضية,مطبخ,وجه"],["Travel","السفر","Name something found in a hotel room","اذكر شيئاً في غرفة الفندق","Bed,TV,Towels,Telephone,Mirror,Safe","سرير,تلفاز,مناشف,هاتف,مرآة,خزنة"],["Technology","التكنولوجيا","Name something that needs charging","اذكر شيئاً يحتاج إلى الشحن","Phone,Laptop,Tablet,Watch,Headphones,Power bank","هاتف,حاسوب,جهاز لوحي,ساعة,سماعات,بطارية متنقلة"],["Entertainment","الترفيه","Name a type of music","اذكر نوعاً من الموسيقى","Pop,Rock,Rap,Jazz,Classical,Country","بوب,روك,راب,جاز,كلاسيكية,كانتري"],["Nature","الطبيعة","Name something found in a garden","اذكر شيئاً في الحديقة","Flowers,Grass,Trees,Insects,Soil,Bench","زهور,عشب,أشجار,حشرات,تربة,مقعد"],["Family","العائلة","Name a reason to celebrate","اذكر سبباً للاحتفال","Birthday,Wedding,Graduation,New baby,Eid,Promotion","عيد ميلاد,زفاف,تخرج,مولود,عيد,ترقية"],["Food","الطعام","Name a popular breakfast food","اذكر طعاماً شائعاً في الإفطار","Eggs,Bread,Cereal,Cheese,Pancakes,Yogurt","بيض,خبز,حبوب إفطار,جبن,بان كيك,زبادي"],["School","المدرسة","Name something a teacher uses","اذكر شيئاً يستخدمه المعلم","Board,Pen,Book,Computer,Marker,Paper","سبورة,قلم,كتاب,حاسوب,قلم سبورة,ورق"],["Egypt & Gulf","مصر والخليج","Name a food served at a family gathering","اذكر طعاماً يقدم في تجمع عائلي","Rice,Chicken,Meat,Salad,Bread,Dessert","أرز,دجاج,لحم,سلطة,خبز,حلويات"],["Egypt & Gulf","مصر والخليج","Name something served to guests","اذكر شيئاً يقدم للضيوف","Tea,Coffee,Water,Dates,Sweets,Juice","شاي,قهوة,ماء,تمر,حلويات,عصير"],["Everyday","الحياة اليومية","Name something people do when bored","اذكر شيئاً يفعله الناس عند الملل","Use phone,Watch TV,Sleep,Eat,Play games,Read","استخدام الهاتف,مشاهدة التلفاز,النوم,الأكل,اللعب,القراءة"],["Animals","الحيوانات","Name an animal that can fly","اذكر حيواناً يستطيع الطيران","Pigeon,Eagle,Parrot,Owl,Bat,Butterfly","حمامة,نسر,ببغاء,بومة,خفاش,فراشة"],["Sports","الرياضة","Name something worn during exercise","اذكر شيئاً يرتدى أثناء الرياضة","Sneakers,T-shirt,Shorts,Tracksuit,Socks,Cap","حذاء رياضي,قميص,شورت,بدلة رياضية,جوارب,قبعة"],["Travel","السفر","Name a way to travel between cities","اذكر وسيلة للسفر بين المدن","Car,Plane,Train,Bus,Taxi,Boat","سيارة,طائرة,قطار,حافلة,تاكسي,قارب"],["Technology","التكنولوجيا","Name something found on a computer desk","اذكر شيئاً على مكتب الحاسوب","Keyboard,Mouse,Monitor,Headphones,Notebook,Charger","لوحة مفاتيح,فأرة,شاشة,سماعات,دفتر,شاحن"],["Entertainment","الترفيه","Name a type of movie","اذكر نوعاً من الأفلام","Comedy,Action,Horror,Romance,Animation,Drama","كوميديا,أكشن,رعب,رومانسية,رسوم متحركة,دراما"],["Nature","الطبيعة","Name something associated with rain","اذكر شيئاً يرتبط بالمطر","Umbrella,Clouds,Puddles,Raincoat,Thunder,Rainbow","مظلة,غيوم,برك ماء,معطف مطر,رعد,قوس قزح"],["Family","العائلة","Name something people give as a gift","اذكر شيئاً يقدمه الناس كهدية","Money,Perfume,Flowers,Chocolate,Clothes,Jewelry","مال,عطر,زهور,شوكولاتة,ملابس,مجوهرات"],["Food","الطعام","Name a flavor of ice cream","اذكر نكهة آيس كريم","Chocolate,Vanilla,Strawberry,Mango,Pistachio,Caramel","شوكولاتة,فانيلا,فراولة,مانجو,فستق,كراميل"],["School","المدرسة","Name something students do at break time","اذكر شيئاً يفعله الطلاب في الاستراحة","Eat,Play,Talk,Drink,Walk,Study","الأكل,اللعب,الحديث,الشرب,المشي,الدراسة"],["Egypt & Gulf","مصر والخليج","Name something associated with Ramadan","اذكر شيئاً يرتبط برمضان","Fasting,Iftar,Lanterns,Dates,Prayer,Suhoor","الصيام,الإفطار,الفوانيس,التمر,الصلاة,السحور"],["Everyday","الحياة اليومية","Name something you find in a bathroom","اذكر شيئاً تجده في الحمام","Soap,Toothbrush,Towel,Mirror,Shampoo,Toilet paper","صابون,فرشاة أسنان,منشفة,مرآة,شامبو,ورق حمام"],["Animals","الحيوانات","Name an animal that lives in water","اذكر حيواناً يعيش في الماء","Fish,Shark,Dolphin,Whale,Octopus,Turtle","سمك,قرش,دلفين,حوت,أخطبوط,سلحفاة"]]
CATS=[('Everyday','الحياة اليومية'),('Food','الطعام'),('Everyday','الحياة اليومية'),('Everyday','الحياة اليومية'),('Travel','السفر'),('Food','الطعام'),('Travel','السفر'),('Family','العائلة'),('Family','العائلة'),('Nature','الطبيعة'),('Travel','السفر'),('Family','العائلة'),('Food','الطعام'),('Everyday','الحياة اليومية'),('School','المدرسة')]
for i,(ce,ca,qe,qa,ae,aa) in enumerate(EXTRA):
 weights=[[35,25,17,11,8,4],[30,24,19,13,9,5],[32,26,16,12,9,5]][i%3]
 Q.append((qe,list(zip(ae.split(','),weights))));QA.append((qa,list(zip(aa.split(','),weights))));CATS.append((ce,ca))
COLORS=['purple','green','orange','blue','red','black','pink','yellow']
rooms={};lock=threading.RLock()
def order():
 groups={}
 for i,c in enumerate(CATS):groups.setdefault(c[0],[]).append(i)
 for g in groups.values():random.shuffle(g)
 out=[]
 while any(groups.values()):
  keys=[k for k,v in groups.items() if v];random.shuffle(keys)
  for k in keys:out.append(groups[k].pop())
 return out
def public(p):return dict(p)
def reopen(r):
 r['active']=None;r['buzz']=None
 if len(r['revealed'])==6 or len(r['blocked'])>=len(r['players']):r['phase']='result';r['revealed']=list(range(6))
 else:r['phase']='face'
def advance(r):
 if r['round']+1>=r['limit']:r['phase']='done';return
 r.update(round=r['round']+1,phase='face',revealed=[],blocked=[],buzz=None,active=None)
class H(BaseHTTPRequestHandler):
 def sendj(self,x,status=200):
  b=json.dumps(x,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.path.split('?')[0]=='/':
   b=Path(__file__).with_name('index.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b);return
  if self.path=='/health':return self.sendj({'ok':True,'version':3,'questions':len(Q)})
  self.sendj({'error':'Not found'},404)
 def do_POST(self):
  try:
   assert self.path=='/api','Invalid endpoint';n=int(self.headers.get('Content-Length',0));assert 0<n<16000,'Invalid request';d=json.loads(self.rfile.read(n));a=d['action'];token=str(d.get('token',''));code=str(d.get('code',''))
   with lock:
    if a=='create':
     for c in list(rooms):
      if time.time()-rooms[c]['touched']>21600:del rooms[c]
     assert len(rooms)<500,'Room limit';code=str(secrets.randbelow(9000)+1000)
     while code in rooms:code=str(secrets.randbelow(9000)+1000)
     token=secrets.token_urlsafe(24);rooms[code]=dict(host=token,players={},lang='ar' if d.get('lang')=='ar' else 'en',order=order(),round=0,limit=max(5,min(50,int(d.get('limit',10)))),phase='lobby',revealed=[],blocked=[],buzz=None,active=None,rev=0,event='',touched=time.time());return self.sendj(dict(code=code,token=token))
    assert code in rooms,'Room not found / الغرفة غير موجودة';r=rooms[code];r['touched']=time.time();host=secrets.compare_digest(token,r['host']);p=r['players'].get(token);idx=r['order'][r['round']];q,answers=(QA if r['lang']=='ar' else Q)[idx]
    if a=='join':
     assert r['phase']=='lobby','Game already started';assert len(r['players'])<len(COLORS),'Room full';color=d.get('color');assert color in COLORS,'Choose a color';assert color not in [v['color'] for v in r['players'].values()],'Color already taken';t=secrets.token_urlsafe(24);r['players'][t]=dict(name=str(d.get('name','Player'))[:24],color=color,score=0);r['rev']+=1;return self.sendj(dict(token=t))
    if a=='state':
     visible=r['phase'] not in ('lobby','done');return self.sendj(dict(lang=r['lang'],phase=r['phase'],round=r['round'],limit=r['limit'],rev=r['rev'],event=r['event'],players=list(r['players'].values()),me=p,active=r['active'],buzz=r['buzz'],blocked=r['blocked'],revealed=r['revealed'],category=CATS[idx][r['lang']=='ar'] if visible else '',question=q if visible else '',answers=[dict(text=v if host or (visible and i in r['revealed']) else '',points=pt if host or (visible and i in r['revealed']) else 0,shown=visible and i in r['revealed']) for i,(v,pt) in enumerate(answers)],version=3))
    if a=='buzz':
     assert p and r['phase']=='face' and p['color'] not in r['blocked'],'Buzzer closed'
     r.update(buzz=p['color'],active=p['color'],phase='play',event='buzz',rev=r['rev']+1);return self.sendj({'ok':True})
    assert host,'Host only';assert d.get('rev')==r['rev'],'State changed; retry'
    if a=='start' and r['phase']=='lobby':
     assert len(r['players'])>=2,'Need two players';r['phase']='face';r['event']='start'
    elif a=='reveal' and r['phase']=='play':
     i=int(d['index']);assert 0<=i<6 and i not in r['revealed'],'Invalid answer';r['revealed'].append(i);next(v for v in r['players'].values() if v['color']==r['active'])['score']+=answers[i][1];r['event']='correct';r['blocked']=[];reopen(r)
    elif a=='strike' and r['phase']=='play':
     r['blocked'].append(r['active']);r['event']='wrong';reopen(r)
    elif a=='skip' and r['phase'] in ('face','play'):
     r['phase']='result';r['revealed']=list(range(6));r['active']=None;r['buzz']=None;r['event']='start'
    elif a=='next' and r['phase']=='result':advance(r);r['event']='start'
    elif a=='finish' and r['phase']!='lobby':r['phase']='done';r['event']='start'
    else:raise ValueError('Action unavailable')
    r['rev']+=1;return self.sendj({'ok':True})
  except Exception as e:return self.sendj({'error':str(e)},400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),H).serve_forever()
