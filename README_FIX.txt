발표 전용 수정본 — 기존 운영 DB를 덮어쓰지 않습니다.
새 GitHub 저장소/별도 Streamlit 앱에 압축 내부 파일 전체(.streamlit 포함)를 업로드하세요.
Main file path: streamlit_app.py (presentation_app.py도 지원).
별도 환경변수 QA_DB_PATH를 설정하지 않으면 qa_presentation.db를 기본 사용합니다.
DB 파일을 누락한 경우 demo_template.db에서 최초 1회 복사합니다.
운영용 qa_workbench.db는 수정하지 않습니다. 기존 운영 계정은 별도입니다.
시연 계정: admin / manager / user, 공통 demo1234. 공개 운영에는 사용 금지; 발표용 비공개 앱에서만 사용하세요.
이미 배포된 발표 DB를 보존할 경우 별도 백업 후 파일 변경을 결정하세요.
실제 Streamlit 화면 및 동시접속 테스트는 수행하지 않았습니다.
