import json
import os
from typing import List, Optional
from student import Student


DATA_FILE = "students.json"


class StudentManager:
    """Manages a collection of Student records with JSON persistence."""

    def __init__(self, filepath: str = DATA_FILE):
        self.filepath = filepath
        self.students: List[Student] = []
        self._load()

    # ─── PERSISTENCE ─────────────────────────────────────────────────────────

    def _load(self):
        """Load students from JSON file if it exists."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.students = [Student.from_dict(d) for d in data]
            except (json.JSONDecodeError, KeyError):
                print(f"[Warning] Could not load '{self.filepath}'. Starting fresh.")
                self.students = []

    def _save(self):
        """Persist all students to JSON file."""
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump([s.to_dict() for s in self.students], f, indent=2)

    # ─── VALIDATION ──────────────────────────────────────────────────────────

    def _id_exists(self, student_id: str) -> bool:
        return any(s.student_id == student_id.upper() for s in self.students)

    def _find(self, student_id: str) -> Optional[Student]:
        sid = student_id.strip().upper()
        for s in self.students:
            if s.student_id == sid:
                return s
        return None

    # ─── CRUD OPERATIONS ─────────────────────────────────────────────────────

    def add_student(self, student_id: str, name: str, grade: float) -> str:
        if not student_id.strip():
            return "ERROR: Student ID cannot be empty."
        if not name.strip():
            return "ERROR: Name cannot be empty."
        if not (0 <= grade <= 100):
            return "ERROR: Grade must be between 0 and 100."
        if self._id_exists(student_id):
            return f"ERROR: Student ID '{student_id.upper()}' already exists."

        student = Student(student_id, name, grade)
        self.students.append(student)
        self._save()
        return f"SUCCESS: Student '{student.name}' added with ID {student.student_id}."

    def update_student(
        self,
        student_id: str,
        name: Optional[str] = None,
        grade: Optional[float] = None,
    ) -> str:
        student = self._find(student_id)
        if not student:
            return f"ERROR: No student found with ID '{student_id.upper()}'."
        if name is not None:
            if not name.strip():
                return "ERROR: Name cannot be empty."
            student.name = name.strip().title()
        if grade is not None:
            if not (0 <= grade <= 100):
                return "ERROR: Grade must be between 0 and 100."
            student.grade = float(grade)
        self._save()
        return f"SUCCESS: Student '{student.student_id}' updated."

    def delete_student(self, student_id: str) -> str:
        student = self._find(student_id)
        if not student:
            return f"ERROR: No student found with ID '{student_id.upper()}'."
        self.students.remove(student)
        self._save()
        return f"SUCCESS: Student '{student.name}' ({student.student_id}) deleted."

    def get_student(self, student_id: str) -> Optional[Student]:
        return self._find(student_id)

    def list_students(self) -> List[Student]:
        return sorted(self.students, key=lambda s: s.student_id)

    # ─── STATS ───────────────────────────────────────────────────────────────

    def statistics(self) -> dict:
        if not self.students:
            return {}
        grades = [s.grade for s in self.students]
        return {
            "count": len(grades),
            "average": sum(grades) / len(grades),
            "highest": max(grades),
            "lowest": min(grades),
            "passing": sum(1 for g in grades if g >= 60),
            "failing": sum(1 for g in grades if g < 60),
        }
