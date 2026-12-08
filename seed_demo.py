"""Create a separate presentation database; never overwrite an existing file."""
import os, sys, json, random
from pathlib import Path
from datetime import date,timedelta
p=Path(__file__).with_name('qa_presentation.db')
if p.exists(): sys.exit('Presentation DB already exists; not overwritten.')
os.environ['QA_DB_PATH']=str(p)
from db import init_db, connect, create_user
init_db()
for role,name in [('admin','시연 관리자'),('manager','시연 승인권자'),('user','시연 검사 담당')]: create_user(role,name,'demo1234')
today=date.today(); rng=random.Random(42)
products=[('DEMO-01','산업용 제어모듈'),('DEMO-02','전원변환 모듈'),('DEMO-03','센서 인터페이스'),('DEMO-04','신호처리 모듈')]
rule=[dict(key='output',label='출력 전압',kind='range',min=4.75,max=5.25,unit='V')]
records=[]; defects=[]; dates=[]
with connect() as c:
 c.execute("UPDATE users SET role='manager' WHERE username='manager'")
 for t in ['bom','production_plans','erp_items']: c.execute('DELETE FROM '+t)
 for code,name in products:
  c.execute('INSERT INTO standards VALUES(?,?,?)',(code,'01',json.dumps(rule,ensure_ascii=False)))
  c.execute('INSERT INTO erp_items(code,name,item_type,stock,safety_stock) VALUES(?,?,?,?,?)',(code,name,'완제품',12,5))
 for i,(name,days) in enumerate([('오실로스코프',85),('멀티미터',12),('전원공급기',-3),('전자부하',48),('절연저항계',7),('온도 기록계',120)],1):
  c.execute('INSERT INTO equipment VALUES(?,?,?,?,?)',(f'QA-{i:03}',name,f'EQ-DEMO-{i:03}',str(today+timedelta(days=days-365)),str(today+timedelta(days=days))))
 months=[]
 for offset in range(5,-1,-1):
  y,m=divmod(today.year*12+today.month-1-offset,12); months.append(date(y,m+1,1))
 idx=0
 for j,m in enumerate(months):
  n=16 if j<5 else 24; ngset=set(range([4,3,4,2,2,3][j]))
  for k in range(n):
   idx+=1; day=m+timedelta(days=min(k, (today-m).days if j==5 else 25)); bad=k in ngset; code,name=products[0 if bad else k%4]; sn=f'SN-{idx:03}'; result='불합격' if bad else '합격'; state='승인대기' if j==5 and k<5 else '검토완료' if j==5 and k<8 else '승인완료'; val=5.38 if bad else round(rng.uniform(4.85,5.15),2); details=[dict(label='출력 전압',criteria='4.75 ~ 5.25 V',value=str(val),verdict=result)]; qty=10; ng=1 if bad else 0
   iid=c.execute('INSERT INTO inspections(inspection_date,inspection_type,item_code,item_name,supplier,lot,qty,sample_qty,result,note,details_json,created_by,defect_qty,standard_rev,serial_no,equipment_id,approval_status,reviewed_by,approved_by,approved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(str(day),'출하검사',code,name,'가상 협력사 '+str(k%3+1),f'LOT-{day:%y%m}-{k//4+1}',qty,qty,result,'발표용 가상 데이터',json.dumps(details,ensure_ascii=False),'시연 검사 담당',ng,'01',sn,'QA-001',state,'시연 승인권자' if state!='승인대기' else '', '시연 승인권자' if state=='승인완료' else '',str(day) if state=='승인완료' else '')).lastrowid
   records.append([code,sn,result,state]); dates.append(str(day))
   if bad:
    status='완료' if j<5 else ['조치중','확인대기','접수'][k]; action='재작업 및 재검사 확인' if status=='완료' else '출력 전압 재측정 및 원인 확인' if status!='접수' else ''
    did=c.execute('INSERT INTO defects(defect_date,source,item_code,item_name,issue,qty,status,owner,due_date,action,source_inspection_id,created_by,closed_by,closed_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(str(day),'검사자동연계',code,name,'자동검사 NG: 출력 전압',ng,status,'시연 검사 담당',str(day+timedelta(days=7)),action,iid,'시연 검사 담당','시연 승인권자' if status=='완료' else '',str(day+timedelta(days=2)) if status=='완료' else '')).lastrowid
    c.execute('INSERT INTO defect_history(defect_id,created_at,actor,status,action) VALUES(?,?,?,?,?)',(did,str(day),'시연 검사 담당','접수','검사 자동 연계'))
    if status!='접수': c.execute('INSERT INTO defect_history(defect_id,created_at,actor,status,action) VALUES(?,?,?,?,?)',(did,str(day),'시연 승인권자' if status=='완료' else '시연 검사 담당',status,action))
    defects.append([f'NCR-{did:03}',code,'전압 기준 이탈',status])
 tasks=[]; deliveries=[]; inventory=[]
 for i,(offset,cat,title) in enumerate([(-2,'불량조치','출력 전압 원인분석'),(0,'검사','출하검사 성적서 검토'),(0,'회의','주간 품질회의'),(1,'교정','멀티미터 교정 의뢰'),(2,'문서','검사 기준서 검토'),(3,'납품','제어모듈 납품 준비'),(5,'검사','센서 모듈 수락검사'),(8,'회신대기','협력사 개선대책 회신'),(12,'납품','전원모듈 납품')]):
  d=str(today+timedelta(days=offset)); c.execute('INSERT INTO tasks(due_date,due_time,category,title,status,note,alarm_enabled,visibility,owner_user_id,owner_name) VALUES(?,?,?,?,?,?,?,?,?,?)',(d,'10:00',cat,title,'진행','발표용 가상 일정',0,'public',1,'시연 관리자')); tasks.append([d,title,'공용','진행'])
 for i,(offset,progress,proc) in enumerate([(2,80,'출하검사'),(5,50,'2차전원검사'),(9,65,'ESS시험'),(14,25,'자재준비'),(20,10,'자재준비'),(-4,100,'납품완료')]):
  code,name=products[i%4]; d=str(today+timedelta(days=offset)); c.execute('INSERT INTO deliveries(due_date,customer,project,item_code,item_name,qty,process,progress,status,note) VALUES(?,?,?,?,?,?,?,?,?,?)',(d,'가상 고객사 '+str(i%3+1),'DEMO',code,name,20+i*5,proc,progress,'완료' if progress==100 else '진행중','발표용')); deliveries.append([code,d,proc,f'{progress}%'])
 for i,(name,stock,safety) in enumerate([('회로카드',120,50),('커넥터',20,30),('방열패드',45,30),('케이스',12,20),('체결볼트',240,100),('하네스',60,25)],1):
  code=f'MAT-{i:03}'; c.execute('INSERT INTO erp_items(code,name,stock,safety_stock) VALUES(?,?,?,?)',(code,name,stock,safety)); inventory.append([name,stock,safety]);
  for product,_ in products: c.execute('INSERT INTO bom(product_code,material_code,qty) VALUES(?,?,?)',(product,code,4 if i==5 else 1))
 for code,_ in products: c.execute('INSERT INTO production_plans(product_code,qty,due_date) VALUES(?,?,?)',(code,20,str(today+timedelta(days=10))))
 for r in records[-12:]: c.execute('INSERT INTO audit_log(created_at,user_id,username,display_name,action,entity_type,entity_id,summary) VALUES(?,?,?,?,?,?,?,?)',(str(today)+' 09:00:00',3,'user','시연 검사 담당','추가','검사',r[1],r[0]+' '+r[2]))
 c.commit()
Path(__file__).with_name('demo_data.json').write_text(json.dumps(dict(records=records,defects=defects,dates=dates,tasks=tasks,deliveries=deliveries,inventory=inventory),ensure_ascii=False),encoding='utf8')
print(len(records),len(defects),p)
