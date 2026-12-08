# QA Workbench V2.3 — QA Assistant
- V2.2 기반. 기존 DB 유지. 새 DB 테이블 없음.
- 실행: `pip install -r requirements.txt`, `streamlit run streamlit_app.py`.
- 로그인 후 상단 오른쪽 QA Assistant 버튼 → 추천 질문 또는 지원 키워드 입력 → 분석하기.
- 외부 API, API 키, 별도 AI 서버 없음. 규칙 기반 읽기 전용 분석이며 자유 대화형 생성 AI 아님.
- 권한은 매 질문마다 DB에서 다시 확인. 개인 일정은 본인 및 공용만 조회. 승인·종결·수정 불가.
- 품질 현황/보고서는 기간 내 검사 표본 기준, 반복 불량은 동일 품번·불량내용 기준, 검색은 문자열 기준. 이상 징후는 규격 이탈 집계이며 SPC 예측 아님.
- HTML 미리보기: admin / manager / user, 비밀번호 demo1234. 가상 데이터, 일부 일정·장비·재고는 고정 예시, 검사/불량 집계는 세션 데이터로 계산. 새로고침 시 초기화.
- 실제 Streamlit 화면 및 다중 접속 테스트는 별도 필요. 외부 DB 및 자동 백업 미연동.
