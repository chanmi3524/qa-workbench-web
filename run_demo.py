import os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
os.environ['QA_DB_PATH']=str(root/'qa_presentation.db')
if not Path(os.environ['QA_DB_PATH']).exists(): raise SystemExit('Run seed_demo.py first')
subprocess.run([sys.executable,'-m','streamlit','run',str(root/'streamlit_app.py')],check=True)
