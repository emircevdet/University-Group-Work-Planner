"""
Progress visualization view with charts and statistics.
"""

import sys
import json
import os
from datetime import datetime

# #region agent log
log_path = r"c:\Users\emiru\OneDrive\Masaüstü\Software ENG\.cursor\debug.log"
try:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "sessionId": "debug-session",
            "runId": "post-fix",
            "hypothesisId": "D",
            "location": "progress_view.py:15",
            "message": "Before matplotlib import",
            "data": {
                "sys_path_count": len(sys.path),
                "sys_executable": sys.executable
            },
            "timestamp": int(datetime.now().timestamp() * 1000)
        }) + "\n")
except: pass
# #endregion

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QGroupBox, QTableWidget, QTableWidgetItem)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont

# #region agent log
try:
    import matplotlib
    matplotlib_imported = True
    matplotlib_version = matplotlib.__version__
except Exception as e:
    matplotlib_imported = False
    matplotlib_error = str(e)
    matplotlib_version = None

try:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "sessionId": "debug-session",
            "runId": "post-fix",
            "hypothesisId": "E",
            "location": "progress_view.py:35",
            "message": "matplotlib base import attempt",
            "data": {
                "imported": matplotlib_imported,
                "version": matplotlib_version,
                "error": matplotlib_error if not matplotlib_imported else None
            },
            "timestamp": int(datetime.now().timestamp() * 1000)
        }) + "\n")
except: pass
# #endregion

# #region agent log
try:
    from matplotlib.backends import backend_qt5agg
    backend_available = True
    backend_path = backend_qt5agg.__file__ if hasattr(backend_qt5agg, '__file__') else None
except Exception as e:
    backend_available = False
    backend_error = str(e)
    backend_path = None

try:
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "sessionId": "debug-session",
            "runId": "post-fix",
            "hypothesisId": "D",
            "location": "progress_view.py:55",
            "message": "matplotlib backend import attempt",
            "data": {
                "available": backend_available,
                "path": backend_path,
                "error": backend_error if not backend_available else None
            },
            "timestamp": int(datetime.now().timestamp() * 1000)
        }) + "\n")
except: pass
# #endregion

try:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    canvas_imported = True
except Exception as e:
    canvas_imported = False
    canvas_error = str(e)
    # #region agent log
    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "sessionId": "debug-session",
                "runId": "post-fix",
                "hypothesisId": "D",
                "location": "progress_view.py:75",
                "message": "FigureCanvas import failed",
                "data": {"error": str(e), "error_type": type(e).__name__},
                "timestamp": int(datetime.now().timestamp() * 1000)
            }) + "\n")
    except: pass
    # #endregion
    raise


