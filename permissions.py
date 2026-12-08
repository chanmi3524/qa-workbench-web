import json
from datetime import datetime
from db import connect
LABELS={'inspection':'검사 등록','defect':'불량 등록 및 조치','schedule':'일정 관리','delivery':'납품 및 공정 관리','approve':'검사 최종 승인','close':'불량 최종 종결','view':'품질 데이터 조회','standard':'검사 기준서 편집','equipment':'계측기 정보 관리','backup':'DB 백업','shared':'타인 공용 일정 관리'}
BASE={'inspection','defect','schedule','delivery','view'}
DEFAULT={'user':BASE,'manager':BASE|{'approve','close','standard','equipment','shared'},'admin':set(LABELS)}
def allowed(user,key):
    if not user or not user.get('active'): return False
    if user['role']=='admin': return True
    if key=='backup': return False
    raw=user.get('permissions_json')
    return key in (DEFAULT.get(user['role'],set()) if raw is None else json.loads(raw))
def actor(con,uid,key=None,admin=False):
    row=con.execute('SELECT * FROM users WHERE id=? AND active=1',(uid,)).fetchone()
    u=dict(row) if row else None
    if not u or (admin and u['role']!='admin') or (key and not allowed(u,key)): raise ValueError('권한이 없습니다.')
    return u
def event(con,u,action,entity,i,summary):
    con.execute('INSERT INTO audit_log(created_at,user_id,username,display_name,action,entity_type,entity_id,summary) VALUES(?,?,?,?,?,?,?,?)',(datetime.now().isoformat(timespec='seconds'),u['id'],u['username'],u['display_name'],action,entity,str(i),summary))
def manage(uid,target,role,active,keys):
    if role not in DEFAULT or not set(keys)<=set(LABELS): raise ValueError('잘못된 권한')
    with connect() as c:
        c.execute('BEGIN IMMEDIATE');u=actor(c,uid,admin=True)
        if uid==target: raise ValueError('본인 관리자 권한은 변경할 수 없습니다.')
        c.execute('UPDATE users SET role=?,active=?,permissions_json=? WHERE id=?',(role,int(active),None if role=='admin' else json.dumps(sorted(set(keys)-{'backup'})),target))
        event(c,u,'권한 변경','사용자',target,f'{role}, 활성={active}, 권한={keys}')
def workflow(uid,kind,i,operation,reason=''):
    if kind not in ('inspection','defect') or operation not in ('approve','reopen','review','return'): raise ValueError('잘못된 요청')
    key='approve' if kind=='inspection' else 'close'
    with connect() as c:
        c.execute('BEGIN IMMEDIATE');u=actor(c,uid,key if operation in ('approve','reopen') else 'view')
        table='inspections' if kind=='inspection' else 'defects'; col='approval_status' if kind=='inspection' else 'status'
        r=c.execute(f'SELECT * FROM {table} WHERE id=?',(i,)).fetchone()
        if not r: raise ValueError('기록 없음')
        old=r[col]; now=datetime.now().isoformat(timespec='seconds')
        if kind=='inspection':
            if operation=='review' and old=='승인대기': new='검토완료'
            elif operation=='approve' and old=='검토완료': new='승인완료'
            elif operation=='reopen' and old=='승인완료' and reason.strip(): new='승인대기'
            elif operation=='return' and old=='검토완료' and reason.strip(): new='승인대기'
            else: raise ValueError('현재 상태에서 처리할 수 없거나 사유가 누락되었습니다.')
            if operation in ('review','return'): actor(c,uid,'approve')
            c.execute('UPDATE inspections SET approval_status=?,reviewed_by=?,approved_by=?,approved_at=? WHERE id=?',(new,u['display_name'] if new=='검토완료' else (r['reviewed_by'] if new=='승인완료' else ''),u['display_name'] if new=='승인완료' else '',now if new=='승인완료' else '',i))
        else:
            if operation=='approve' and old=='확인대기' and (r['action'] or '').strip(): new='완료'
            elif operation=='reopen' and old=='완료' and reason.strip(): new='조치중'
            else: raise ValueError('확인대기 및 조치내용 또는 재개 사유가 필요합니다.')
            c.execute('UPDATE defects SET status=?,updated_by=?,closed_by=?,closed_at=? WHERE id=?',(new,u['display_name'],u['display_name'] if new=='완료' else '',now if new=='완료' else '',i))
            c.execute('INSERT INTO defect_history(defect_id,created_at,actor,status,action) VALUES(?,?,?,?,?)',(i,now,u['display_name'],new,reason or r['action']))
        event(c,u,operation,kind,i,f'{old} → {new}: {reason}')
def edit_defect(uid,i,status,owner,due,action):
    if status not in ('접수','원인분석','조치중','확인대기'): raise ValueError('상태 오류')
    with connect() as c:
        c.execute('BEGIN IMMEDIATE');u=actor(c,uid,'defect');r=c.execute('SELECT status FROM defects WHERE id=?',(i,)).fetchone()
        if not r or r['status']=='완료': raise ValueError('종결된 불량은 잠겨 있습니다.')
        c.execute('UPDATE defects SET status=?,owner=?,due_date=?,action=?,updated_by=? WHERE id=?',(status,owner,due,action,u['display_name'],i))
        c.execute('INSERT INTO defect_history(defect_id,created_at,actor,status,action) VALUES(?,?,?,?,?)',(i,datetime.now().isoformat(timespec='seconds'),u['display_name'],status,action));event(c,u,'수정','불량',i,status)
