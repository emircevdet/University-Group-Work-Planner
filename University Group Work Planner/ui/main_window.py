"""
Main application window for the University Group Work Planner.
"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QListWidget, QListWidgetItem, QLabel,
                             QMessageBox, QDialog, QLineEdit, QTextEdit,
                             QComboBox, QDateEdit, QTabWidget, QTableWidget,
                             QTableWidgetItem, QHeaderView, QGroupBox)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from PyQt6.QtGui import QFont, QColor
from datetime import datetime
from database import Database
from ui.task_dialog import TaskDialog
from ui.progress_view import ProgressView


class GroupDialog(QDialog):
    """Dialog for creating/editing groups."""
    
    def __init__(self, parent=None, group_id=None, db=None):
        super().__init__(parent)
        self.group_id = group_id
        self.db = db
        self.setWindowTitle("Create Group" if not group_id else "Edit Group")
        self.setModal(True)
        self.resize(500, 300)
        self.init_ui()
        
        if group_id:
            self.load_group_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Name field
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Group Name:"))
        self.name_input = QLineEdit()
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        # Description field
        desc_layout = QVBoxLayout()
        desc_layout.addWidget(QLabel("Description:"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(150)
        desc_layout.addWidget(self.desc_input)
        layout.addLayout(desc_layout)
        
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
    
    def load_group_data(self):
        """Load existing group data."""
        group = self.db.get_group(self.group_id)
        if group:
            self.name_input.setText(group["name"])
            self.desc_input.setPlainText(group.get("description", ""))
    
    def get_data(self):
        """Get the entered data."""
        return {
            "name": self.name_input.text().strip(),
            "description": self.desc_input.toPlainText().strip()
        }


class MemberDialog(QDialog):
    """Dialog for adding members."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Member")
        self.setModal(True)
        self.resize(400, 150)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Name field
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Name:"))
        self.name_input = QLineEdit()
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        # Email field
        email_layout = QHBoxLayout()
        email_layout.addWidget(QLabel("Email:"))
        self.email_input = QLineEdit()
        email_layout.addWidget(self.email_input)
        layout.addLayout(email_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(add_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_data(self):
        """Get the entered data."""
        return {
            "name": self.name_input.text().strip(),
            "email": self.email_input.text().strip()
        }


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_group_id = None
        self.setWindowTitle("University Group Work Planner")
        self.setGeometry(100, 100, 1200, 800)
        self.init_ui()
        self.load_groups()
    
    def init_ui(self):
        """Initialize the user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Left sidebar - Groups
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar, 1)
        
        # Right side - Content area
        content_area = self.create_content_area()
        main_layout.addWidget(content_area, 3)
    
    def create_sidebar(self):
        """Create the left sidebar with groups list."""
        sidebar = QWidget()
        sidebar.setMaximumWidth(300)
        layout = QVBoxLayout()
        sidebar.setLayout(layout)
        
        # Title
        title = QLabel("Groups")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Groups list
        self.groups_list = QListWidget()
        self.groups_list.itemClicked.connect(self.on_group_selected)
        layout.addWidget(self.groups_list)
        
        # Buttons
        btn_layout = QVBoxLayout()
        self.new_group_btn = QPushButton("New Group")
        self.new_group_btn.clicked.connect(self.create_group)
        btn_layout.addWidget(self.new_group_btn)
        
        self.delete_group_btn = QPushButton("Delete Group")
        self.delete_group_btn.clicked.connect(self.delete_group)
        self.delete_group_btn.setEnabled(False)
        btn_layout.addWidget(self.delete_group_btn)
        
        layout.addLayout(btn_layout)
        layout.addStretch()
        
        return sidebar
    
    def create_content_area(self):
        """Create the main content area with tabs."""
        content = QWidget()
        layout = QVBoxLayout()
        content.setLayout(layout)
        
        # Group info header
        self.group_info = QLabel("Select a group to get started")
        self.group_info.setFont(QFont("Arial", 12))
        self.group_info.setStyleSheet("padding: 10px; background-color: #f0f0f0; border-radius: 5px;")
        layout.addWidget(self.group_info)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Tasks tab
        self.tasks_tab = self.create_tasks_tab()
        self.tabs.addTab(self.tasks_tab, "Tasks")
        
        # Members tab
        self.members_tab = self.create_members_tab()
        self.tabs.addTab(self.members_tab, "Members")
        
        # Progress tab
        self.progress_tab = ProgressView(self.db)
        self.tabs.addTab(self.progress_tab, "Progress")
        
        layout.addWidget(self.tabs)
        
        return content
    
    def create_tasks_tab(self):
        """Create the tasks management tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.new_task_btn = QPushButton("New Task")
        self.new_task_btn.clicked.connect(self.create_task)
        self.new_task_btn.setEnabled(False)
        btn_layout.addWidget(self.new_task_btn)
        
        self.edit_task_btn = QPushButton("Edit Task")
        self.edit_task_btn.clicked.connect(self.edit_task)
        self.edit_task_btn.setEnabled(False)
        btn_layout.addWidget(self.edit_task_btn)
        
        self.delete_task_btn = QPushButton("Delete Task")
        self.delete_task_btn.clicked.connect(self.delete_task)
        self.delete_task_btn.setEnabled(False)
        btn_layout.addWidget(self.delete_task_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Tasks table
        self.tasks_table = QTableWidget()
        self.tasks_table.setColumnCount(6)
        self.tasks_table.setHorizontalHeaderLabels([
            "Title", "Status", "Priority", "Deadline", "Assigned To", "Description"
        ])
        self.tasks_table.horizontalHeader().setStretchLastSection(True)
        self.tasks_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tasks_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tasks_table.itemSelectionChanged.connect(self.on_task_selected)
        self.tasks_table.setAlternatingRowColors(True)
        layout.addWidget(self.tasks_table)
        
        return widget
    
    def create_members_tab(self):
        """Create the members management tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.add_member_btn = QPushButton("Add Member")
        self.add_member_btn.clicked.connect(self.add_member)
        self.add_member_btn.setEnabled(False)
        btn_layout.addWidget(self.add_member_btn)
        
        self.remove_member_btn = QPushButton("Remove Member")
        self.remove_member_btn.clicked.connect(self.remove_member)
        self.remove_member_btn.setEnabled(False)
        btn_layout.addWidget(self.remove_member_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Members table
        self.members_table = QTableWidget()
        self.members_table.setColumnCount(2)
        self.members_table.setHorizontalHeaderLabels(["Name", "Email"])
        self.members_table.horizontalHeader().setStretchLastSection(True)
        self.members_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.members_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.members_table.itemSelectionChanged.connect(self.on_member_selected)
        self.members_table.setAlternatingRowColors(True)
        layout.addWidget(self.members_table)
        
        return widget
    
    def load_groups(self):
        """Load all groups into the sidebar."""
        self.groups_list.clear()
        groups = self.db.get_all_groups()
        for group in groups:
            item = QListWidgetItem(group["name"])
            item.setData(Qt.ItemDataRole.UserRole, group["id"])
            self.groups_list.addItem(item)
    
    def on_group_selected(self, item):
        """Handle group selection."""
        self.current_group_id = item.data(Qt.ItemDataRole.UserRole)
        group = self.db.get_group(self.current_group_id)
        
        if group:
            self.group_info.setText(f"Group: {group['name']}\n{group.get('description', '')}")
            self.delete_group_btn.setEnabled(True)
            self.new_task_btn.setEnabled(True)
            self.add_member_btn.setEnabled(True)
            self.load_tasks()
            self.load_members()
            self.progress_tab.set_group_id(self.current_group_id)
    
    def load_tasks(self):
        """Load tasks for the current group."""
        if not self.current_group_id:
            return
        
        tasks = self.db.get_tasks(self.current_group_id)
        self.tasks_table.setRowCount(len(tasks))
        
        for row, task in enumerate(tasks):
            self.tasks_table.setItem(row, 0, QTableWidgetItem(task["title"]))
            
            status_item = QTableWidgetItem(task["status"])
            if task["status"] == "completed":
                status_item.setForeground(QColor("green"))
            elif task["status"] == "in_progress":
                status_item.setForeground(QColor("orange"))
            self.tasks_table.setItem(row, 1, status_item)
            
            priority_item = QTableWidgetItem(task["priority"])
            if task["priority"] == "high":
                priority_item.setForeground(QColor("red"))
            self.tasks_table.setItem(row, 2, priority_item)
            
            deadline = task.get("deadline", "")
            if deadline:
                try:
                    dt = datetime.fromisoformat(deadline)
                    deadline = dt.strftime("%Y-%m-%d")
                except:
                    pass
            self.tasks_table.setItem(row, 3, QTableWidgetItem(deadline))
            
            # Get assigned members
            assignments = self.db.get_assignments(task["id"])
            assigned_names = ", ".join([a["member_name"] for a in assignments])
            self.tasks_table.setItem(row, 4, QTableWidgetItem(assigned_names))
            
            self.tasks_table.setItem(row, 5, QTableWidgetItem(task.get("description", "")))
            self.tasks_table.item(row, 0).setData(Qt.ItemDataRole.UserRole, task["id"])
        
        self.tasks_table.resizeColumnsToContents()
    
    def load_members(self):
        """Load members for the current group."""
        if not self.current_group_id:
            return
        
        members = self.db.get_members(self.current_group_id)
        self.members_table.setRowCount(len(members))
        
        for row, member in enumerate(members):
            self.members_table.setItem(row, 0, QTableWidgetItem(member["name"]))
            self.members_table.setItem(row, 1, QTableWidgetItem(member.get("email", "")))
            self.members_table.item(row, 0).setData(Qt.ItemDataRole.UserRole, member["id"])
    
    def create_group(self):
        """Create a new group."""
        dialog = GroupDialog(self, db=self.db)
        if dialog.exec():
            data = dialog.get_data()
            if data["name"]:
                self.db.create_group(data["name"], data["description"])
                self.load_groups()
            else:
                QMessageBox.warning(self, "Error", "Group name is required.")
    
    def delete_group(self):
        """Delete the selected group."""
        if not self.current_group_id:
            return
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this group and all its tasks?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_group(self.current_group_id)
            self.current_group_id = None
            self.group_info.setText("Select a group to get started")
            self.delete_group_btn.setEnabled(False)
            self.new_task_btn.setEnabled(False)
            self.add_member_btn.setEnabled(False)
            self.tasks_table.setRowCount(0)
            self.members_table.setRowCount(0)
            self.load_groups()
    
    def create_task(self):
        """Create a new task."""
        if not self.current_group_id:
            return
        
        members = self.db.get_members(self.current_group_id)
        dialog = TaskDialog(self, group_id=self.current_group_id, 
                          members=members, db=self.db)
        if dialog.exec():
            self.load_tasks()
            self.progress_tab.set_group_id(self.current_group_id)
    
    def edit_task(self):
        """Edit the selected task."""
        selected = self.tasks_table.selectedItems()
        if not selected:
            return
        
        task_id = self.tasks_table.item(selected[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        if not task_id:
            return
        
        members = self.db.get_members(self.current_group_id)
        tasks = self.db.get_tasks(self.current_group_id)
        task_data = next((t for t in tasks if t["id"] == task_id), None)
        
        if task_data:
            assignments = self.db.get_assignments(task_id)
            assigned_member_ids = [a["member_id"] for a in assignments]
            
            dialog = TaskDialog(self, group_id=self.current_group_id,
                              members=members, db=self.db, task_id=task_id,
                              task_data=task_data, assigned_member_ids=assigned_member_ids)
            if dialog.exec():
                self.load_tasks()
                self.progress_tab.set_group_id(self.current_group_id)
    
    def delete_task(self):
        """Delete the selected task."""
        selected = self.tasks_table.selectedItems()
        if not selected:
            return
        
        task_id = self.tasks_table.item(selected[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        if not task_id:
            return
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this task?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_task(task_id)
            self.load_tasks()
            self.progress_tab.set_group_id(self.current_group_id)
    
    def on_task_selected(self):
        """Handle task selection."""
        selected = self.tasks_table.selectedItems()
        has_selection = len(selected) > 0
        self.edit_task_btn.setEnabled(has_selection)
        self.delete_task_btn.setEnabled(has_selection)
    
    def add_member(self):
        """Add a new member to the group."""
        if not self.current_group_id:
            return
        
        dialog = MemberDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if data["name"]:
                self.db.add_member(data["name"], data["email"], self.current_group_id)
                self.load_members()
            else:
                QMessageBox.warning(self, "Error", "Member name is required.")
    
    def remove_member(self):
        """Remove the selected member."""
        selected = self.members_table.selectedItems()
        if not selected:
            return
        
        member_id = self.members_table.item(selected[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        if not member_id:
            return
        
        reply = QMessageBox.question(
            self, "Confirm Remove",
            "Are you sure you want to remove this member?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_member(member_id)
            self.load_members()
    
    def on_member_selected(self):
        """Handle member selection."""
        selected = self.members_table.selectedItems()
        self.remove_member_btn.setEnabled(len(selected) > 0)
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.db.close()
        event.accept()

