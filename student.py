class Student:
    """Represents a single student record."""

    def __init__(self, student_id: str, name: str, grade: float):
        self.student_id = student_id.strip().upper()
        self.name = name.strip().title()
        self.grade = float(grade)

    def grade_letter(self) -> str:
        if self.grade >= 90:
            return "A"
        elif self.grade >= 80:
            return "B"
        elif self.grade >= 70:
            return "C"
        elif self.grade >= 60:
            return "D"
        else:
            return "F"

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "grade": self.grade,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            grade=float(data["grade"]),
        )

    def __str__(self) -> str:
        return (
            f"  ID    : {self.student_id}\n"
            f"  Name  : {self.name}\n"
            f"  Grade : {self.grade:.1f}  ({self.grade_letter()})"
        )
