# QA Workbench 2.0

1. 기존 저장소와 qa_workbench.db를 별도 백업합니다. 파일을 덮어쓰되 DB는 삭제하지 않습니다.
2. `pip install -r requirements.txt` 후 `streamlit run streamlit_app.py` 실행.
3. 관리자 계정으로 검사 기준서 및 계측기를 먼저 등록한 뒤 검사합니다. 예시 기준은 실제 승인 기준으로 사용하지 마세요.
4. 관리자 · 백업에서 백업 생성 후 다운로드합니다. 복원은 앱을 정지하고 기존 DB를 별도 보관한 후 백업 파일을 qa_workbench.db로 복사합니다. QA_DB_PATH 환경변수 사용 시 해당 경로에 복원합니다.

## 외부 DB 권장 구조 (아직 미연동)
Streamlit → 서버 측 Python → Supabase PostgreSQL. 연결 문자열은 Streamlit Secrets의 DATABASE_URL에만 저장하고 Git에 올리지 않습니다. SQLite의 PRAGMA, AUTOINCREMENT, lastrowid, ? 자리표시자 및 초기화 코드를 PostgreSQL용으로 변경하고, psycopg 또는 SQLAlchemy를 사용해야 합니다. 기존 DB 데이터는 별도 마이그레이션으로 이전하고 행 수 및 관계를 검증해야 합니다. PostgreSQL의 pg_dump로 정기 암호화 백업을 별도 저장소에 보관하고 복원 테스트를 수행하세요. 실제 방산 자료는 회사 승인 없이 외부 서비스에 올리지 마세요.

## 범위 및 제한
SQLite 유지. 검사와 불량 자동등록은 기존처럼 별도 트랜잭션이라 장애 시 불일치 가능. 기준서 승인/폐기 및 교정 개정이력, 전체 CAPA, 문서 형상관리, ERP 편집, 외부 알림, 외부 DB 연동은 후속 개발. 일정 로그는 개인정보 보호를 위해 공용 일정 포함 작성자만 조회. 제품 추적은 검사와 연계 불량 범위. 실제 화면 및 동시 사용자 테스트 필요. 기존 DB의 과거 잘못된 판정은 자동 변경하지 않음.

## V2.1 메뉴 정리
사이드바를 5개 기능 그룹과 대시보드로 정리했습니다. preview.html은 서버 없이 여는 가상 데이터 GUI이며 실제 DB와 연결되지 않습니다.
