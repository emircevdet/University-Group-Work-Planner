"""
Database management for the University Group Work Planner.
Handles SQLite database operations for groups, tasks, and assignments.
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
from models import Group, Task, Assignment, Member


class Database:
    """Manages database connections and operations."""
    
    def __init__(self, db_path: str = "work_planner.db"):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()
    
    def create_tables(self):
        """Create all necessary database tables."""
        cursor = self.conn.cursor()
        
        # Groups table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL
            )
        """)
        
        # Members table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                group_id INTEGER,
                FOREIGN KEY (group_id) REFERENCES groups(id)
            )
        """)
        
        # Tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                priority TEXT NOT NULL DEFAULT 'medium',
                deadline TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                group_id INTEGER,
                FOREIGN KEY (group_id) REFERENCES groups(id)
            )
        """)
        
        # Assignments table (links tasks to members)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                member_id INTEGER NOT NULL,
                assigned_at TEXT NOT NULL,
                FOREIGN KEY (task_id) REFERENCES tasks(id),
                FOREIGN KEY (member_id) REFERENCES members(id)
            )
        """)
        
        self.conn.commit()
    
    # Group operations
    def create_group(self, name: str, description: str = "") -> int:
        """Create a new group and return its ID."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO groups (name, description, created_at)
            VALUES (?, ?, ?)
        """, (name, description, datetime.now().isoformat()))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_all_groups(self) -> List[Dict[str, Any]]:
        """Get all groups."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM groups ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]
    
    def get_group(self, group_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific group by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM groups WHERE id = ?", (group_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def update_group(self, group_id: int, name: str, description: str = ""):
        """Update a group."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE groups SET name = ?, description = ?
            WHERE id = ?
        """, (name, description, group_id))
        self.conn.commit()
    
    def delete_group(self, group_id: int):
        """Delete a group and all related data."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM groups WHERE id = ?", (group_id,))
        self.conn.commit()
    
    # Member operations
    def add_member(self, name: str, email: str, group_id: int) -> int:
        """Add a member to a group."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO members (name, email, group_id)
            VALUES (?, ?, ?)
        """, (name, email, group_id))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_members(self, group_id: int) -> List[Dict[str, Any]]:
        """Get all members of a group."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM members WHERE group_id = ?", (group_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def delete_member(self, member_id: int):
        """Delete a member."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM members WHERE id = ?", (member_id,))
        self.conn.commit()
    
    # Task operations
    def create_task(self, title: str, description: str, group_id: int,
                   priority: str = "medium", deadline: Optional[str] = None) -> int:
        """Create a new task."""
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO tasks (title, description, status, priority, deadline, created_at, updated_at, group_id)
            VALUES (?, ?, 'pending', ?, ?, ?, ?, ?)
        """, (title, description, priority, deadline, now, now, group_id))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_tasks(self, group_id: int) -> List[Dict[str, Any]]:
        """Get all tasks for a group."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM tasks WHERE group_id = ? ORDER BY deadline ASC, priority DESC
        """, (group_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def update_task(self, task_id: int, title: str, description: str,
                   status: str, priority: str, deadline: Optional[str] = None):
        """Update a task."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE tasks SET title = ?, description = ?, status = ?, 
                           priority = ?, deadline = ?, updated_at = ?
            WHERE id = ?
        """, (title, description, status, priority, deadline, 
              datetime.now().isoformat(), task_id))
        self.conn.commit()
    
    def delete_task(self, task_id: int):
        """Delete a task and its assignments."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM assignments WHERE task_id = ?", (task_id,))
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
    
    # Assignment operations
    def assign_task(self, task_id: int, member_id: int):
        """Assign a task to a member."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO assignments (task_id, member_id, assigned_at)
            VALUES (?, ?, ?)
        """, (task_id, member_id, datetime.now().isoformat()))
        self.conn.commit()
    
    def get_assignments(self, task_id: int) -> List[Dict[str, Any]]:
        """Get all assignments for a task."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.*, m.name as member_name, m.email as member_email
            FROM assignments a
            JOIN members m ON a.member_id = m.id
            WHERE a.task_id = ?
        """, (task_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_member_tasks(self, member_id: int) -> List[Dict[str, Any]]:
        """Get all tasks assigned to a member."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT t.* FROM tasks t
            JOIN assignments a ON t.id = a.task_id
            WHERE a.member_id = ?
        """, (member_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def unassign_task(self, task_id: int, member_id: int):
        """Remove an assignment."""
        cursor = self.conn.cursor()
        cursor.execute("""
            DELETE FROM assignments WHERE task_id = ? AND member_id = ?
        """, (task_id, member_id))
        self.conn.commit()
    
    # Statistics operations
    def get_task_statistics(self, group_id: int) -> Dict[str, Any]:
        """Get task statistics for a group."""
        cursor = self.conn.cursor()
        
        # Total tasks
        cursor.execute("SELECT COUNT(*) as count FROM tasks WHERE group_id = ?", (group_id,))
        total = cursor.fetchone()["count"]
        
        # Tasks by status
        cursor.execute("""
            SELECT status, COUNT(*) as count FROM tasks WHERE group_id = ?
            GROUP BY status
        """, (group_id,))
        by_status = {row["status"]: row["count"] for row in cursor.fetchall()}
        
        # Tasks by priority
        cursor.execute("""
            SELECT priority, COUNT(*) as count FROM tasks WHERE group_id = ?
            GROUP BY priority
        """, (group_id,))
        by_priority = {row["priority"]: row["count"] for row in cursor.fetchall()}
        
        # Overdue tasks
        cursor.execute("""
            SELECT COUNT(*) as count FROM tasks 
            WHERE group_id = ? AND deadline < ? AND status != 'completed'
        """, (group_id, datetime.now().isoformat()))
        overdue = cursor.fetchone()["count"]
        
        return {
            "total": total,
            "by_status": by_status,
            "by_priority": by_priority,
            "overdue": overdue
        }
    
    def close(self):
        """Close the database connection."""
        self.conn.close()

