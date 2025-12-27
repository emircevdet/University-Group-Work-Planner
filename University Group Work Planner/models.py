"""
Data models for the University Group Work Planner.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class Group:
    """Represents a university group/work plan."""
    id: int
    name: str
    description: str
    created_at: datetime


@dataclass
class Member:
    """Represents a group member."""
    id: int
    name: str
    email: str
    group_id: int


@dataclass
class Task:
    """Represents a task in a work plan."""
    id: int
    title: str
    description: str
    status: str  # pending, in_progress, completed
    priority: str  # low, medium, high
    deadline: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    group_id: int


@dataclass
class Assignment:
    """Represents a task assignment to a member."""
    id: int
    task_id: int
    member_id: int
    assigned_at: datetime

