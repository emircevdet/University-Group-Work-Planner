"""
Main entry point for the University Group Work Planner application.
"""

import sys
import os
import json
from datetime import datetime

# #region agent log
log_path = r"c:\Users\emiru\OneDrive\Masaüstü\Software ENG\.cursor\debug.log"
try:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "sessionId": "debug-session",
            "runId": "post-fix",
            "hypothesisId": "A",
            "location": "main.py:12",
            "message": "Python interpreter info",
            "data": {
                "executable": sys.executable,
                "version": sys.version,
                "platform": sys.platform,
                "path_count": len(sys.path),
                "first_paths": sys.path[:3]
            },
            "timestamp": int(datetime.now().timestamp() * 1000)
        }) + "\n")
except: pass
# #endregion

from PyQt6.QtWidgets import QApplication

# #region agent log
try:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "sessionId": "debug-session",
            "runId": "post-fix",
            "hypothesisId": "B",
            "location": "main.py:35",
            "message": "PyQt6 import successful",
            "data": {"imported": True},
            "timestamp": int(datetime.now().timestamp() * 1000)
        }) + "\n")
except: pass
# #endregion

# #region agent log
try:
    import matplotlib
    matplotlib_available = True
    matplotlib_version = matplotlib.__version__
    matplotlib_path = matplotlib.__file__
except Exception as e:
    matplotlib_available = False
    matplotlib_error = str(e)
    matplotlib_version = None
    matplotlib_path = None

try:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "sessionId": "debug-session",
            "runId": "post-fix",
            "hypothesisId": "C",
            "location": "main.py:50",
            "message": "matplotlib import check",
            "data": {
                "available": matplotlib_available,
                "version": matplotlib_version,
                "path": matplotlib_path,
                "error": matplotlib_error if not matplotlib_available else None
            },
            "timestamp": int(datetime.now().timestamp() * 1000)
        }) + "\n")
except: pass
# #endregion

from ui.main_window import MainWindow


def main():
    """Run the application."""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

