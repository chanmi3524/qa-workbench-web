# Streamlit reruns the entire application, not a cached imported module.
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().with_name("streamlit_app.py")), run_name="__main__")