class ProgressView(QWidget):
    """Widget for displaying progress visualization."""
    
    def __init__(self, db=None):
        super().__init__()
        self.db = db
        self.group_id = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize the progress view UI."""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Title
        title = QLabel("Progress Dashboard")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Statistics section
        stats_layout = QHBoxLayout()
        
        # Stats boxes
        self.total_tasks_label = QLabel("Total Tasks: 0")
        self.total_tasks_label.setStyleSheet("padding: 10px; background-color: #e3f2fd; border-radius: 5px;")
        stats_layout.addWidget(self.total_tasks_label)
        
        self.completed_tasks_label = QLabel("Completed: 0")
        self.completed_tasks_label.setStyleSheet("padding: 10px; background-color: #c8e6c9; border-radius: 5px;")
        stats_layout.addWidget(self.completed_tasks_label)
        
        self.overdue_tasks_label = QLabel("Overdue: 0")
        self.overdue_tasks_label.setStyleSheet("padding: 10px; background-color: #ffcdd2; border-radius: 5px;")
        stats_layout.addWidget(self.overdue_tasks_label)
        
        layout.addLayout(stats_layout)
        
        # Charts section
        charts_layout = QHBoxLayout()
        
        # Status chart
        status_group = QGroupBox("Tasks by Status")
        status_layout = QVBoxLayout()
        self.status_chart = FigureCanvas(Figure(figsize=(5, 4)))
        status_layout.addWidget(self.status_chart)
        status_group.setLayout(status_layout)
        charts_layout.addWidget(status_group)
        
        # Priority chart
        priority_group = QGroupBox("Tasks by Priority")
        priority_layout = QVBoxLayout()
        self.priority_chart = FigureCanvas(Figure(figsize=(5, 4)))
        priority_layout.addWidget(self.priority_chart)
        priority_group.setLayout(priority_layout)
        charts_layout.addWidget(priority_group)
        
        layout.addLayout(charts_layout)
        
        # Upcoming deadlines table
        deadlines_group = QGroupBox("Upcoming Deadlines")
        deadlines_layout = QVBoxLayout()
        self.deadlines_table = QTableWidget()
        self.deadlines_table.setColumnCount(4)
        self.deadlines_table.setHorizontalHeaderLabels(["Task", "Deadline", "Status", "Priority"])
        self.deadlines_table.horizontalHeader().setStretchLastSection(True)
        self.deadlines_table.setAlternatingRowColors(True)
        deadlines_layout.addWidget(self.deadlines_table)
        deadlines_group.setLayout(deadlines_layout)
        layout.addWidget(deadlines_group)
    
    def set_group_id(self, group_id):
        """Set the group ID and update the view."""
        self.group_id = group_id
        self.update_view()
    
    def update_view(self):
        """Update the progress view with current data."""
        if not self.group_id or not self.db:
            return
        
        stats = self.db.get_task_statistics(self.group_id)
        
        # Update statistics labels
        self.total_tasks_label.setText(f"Total Tasks: {stats['total']}")
        completed = stats['by_status'].get('completed', 0)
        self.completed_tasks_label.setText(f"Completed: {completed}")
        self.overdue_tasks_label.setText(f"Overdue: {stats['overdue']}")
        
        # Update status chart
        self.update_status_chart(stats['by_status'])
        
        # Update priority chart
        self.update_priority_chart(stats['by_priority'])
        
        # Update deadlines table
        self.update_deadlines_table()
    
    def update_status_chart(self, by_status):
        """Update the status pie chart."""
        self.status_chart.figure.clear()
        ax = self.status_chart.figure.add_subplot(111)
        
        if not by_status:
            ax.text(0.5, 0.5, 'No tasks yet', ha='center', va='center', transform=ax.transAxes)
            self.status_chart.draw()
            return
        
        labels = list(by_status.keys())
        sizes = list(by_status.values())
        colors = ['#ff9800', '#2196f3', '#4caf50']  # orange, blue, green
        
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors[:len(labels)], startangle=90)
        ax.set_title('Task Status Distribution')
        self.status_chart.draw()
    
    def update_priority_chart(self, by_priority):
        """Update the priority bar chart."""
        self.priority_chart.figure.clear()
        ax = self.priority_chart.figure.add_subplot(111)
        
        if not by_priority:
            ax.text(0.5, 0.5, 'No tasks yet', ha='center', va='center', transform=ax.transAxes)
            self.priority_chart.draw()
            return
        
        priorities = ['low', 'medium', 'high']
        counts = [by_priority.get(p, 0) for p in priorities]
        colors = ['#4caf50', '#ff9800', '#f44336']  # green, orange, red
        
        bars = ax.bar(priorities, counts, color=colors)
        ax.set_title('Tasks by Priority')
        ax.set_ylabel('Number of Tasks')
        ax.set_xlabel('Priority')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}', ha='center', va='bottom')
        
        self.priority_chart.draw()
    
    def update_deadlines_table(self):
        """Update the upcoming deadlines table."""
        if not self.group_id:
            return
        
        tasks = self.db.get_tasks(self.group_id)
        
        # Filter tasks with deadlines and sort by deadline
        tasks_with_deadlines = []
        from datetime import datetime
        
        for task in tasks:
            if task.get("deadline"):
                try:
                    deadline_dt = datetime.fromisoformat(task["deadline"])
                    tasks_with_deadlines.append((task, deadline_dt))
                except:
                    pass
        
        tasks_with_deadlines.sort(key=lambda x: x[1])
        tasks_with_deadlines = tasks_with_deadlines[:10]  # Show top 10
        
        self.deadlines_table.setRowCount(len(tasks_with_deadlines))
        
        for row, (task, deadline_dt) in enumerate(tasks_with_deadlines):
            self.deadlines_table.setItem(row, 0, QTableWidgetItem(task["title"]))
            self.deadlines_table.setItem(row, 1, QTableWidgetItem(deadline_dt.strftime("%Y-%m-%d")))
            
            status_item = QTableWidgetItem(task["status"])
            if task["status"] == "completed":
                status_item.setForeground(QColor("green"))
            elif task["status"] == "in_progress":
                status_item.setForeground(QColor("orange"))
            self.deadlines_table.setItem(row, 2, status_item)
            
            priority_item = QTableWidgetItem(task["priority"])
            if task["priority"] == "high":
                priority_item.setForeground(QColor("red"))
            self.deadlines_table.setItem(row, 3, priority_item)
        
        self.deadlines_table.resizeColumnsToContents()

