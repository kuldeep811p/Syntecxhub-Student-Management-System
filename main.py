#!/usr/bin/env python3
"""
Student Management System — CLI
================================
Commands:
  add      Add a new student
  update   Update an existing student's name and/or grade
  delete   Delete a student by ID
  view     View a single student by ID
  list     List all students
  stats    Show class statistics
  help     Show this help message
  exit     Quit the program
"""

import os
import sys

# Allow running from any directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from manager import StudentManager

# ─── DISPLAY HELPERS ─────────────────────────────────────────────────────────

WIDTH = 52

def banner():
    print("\n" + "═" * WIDTH)
    print("  🎓  STUDENT MANAGEMENT SYSTEM".center(WIDTH))
    print("       Powered by Python + JSON".center(WIDTH))
    print("═" * WIDTH)

def divider():
    print("─" * WIDTH)

def header(title: str):
    print(f"\n{'─' * WIDTH}")
    print(f"  {title}")
    print(f"{'─' * WIDTH}")

def print_student_row(s, index=None):
    prefix = f"{index:>3}. " if index is not None else "     "
    grade_bar = grade_visual(s.grade)
    print(f"{prefix}{s.student_id:<10} {s.name:<20} {s.grade:>5.1f}  {s.grade_letter()}  {grade_bar}")

def grade_visual(grade: float) -> str:
    filled = int(grade / 10)
    bar = "█" * filled + "░" * (10 - filled)
    return f"[{bar}]"

def print_table_header():
    print(f"\n  {'ID':<10} {'Name':<20} {'Grade':>5}  {'L'}  {'Progress'}")
    print(f"  {'─'*10} {'─'*20} {'─'*5}  {'─'}  {'─'*12}")

def prompt(label: str) -> str:
    return input(f"  ► {label}: ").strip()

def ok(msg: str):
    print(f"\n  ✅  {msg}")

def err(msg: str):
    print(f"\n  ❌  {msg}")

def info(msg: str):
    print(f"\n  ℹ️   {msg}")

# ─── INPUT HELPERS ───────────────────────────────────────────────────────────

def get_grade(label="Grade (0-100)") -> float | None:
    raw = prompt(label)
    try:
        g = float(raw)
        if not (0 <= g <= 100):
            err("Grade must be between 0 and 100.")
            return None
        return g
    except ValueError:
        err("Invalid grade. Please enter a number.")
        return None

# ─── COMMANDS ────────────────────────────────────────────────────────────────

def cmd_add(mgr: StudentManager):
    header("➕  ADD NEW STUDENT")
    sid   = prompt("Student ID (e.g. STU001)")
    name  = prompt("Full Name")
    grade = get_grade()
    if grade is None:
        return
    result = mgr.add_student(sid, name, grade)
    ok(result) if result.startswith("SUCCESS") else err(result)


def cmd_update(mgr: StudentManager):
    header("✏️   UPDATE STUDENT")
    sid = prompt("Student ID to update")
    student = mgr.get_student(sid)
    if not student:
        err(f"No student found with ID '{sid.upper()}'.")
        return

    print(f"\n  Current record:\n{student}\n")
    print("  (Leave blank to keep current value)")

    new_name  = prompt(f"New name  [{student.name}]")
    new_grade = prompt(f"New grade [{student.grade}]")

    name_arg  = new_name  if new_name  else None
    grade_arg = None
    if new_grade:
        try:
            grade_arg = float(new_grade)
        except ValueError:
            err("Invalid grade entered. Update cancelled.")
            return

    result = mgr.update_student(sid, name=name_arg, grade=grade_arg)
    ok(result) if result.startswith("SUCCESS") else err(result)


def cmd_delete(mgr: StudentManager):
    header("🗑️   DELETE STUDENT")
    sid = prompt("Student ID to delete")
    student = mgr.get_student(sid)
    if not student:
        err(f"No student found with ID '{sid.upper()}'.")
        return

    print(f"\n  Record to delete:\n{student}\n")
    confirm = prompt("Are you sure? Type YES to confirm").upper()
    if confirm != "YES":
        info("Delete cancelled.")
        return

    result = mgr.delete_student(sid)
    ok(result) if result.startswith("SUCCESS") else err(result)


def cmd_view(mgr: StudentManager):
    header("🔍  VIEW STUDENT")
    sid     = prompt("Student ID")
    student = mgr.get_student(sid)
    if not student:
        err(f"No student found with ID '{sid.upper()}'.")
        return
    print(f"\n{student}")
    print(f"  Progress : {grade_visual(student.grade)}")


def cmd_list(mgr: StudentManager):
    header("📋  ALL STUDENTS")
    students = mgr.list_students()
    if not students:
        info("No students found. Use 'add' to get started.")
        return

    print_table_header()
    for i, s in enumerate(students, 1):
        print_student_row(s, i)
    divider()
    print(f"  Total: {len(students)} student{'s' if len(students) != 1 else ''}")


def cmd_stats(mgr: StudentManager):
    header("📊  CLASS STATISTICS")
    stats = mgr.statistics()
    if not stats:
        info("No student data available yet.")
        return

    print(f"\n  Total Students : {stats['count']}")
    print(f"  Average Grade  : {stats['average']:.2f}  ({grade_visual(stats['average'])})")
    print(f"  Highest Grade  : {stats['highest']:.1f}")
    print(f"  Lowest Grade   : {stats['lowest']:.1f}")
    print(f"  Passing (≥60)  : {stats['passing']}")
    print(f"  Failing  (<60) : {stats['failing']}")


def cmd_help():
    print("""
  ┌─────────────────────────────────────────────┐
  │              AVAILABLE COMMANDS             │
  ├──────────┬──────────────────────────────────┤
  │  add     │ Add a new student record         │
  │  update  │ Update name or grade             │
  │  delete  │ Delete a student by ID           │
  │  view    │ View a single student's details  │
  │  list    │ List all students in a table     │
  │  stats   │ Show class-wide statistics       │
  │  help    │ Show this menu                   │
  │  exit    │ Quit the program                 │
  └──────────┴──────────────────────────────────┘
    """)

# ─── MAIN LOOP ───────────────────────────────────────────────────────────────

def main():
    mgr = StudentManager()
    banner()
    print(f"\n  Data file: students.json")
    print(f"  Type 'help' to see all commands.\n")

    commands = {
        "add":    lambda: cmd_add(mgr),
        "update": lambda: cmd_update(mgr),
        "delete": lambda: cmd_delete(mgr),
        "view":   lambda: cmd_view(mgr),
        "list":   lambda: cmd_list(mgr),
        "stats":  lambda: cmd_stats(mgr),
        "help":   cmd_help,
    }

    while True:
        try:
            cmd = input("\n  SMS> ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\n\n  👋  Goodbye!\n")
            break

        if not cmd:
            continue
        elif cmd in ("exit", "quit", "q"):
            print("\n  👋  Goodbye!\n")
            break
        elif cmd in commands:
            commands[cmd]()
        else:
            err(f"Unknown command '{cmd}'. Type 'help' for a list of commands.")


if __name__ == "__main__":
    main()
