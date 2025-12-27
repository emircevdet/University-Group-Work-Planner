"""
Task creation and editing dialog.
"""

import json
import os
from datetime import datetime

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QTextEdit, QPushButton, QComboBox,
                             QDateEdit, QCheckBox, QGroupBox, QScrollArea)
from PyQt6.QtCore import QDate, Qt

# #region agent log
log_path = r"c:\Users\emiru\OneDrive\Masaüstü\Software ENG\.cursor\debug.log"
# #endregion


class TaskDialog(QDialog):
    """Dialog for creating/editing tasks."""
    
    def __init__(self, parent=None, group_id=None, members=None, db=None,
                 task_id=None, task_data=None, assigned_member_ids=None):
        super().__init__(parent)
        self.group_id = group_id
        self.members = members or []
        self.db = db
        self.task_id = task_id
        self.task_data = task_data
        self.assigned_member_ids = assigned_member_ids or []
        
        self.setWindowTitle("Create Task" if not task_id else "Edit Task")
        self.setModal(True)
        self.resize(600, 500)
        self.init_ui()
        
        if task_data:
            self.load_task_data()
    
    def init_ui(self):
        """Initialize the dialog UI."""
        layout = QVBoxLayout()
        
        # Title field
        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel("Title:"))
        self.title_input = QLineEdit()
        title_layout.addWidget(self.title_input)
        layout.addLayout(title_layout)
        
        # Description field
        desc_layout = QVBoxLayout()
        desc_layout.addWidget(QLabel("Description:"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(100)
        desc_layout.addWidget(self.desc_input)
        layout.addLayout(desc_layout)
        
        # Status and Priority
        status_priority_layout = QHBoxLayout()
        
        # Status
        status_layout = QVBoxLayout()
        status_layout.addWidget(QLabel("Status:"))
        self.status_combo = QComboBox()
        self.status_combo.addItems(["pending", "in_progress", "completed"])
        status_layout.addWidget(self.status_combo)
        status_priority_layout.addLayout(status_layout)
        
        # Priority
        priority_layout = QVBoxLayout()
        priority_layout.addWidget(QLabel("Priority:"))
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["low", "medium", "high"])
        self.priority_combo.setCurrentText("medium")
        priority_layout.addWidget(self.priority_combo)
        status_priority_layout.addLayout(priority_layout)
        
        layout.addLayout(status_priority_layout)
        
        # Deadline
        deadline_layout = QHBoxLayout()
        deadline_layout.addWidget(QLabel("Deadline:"))
        self.deadline_input = QDateEdit()
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setDate(QDate.currentDate())
        self.deadline_checkbox = QCheckBox("Set deadline")
        self.deadline_checkbox.toggled.connect(self.deadline_input.setEnabled)
        self.deadline_input.setEnabled(False)
        deadline_layout.addWidget(self.deadline_checkbox)
        deadline_layout.addWidget(self.deadline_input)
        deadline_layout.addStretch()
        layout.addLayout(deadline_layout)
        
        # Assignments
        assignments_group = QGroupBox("Assign to Members")
        assignments_layout = QVBoxLayout()
        
        self.member_checkboxes = []
        self.checkbox_to_member_id = {}  # Dictionary to map checkboxes to member IDs
        if self.members:
            for member in self.members:
                checkbox = QCheckBox(member["name"])
                self.checkbox_to_member_id[checkbox] = member["id"]  # Store member ID in dictionary
                # #region agent log
                try:
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps({
                            "sessionId": "debug-session",
                            "runId": "post-fix-checkbox",
                            "hypothesisId": "F",
                            "location": "task_dialog.py:98",
                            "message": "Checkbox created with member ID stored",
                            "data": {"member_id": member["id"], "member_name": member["name"], "has_setData": hasattr(checkbox, "setData")},
                            "timestamp": int(datetime.now().timestamp() * 1000)
                        }) + "\n")
                except: pass
                # #endregion
                if member["id"] in self.assigned_member_ids:
                    checkbox.setChecked(True)
                self.member_checkboxes.append(checkbox)
                assignments_layout.addWidget(checkbox)
        else:
            assignments_layout.addWidget(QLabel("No members in this group. Add members first."))
        
        assignments_group.setLayout(assignments_layout)
        layout.addWidget(assignments_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_task_data(self):
        """Load existing task data."""
        if not self.task_data:
            return
        
        self.title_input.setText(self.task_data.get("title", ""))
        self.desc_input.setPlainText(self.task_data.get("description", ""))
        self.status_combo.setCurrentText(self.task_data.get("status", "pending"))
        self.priority_combo.setCurrentText(self.task_data.get("priority", "medium"))
        
        deadline = self.task_data.get("deadline")
        if deadline:
            try:
                dt = datetime.fromisoformat(deadline)
                self.deadline_input.setDate(QDate(dt.year, dt.month, dt.day))
                self.deadline_checkbox.setChecked(True)
            except:
                pass
    
    def get_data(self):
        """Get the entered data."""
        deadline = None
        if self.deadline_checkbox.isChecked():
            date = self.deadline_input.date()
            deadline = datetime(date.year(), date.month(), date.day()).isoformat()
        
        assigned_member_ids = []
        for checkbox in self.member_checkboxes:
            if checkbox.isChecked():
                member_id = self.checkbox_to_member_id[checkbox]
                # #region agent log
                try:
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps({
                            "sessionId": "debug-session",
                            "runId": "post-fix-checkbox",
                            "hypothesisId": "F",
                            "location": "task_dialog.py:152",
                            "message": "Retrieved member ID from checkbox",
                            "data": {"member_id": member_id, "checkbox_checked": True},
                            "timestamp": int(datetime.now().timestamp() * 1000)
                        }) + "\n")
                except: pass
                # #endregion
                assigned_member_ids.append(member_id)
        
        return {
            "title": self.title_input.text().strip(),
            "description": self.desc_input.toPlainText().strip(),
            "status": self.status_combo.currentText(),
            "priority": self.priority_combo.currentText(),
            "deadline": deadline,
            "assigned_member_ids": assigned_member_ids
        }
    
    def accept(self):
        """Handle dialog acceptance."""
        # #region agent log
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "sessionId": "debug-session",
                    "runId": "post-fix-checkbox",
                    "hypothesisId": "F",
                    "location": "task_dialog.py:197",
                    "message": "accept() called, getting data",
                    "data": {"task_id": self.task_id, "group_id": self.group_id},
                    "timestamp": int(datetime.now().timestamp() * 1000)
                }) + "\n")
        except: pass
        # #endregion
        
        data = self.get_data()
        
        # #region agent log
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "sessionId": "debug-session",
                    "runId": "post-fix-checkbox",
                    "hypothesisId": "F",
                    "location": "task_dialog.py:210",
                    "message": "Data retrieved, checking title",
                    "data": {"title": data["title"], "assigned_count": len(data["assigned_member_ids"])},
                    "timestamp": int(datetime.now().timestamp() * 1000)
                }) + "\n")
        except: pass
        # #endregion
        
        if not data["title"]:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Error", "Task title is required.")
            return
        
        # Save task
        if self.task_id:
            # Update existing task
            self.db.update_task(
                self.task_id,
                data["title"],
                data["description"],
                data["status"],
                data["priority"],
                data["deadline"]
            )
            
            # Update assignments
            current_assignments = self.db.get_assignments(self.task_id)
            current_member_ids = {a["member_id"] for a in current_assignments}
            new_member_ids = set(data["assigned_member_ids"])
            
            # Remove unassigned
            for member_id in current_member_ids - new_member_ids:
                self.db.unassign_task(self.task_id, member_id)
            
            # Add new assignments
            for member_id in new_member_ids - current_member_ids:
                self.db.assign_task(self.task_id, member_id)
        else:
            # Create new task
            task_id = self.db.create_task(
                data["title"],
                data["description"],
                self.group_id,
                data["priority"],
                data["deadline"]
            )
            
            # Update status if not pending
            if data["status"] != "pending":
                self.db.update_task(
                    task_id,
                    data["title"],
                    data["description"],
                    data["status"],
                    data["priority"],
                    data["deadline"]
                )
            
            # Assign to members
            for member_id in data["assigned_member_ids"]:
                # #region agent log
                try:
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps({
                            "sessionId": "debug-session",
                            "runId": "post-fix-checkbox",
                            "hypothesisId": "F",
                            "location": "task_dialog.py:240",
                            "message": "Assigning task to member",
                            "data": {"task_id": task_id, "member_id": member_id},
                            "timestamp": int(datetime.now().timestamp() * 1000)
                        }) + "\n")
                except: pass
                # #endregion
                self.db.assign_task(task_id, member_id)
        
        # #region agent log
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "sessionId": "debug-session",
                    "runId": "post-fix-checkbox",
                    "hypothesisId": "F",
                    "location": "task_dialog.py:252",
                    "message": "Task saved successfully, calling super().accept()",
                    "data": {"task_id": self.task_id if self.task_id else "new"},
                    "timestamp": int(datetime.now().timestamp() * 1000)
                }) + "\n")
        except: pass
        # #endregion
        
        super().accept()

