"""Read-only, rule-based QA assistant. No external APIs."""
from datetime import date, timedelta
from contextlib import closing
from collections import Counter
from db import connect
from permissions import actor, allowed

QUESTIONS=['이번 달 품질 현황 알려줘','반복 불량 알려줘','유사 불량 검색: 전압','오늘 처리할 업무 알려줘','검교정 임박 장비 알려줘','납품 지연 위험 알려줘','이번 주 업무보고서 작성해줘','재고 부족 알려줘','측정값 이상 징후 알려줘']

def answer(uid, question, today=None):
    today=today or date.today(); q=question.strip(); end=str(today); month=str(today.replace(day=1)); week=str(today-timedelta(days=today.weekday())); start=week if '주' in q and '보고서' in q else month
    with closing(connect()) as c:
        c.execute('BEGIN'); u=actor(c,uid)
        def rows(sql,args=()): return [dict(r) for r in c.execute(sql,args)]
        def can(k): return allowed(u,k)
        def deny(): return '해당 데이터 조회 권한이 없습니다.'
        if not q: return '질문을 입력해 주세요.'
        if '유사' in q or '검색' in q:
            if not can('view'): return deny()
            term=q.split(':',1)[-1].strip() if ':' in q else ''
            if not term: return '유사 불량 검색: 전압 형태로 검색어를 입력해 주세요.'
            found=rows('SELECT id,item_code,issue,action,status FROM defects WHERE instr(lower(issue),lower(?))>0 OR instr(lower(item_code),lower(?))>0 ORDER BY id DESC LIMIT 10',(term,term))
            return '\n'.join(f"NCR #{r['id']} | {r['item_code']} | {r['issue']} | {r['status']} | 조치: {r['action'] or '미기록'}" for r in found) or '일치하는 불량 이력이 없습니다.'
        if '반복' in q:
            if not can('view'): return deny()
            data=rows('SELECT item_code,issue,COUNT(*) n FROM defects WHERE defect_date BETWEEN ? AND ? GROUP BY item_code,issue HAVING COUNT(*)>1 ORDER BY n DESC LIMIT 10',(month,end))
            return '\n'.join(f"{r['item_code']} / {r['issue']}: {r['n']}건" for r in data) or '이번 달 동일 품번·불량내용의 반복 등록이 없습니다.'
        if '검교정' in q or '교정' in q:
            if not can('view'): return deny()
            data=rows('SELECT code,name,due FROM equipment WHERE due<=? ORDER BY due LIMIT 30',(str(today+timedelta(days=30)),))
            return '\n'.join(f"{r['code']} {r['name']} | 차기 교정 {r['due']} | {'만료' if r['due']<end else '30일 이내'}" for r in data) or '30일 이내 교정 예정 또는 만료 장비가 없습니다.'
        if '납품' in q:
            if not can('delivery'): return deny()
            data=rows("SELECT item_code,item_name,due_date,progress FROM deliveries WHERE status!='완료' AND due_date<=? ORDER BY due_date LIMIT 30",(str(today+timedelta(days=7)),))
            return ('납기 7일 이내 또는 초과한 미완료 건 (위험 후보, 실제 지연 확정 아님):\n'+'\n'.join(f"{r['item_code']} {r['item_name']} | {r['due_date']} | 진행률 {r['progress']}%" for r in data)) if data else '납기 임박 미완료 건이 없습니다.'
        if '재고' in q:
            if not can('view'): return deny()
            data=rows('SELECT code,name,stock,safety_stock FROM erp_items WHERE stock<safety_stock ORDER BY code LIMIT 30')
            return '\n'.join(f"{r['code']} {r['name']} | 현재 {r['stock']:g}, 안전재고 {r['safety_stock']:g}" for r in data) or '안전재고 미달 품목이 없습니다.'
        if '측정' in q or '이상 징후' in q:
            if not can('view'): return deny()
            import json
            data=rows('SELECT item_code,details_json FROM inspections WHERE inspection_date BETWEEN ? AND ?',(month,end)); counts=Counter()
            for r in data:
                try:
                    for d in json.loads(r['details_json'] or '[]'):
                        if d.get('verdict')=='불합격': counts[(r['item_code'],d.get('label','미상'))]+=1
                except (ValueError,TypeError,AttributeError): continue
            return '이번 달 규격 이탈 항목 (SPC 예측 아님):\n'+('\n'.join(f'{k[0]} / {k[1]}: {n}회' for k,n in counts.most_common(10)) or '기록된 규격 이탈 없음')
        if '업무' in q and '보고서' not in q or '오늘' in q:
            out=[]
            if can('schedule'):
                data=rows("SELECT title,due_date FROM tasks WHERE (visibility='public' OR owner_user_id=?) AND status!='완료' AND due_date<=? ORDER BY due_date LIMIT 20",(uid,end)); out.append('오늘까지 미완료 일정:\n'+ ('\n'.join(f"{r['due_date']} {r['title']}" for r in data) or '없음'))
            if can('approve') and can('view'): out.append('검사 승인/검토 대기: '+str(rows("SELECT COUNT(*) n FROM inspections WHERE approval_status IN ('승인대기','검토완료')")[0]['n'])+'건')
            if can('close') and can('view'): out.append('불량 확인대기: '+str(rows("SELECT COUNT(*) n FROM defects WHERE status='확인대기'")[0]['n'])+'건')
            return '\n\n'.join(out) or deny()
        if any(k in q for k in ('품질','보고서','불량률','합격률','검사 현황')):
            if not can('view'): return deny()
            r=rows("SELECT COUNT(*) n,COALESCE(SUM(sample_qty),0) samples,COALESCE(SUM(defect_qty),0) ng,SUM(CASE WHEN defect_qty IS NULL THEN 1 ELSE 0 END) missing,SUM(CASE WHEN result='합격' THEN 1 ELSE 0 END) passed FROM inspections WHERE inspection_date BETWEEN ? AND ?",(start,end))[0]
            d=rows("SELECT COUNT(*) n FROM defects WHERE defect_date BETWEEN ? AND ? AND status!='완료'",(start,end))[0]['n']
            rate=f"{100*r['ng']/r['samples']:.1f}%" if r['samples'] and not r['missing'] else '산출 불가 (수량 기록 부족)'
            return f"품질 업무 {'보고서 초안' if '보고서' in q else '현황'} | {start} ~ {end}\n검사 기록 {r['n']}건 / 합격 기록 {r['passed'] or 0}건\n검사 표본 {r['samples']:g} EA / 기록된 불량 {r['ng']:g} EA\n표본 기준 불량률: {rate}\n기간 내 발생한 미종결 불량: {d}건\n권장: 미종결 불량과 검사 승인 상태를 확인하세요."
        return '지원하지 않는 질문입니다. 추천 질문을 선택하거나 유사 불량 검색: 검색어 형식으로 입력하세요.'
