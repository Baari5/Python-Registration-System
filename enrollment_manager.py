"""EnrollmentManager Class - Course Registration System
=====================================================

TEAM MEMBER ASSIGNED TO THIS CLASS:
Name: Cole Cremers
Student ID: 000684425
Date Completed: 03/12/2025

PURPOSE:
Manages student enrollments in courses. Handles loading/saving enrollment
data and provides operations for registering/dropping students from courses.

RESPONSIBILITIES:
- Load enrollment data from enrollments.csv file
- Save enrollment data back to enrollments.csv file
- Register students in courses (with validation)
- Drop students from courses
- Display student schedules
- Display course rosters
- Check enrollment status
- Assign/update grades

DATA FILE FORMAT (enrollments.csv):
student_id,course_code,semester,grade
2023047891,CPRG216,Fall2024,
2023051234,CPRG251,Fall2024,A

NOTE: grade field is empty until assigned

FILE DEPENDENCIES:
- enrollments.csv (data file)
- student_manager.py (StudentManager class)
- course_manager.py (CourseManager class)

"""


class EnrollmentManager:
    def __init__(self, student_manager, course_manager):
        """ Initialize the EnrollmentManager.
        Parameters:
            student_manager (StudentManager): Reference to StudentManager
            course_manager (CourseManager): Reference to CourseManager

        Implementation Notes:
        - Store references to student_manager and course_manager
        - Initialize empty _enrollments list (stores dictionaries)
        - Call read_enrollments_file() to load existing data
        - Update course enrollment counts
        Author: Cole Cremers
        Date: 12/2/2025
        Version: 1.0
        """
        # store ref to other managers
        self._student_manager = student_manager
        self._course_manager = course_manager

        # hold enrollment dict
        self._enrollments = []

        # load enrollments from CSV
        self.read_enrollments_file()


    def read_enrollments_file(self):
        """Read enrollment data from enrollments.csv.

        File Format:
        student_id,course_code,semester,grade

        Each enrollment is stored as a dictionary:
        {
            'student_id': 2023047891,
            'course_code': 'CPRG216',
            'semester': 'Fall2024',
            'grade': ''  # Empty string if no grade yet
        }

        Implementation Notes:
        - Open enrollments.csv for reading
        - Skip header line
        - For each line, create a dictionary and add to _enrollments
        - Handle FileNotFoundError

        Author: Cole Cremers
        Date: 12/2/2025
        """
        self._enrollments = []

        try:
            with open("enrollments.csv", "r") as f:
                # skip header
                _header = f.readline()

                for line in f:
                    line = line.strip()
                    if not line:
                        continue

                    # use comma and tab to avoid excel breaking file again
                    parts = line.replace("\t", ",").split(",")
                    if len(parts) != 4:
                        continue

                    student_id_str, course_code, semester, grade = parts

                    try:
                        student_id = int(student_id_str)

                    except ValueError:
                     # skip bad data
                        continue

                enrollment = {
                    "student_id": student_id,
                    "course_code": course_code,
                    "semester": semester,
                    "grade": grade,
                }
                self._enrollments.append(enrollment)

        # file not found? build new file
        except FileNotFoundError:
            self._enrollments = []
            self.write_enrollments_to_file()

    def write_enrollments_to_file(self):
        """Write all enrollment data to enrollments.csv file.

        Writes header line followed by all enrollments.

        Implementation Notes:
        - Open enrollments.csv for writing
        - Write header: "student_id,course_code,semester,grade"
        - For each enrollment dictionary, write CSV line

        Author: Cole Cremers
        Date: 12/2/2025
        """
        with open("enrollments.csv", "w") as f:
            f.write("student_id,course_code, semester, grade\n")
            for e in self._enrollments:
                student_id = e["student_id"]
                course_code = e["course_code"]
                semester = e["semester"]
                grade = e["grade"]
                f.write(f"{student_id},{course_code},{semester},{grade}\n")

    def register_student_in_course(self):
        """Register a student in a course through user input.

        Prompts:
        - Enter student ID:
        - Enter course code:
        - Enter semester (e.g., Fall2024):

        Validation:
        - Student must exist in system
        - Course must exist in system
        - Course must not be full
        - Student must not already be enrolled in this course

        Outputs:
        - Success: "Student [Name] successfully registered in [Course Name]"
        - Error messages for validation failures

        Implementation Notes:
        - Check all validations before adding
        - Add new enrollment dictionary to _enrollments list
        - Update course enrollment count
        - Save to file

        Author: Cole Cremers
        Date: 12/2/2025
        """
        # request student id from user
        student_id_input = input("Enter Student ID: ").strip()
        if not student_id_input.isdigit():
            print("Error: Please only input your designated student ID")
            return
        student_id = int(student_id_input)

        # request course code and semester
        course_code = input("Please enter course code: ").strip().upper()
        semester = input(
            "Please enter your semester (e.g. Fall 1999): ").strip()

        # validate user is real and in system
        student = self._student_manager.find_student_by_id(student_id)
        if student is None:
            print("Error: Provided student does not exsist in system.")
            return

        # validate course is real and in system
        course = self._course_manager.find_course_by_code(course_code)
        if course is None:
            print("Error: Course does nto exsist in system, please verify course code.")
            return

        # validate student isnt already in course
        if self.is_student_enrolled_in_course(student_id, course_code):
            print("Error: Student is already enrolled in this course.")
            return

        # validate course isnt full
        current_count = self.get_enrollment_count_for_course(course_code)
        if current_count >= course.capacity:
            print("Error: Course is full. Cannot register anymore students.")
            return

        # if validations passed, creat new enrollment dict (keep grade empy until assigned)
        new_enrollment = {
            "student_id": student_id,
            "course_code": course_code,
            "semester": semester,
            "grade": "",
        }

        # add internal list
        self._enrollments.append(new_enrollment)

        # save to CSV
        self.write_enrollments_to_file()

        # message to student indicating they have been registerd
        print(
            f"student {student.name} successfully registerd in {course.name}")

    def drop_student_from_course(self):
        """Drop a student from a course.

        Prompts:
        - Enter student ID:
        - Enter course code:

        Validation:
        - Enrollment must exist

        Outputs:
        - Success: "Student [Name] dropped from [Course Name]"
        - Error: "Student is not enrolled in this course"

        Implementation Notes:
        - Find matching enrollment
        - Remove from _enrollments list
        - Update course enrollment count
        - Save to file

        Author: Cole Cremers
        Date: 12/2/2025
        """
        # get and validate user ID
        student_id_input = input("Please enter your student ID: ").strip()
        if not student_id_input.isdigit():
            print("Error: Student ID must be a number.")
            return

        student_id = int(student_id_input)

     # get course code
        course_code = input("Please enter your course code:").strip().upper()

        # find enrollment student + course
        indes_to_remove = None
        for i, enrollment in enumerate(self._enrollments):
            if (
                enrollment["student_id"] == student_id and
                enrollment["course_code"] == course_code
            ):
                indes_to_remove = i
                break

        # no match? error and exit
        if indes_to_remove is None:
            print("Error: Student is not enrolled in this class")
            return

        # cleanup for confirmation message
        student = self._student_manager.find_student_by_id(student_id)
        course = self._course_manager.find_course_by_code(course_code)

        student_name = student.name if student else str(student_id)
        course_name = course.name if course else course_code

        # remove enrollment from list
        del self._enrollments[indes_to_remove]

        # save data to CSV
        self.write_enrollments_to_file()

        # confirmation MSG
        print(f"Student {student_name} dropped from {course_name}")

    def display_student_schedule(self):
        """Display all courses a student is enrolled in.

        Prompts:
        - Enter student ID:

        Format:
        ==========================================
        SCHEDULE FOR: [Student Name]
        ==========================================
        Code      Course Name              Semester    Grade
        ----------------------------------------------------------
        CPRG216   Python Programming       Fall2024    -
        DMIT1508  Database Fundamentals    Fall2024    A
        ==========================================
        Total Courses: [count]
        Total Credits: [sum of credits]

        Author: Cole Cremers
        Date: 12/2/2025
        """
        # get and verify student ID
        student_id_input = input("Please Enter Student ID:").strip()
        if not student_id_input.isdigit():
            print("Error: Please verify your student ID")
            return

        student_id = int(student_id_input)

        # confirm student ID is real
        student = self._student_manager.find_student_by_id(student_id)
        if student is None:
            print("Error: Student ID does not exist within system.")
            return

        # get all enrolled classes for student
        enrollments = self.get_student_enrollments(student_id)

        # no enrolled classes? indicate that
        if not enrollments:
            print(f"student {student.name} is not enrolled in any classes.")
            return

        # CMD header
        print("=" * 70)
        print(f"SCHEDULE FOR: {student.name}")
        print("=" * 70)
        print(f"{'code':<10}{'Course Name':<25}{'Semester':<15}{'Grade': < 6}")
        print("-" * 70)

        total_courses = 0
        total_credits = 0

        # loop through enrollments#
        for enrollment in enrollments:
            course_code = enrollment["course_code"]
            semester = enrollment["semester"]
            grade = enrollment["grade"] if enrollment["grade"] else "-"

            # look up course for name and credits
            course = self._course_manager.find_course_by_code(course_code)
            if course is not None:
                course_name = course.name
                credits = getattr(course, "credits", 0)
            else:
                course_name = "Unknown"
                credits = 0

            # display 1 row
            print(
                f"{course_code:<10}{course_name:<25}"
                f"{semester:<15}{grade:<6}"
            )

            total_courses += 1
            total_credits += credits

        # footer with totals#
        print("=" * 70)
        print(f"Total Courses: {total_courses}")
        print(f"Total Credits: {total_credits}")

    def display_course_roster(self):
        """Display all students enrolled in a course.

        Prompts:
        - Enter course code:

        Format:
        ==========================================
        ROSTER FOR: [Course Code] - [Course Name]
        ==========================================
        Student ID    Name                    Year    Grade
        ----------------------------------------------------------
        2023047891    Sarah Johnson           1       -
        2023089456    Olivia Anderson         1       A
        ==========================================
        Enrolled: [count] / [capacity]

        Author: Cole Cremers
        Date: 12/2/2025
        """

        # get coursee code from user
        course_code = input("Enter course code: ").strip().upper()

        # look up course to verify its real
        course = self._course_manager.find_course_by_code(course_code)
        if course is None:
            print("Error: Course does not exsist within system.")
            return

        # get enrollments for class
        enrollments = self.get_course_enrollments(course_code)

        # error check in the event no users and enrolled in class.
        if not enrollments:
            print(
                f"No students are currently enrolled in {course.code} - {course.name}.")
            return

        # build header
        print("=" * 70)
        print(f"ROSTER FOR: {course.code} - {course.name}")
        print("=" * 70)
        print(f"{'Student ID':<15}{'Name':<25}{'Year':<8}{'Grade':<6}")
        print("-" * 70)

        # loop through enrollments
        for enrollment in enrollments:
            student_id = enrollment["student_id"]
            grade = enrollment["grade"] if enrollment["grade"] else "-"

            # lookup student name and year
            student = self._student_manager.find_student_by_id(student_id)
            if student is not None:
                name = student.name
                year = getattr(student, "year", "")
            else:
                name = "Unknown"
                year = ""

            # display 1 row
            print(
                f"{student_id:<15}{name:<25}"
                f"{str(year):<8}{grade:<6}"
            )

            # footer with count/capacity
            enrolled_count = len(enrollments)
            capacity = getattr(course, "capacity", None)

            print("=" * 70)
            if capacity is not None:
                print(f"Enrolled: {enrolled_count} / {capacity}")
            else:
                print(f"Enrolled: {enrolled_count}")

    def assign_grade(self):
        """ Assign or update a grade for a student in a course.

        Prompts:
        - Enter student ID:
        - Enter course code:
        - Enter grade (A, A-, B+, B, B-, C+, C, C-, D, F):

        Validation:
        - Enrollment must exist
        - Grade must be valid

        Outputs:
        - Success: "Grade [grade] assigned to [Student Name] for [Course Name]"
        - Error messages for validation failures

        Author: Cole Cremers
        Date: 12/2/2025
        """
        # Get and validate student ID
        student_id_input = input("Enter student ID: ").strip()
        if not student_id_input.isdigit():
            print("Error: Student ID must be a number.")
            return

        student_id = int(student_id_input)

        # Get course code
        course_code = input("Enter course code: ").strip().upper()

        # Get grade and normalize
        grade = input(
            "Enter grade (A, A-, B+, B, B-, C+, C, C-, D, F): "
        ).strip().upper()

        # Validate grade format
        valid_grades = {"A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"}
        if grade not in valid_grades:
            print("Error: Invalid grade entered.")
            return

        # Find the matching enrollment (student + course)
        enrollment_to_update = None
        for enrollment in self._enrollments:
            if (
                enrollment["student_id"] == student_id
                and enrollment["course_code"].upper() == course_code
            ):
                enrollment_to_update = enrollment
                break

        # If no enrollment found → error
        if enrollment_to_update is None:
            print("Error: Enrollment not found for this student and course.")
            return

        # Update the grade in the enrollment dictionary
        enrollment_to_update["grade"] = grade

        # Save all enrollments back to the CSV file
        self.write_enrollments_to_file()

        # Nice confirmation message using names
        student = self._student_manager.find_student_by_id(student_id)
        course = self._course_manager.find_course_by_code(course_code)

        student_name = student.name if student else str(student_id)
        course_name = course.name if course else course_code

        print(f"Grade {grade} assigned to {student_name} for {course_name}.")

    def is_student_enrolled_in_course(self, student_id, course_code):
        """Check if a student is enrolled in a specific course.

        Parameters:
            student_id (int): Student ID to check
            course_code (str): Course code to check

        Returns:
            bool: True if enrolled, False otherwise

        Author: Cole Cremers
        Date: 12/2/2025
        """
        for enrollment in self._enrollments:
            if (
                enrollment["student_id"] == student_id and
                enrollment["course_code"].upper() == course_code.upper()
            ):
                return True
        return False

    def get_student_enrollments(self, student_id):
        """Get all enrollments for a specific student.

        Parameters:
            student_id (int): Student ID

        Returns:
            list: List of enrollment dictionaries for this student

        Author: Cole Cremers
        Date: 12/2/2025
        """
        result = []
        for enrollment in self._enrollments:
            if enrollment["student_id"] == student_id:
                result.append(enrollment)

        return result

    def get_course_enrollments(self, course_code):
        """Get all enrollments for a specific course.

        Parameters:
            course_code (str): Course code

        Returns:
            list: List of enrollment dictionaries for this course

        Author: Cole Cremers
        Date: 12/2/2025
        """
        result = []
        code = course_code.upper()
        for enrollment in self._enrollments:
            if enrollment["course_code"].upper() == code:
                result.append(enrollment)

        return result

    def get_enrollment_count_for_course(self, course_code):
        """Count how many students are enrolled in a course.

        Parameters:
            course_code (str): Course code

        Returns:
            int: Number of students enrolled

        Author: Cole Cremers
        Date: 12/2/2025
        """
        enrollments_for_course = self.get_course_enrollments(course_code)
        return len(enrollments_for_course)

    def display_all_enrollments(self):
        """ Display all enrollments in the system.

        Format:
        =================================================================================
        ALL ENROLLMENTS
        =================================================================================
        Student ID    Student Name           Course Code    Course Name          Semester
        ---------------------------------------------------------------------------------
        2023047891    Sarah Johnson          CPRG216        Python Programming   Fall2024
        2023051234    Michael Chen           CPRG251        OOP Programming      Fall2024
        =================================================================================
        Total Enrollments: [count]

        Author: Cole Cremers
        Date: 12/2/2025
        """
        if not self._enrollments:
            print("No enrollments found.")
            return

        # Header
        print("=" * 100)
        print("ALL ENROLLMENTS")
        print("=" * 100)
        print(
            f"{'Student ID':<15}{'Student Name':<25}"
            f"{'Course Code':<15}{'Course Name':<30}{'Semester':<12}"
        )
        print("-" * 100)

        count = 0

        # Rows
        for enrollment in self._enrollments:
            student_id = enrollment["student_id"]
            course_code = enrollment["course_code"]
            semester = enrollment["semester"]

            # Look up student and course for names
            student = self._student_manager.find_student_by_id(student_id)
            course = self._course_manager.find_course_by_code(course_code)

            student_name = f"{student.first_name} {student.last_name}" if student else "Unknown"
            course_name = course.course_name if course else "Unknown"

            print(
                f"{student_id:<15}{student_name:<25}"
                f"{course_code:<15}{course_name:<30}{semester:<12}"
            )

            count += 1

        # Footer
        print("=" * 100)
        print(f"Total Enrollments: {count}")

    def get_total_enrollments(self):
        """
        Get the total number of enrollment records.

        Returns:
            int: Total enrollments
        """
        return len(self._enrollments)

    def get_course_with_highest_enrollment(self):
        """
        Find the course with the highest number of enrollments.

        Returns:
            (Course or None, int):
                - Course object with the highest enrollment (or None if no enrollments)
                - Enrollment count for that course
        """
        if not self._enrollments:
            return None, 0

        # Count enrollments per course_code
        counts = {}
        for enrollment in self._enrollments:
            code = enrollment["course_code"].upper()
            counts[code] = counts.get(code, 0) + 1

        # Find the course_code with the maximum count
        top_code_id = max(counts, key=counts.get)
        top_count = counts[top_code_id]

        # Look up the Course object from CourseManager
        top_course = self._course_manager.find_course_by_code(top_code_id)

        return top_course, top_count


# ==============================================================================
# TESTING CODE (Do not modify)
# ==============================================================================

def test_enrollment_manager():
    """Test the EnrollmentManager class implementation."""
    print("=" * 70)
    print("TESTING ENROLLMENT MANAGER CLASS")
    print("=" * 70)
    print()

    # Note: This test requires StudentManager and CourseManager
    # to be implemented first

    from student_manager import StudentManager
    from course_manager import CourseManager

    print("Test 1: Initialize EnrollmentManager...")
    student_mgr = StudentManager()
    course_mgr = CourseManager()
    enrollment_mgr = EnrollmentManager(student_mgr, course_mgr)
    print("✓ Manager created")
    print()

    print("Test 2: Display all enrollments...")
    enrollment_mgr.display_all_enrollments()
    print()


if __name__ == "__main__":
    test_enrollment_manager()


# ==============================================================================
# GRADING RUBRIC
# ==============================================================================
"""
ENROLLMENT MANAGER CLASS RUBRIC (20 points total)

1. Constructor and File Loading - 3 points
   [3] Correctly initializes, loads file, updates course counts
   [2] Loads but minor issues
   [1] Partial implementation
   [0] Not implemented

2. File Writing - 2 points
   [2] Correctly writes enrollments to CSV
   [1] Writes but format issues
   [0] Not implemented

3. Register Student Method - 4 points
   [4] All validations work (student exists, course exists, not full, not duplicate)
   [3] Most validations work
   [2] Some validations work
   [1] Registers but no validation
   [0] Not implemented

4. Drop Student Method - 2 points
   [2] Finds enrollment, removes, updates count, saves
   [1] Works but issues
   [0] Not implemented

5. Display Schedule Method - 3 points
   [3] Shows all student courses with formatted table and totals
   [2] Shows courses but formatting/totals issues
   [1] Partial implementation
   [0] Not implemented

6. Display Roster Method - 3 points
   [3] Shows all course students with formatted table
   [2] Shows students but formatting issues
   [1] Partial implementation
   [0] Not implemented

7. Assign Grade Method - 2 points
   [2] Validates enrollment, updates grade, saves
   [1] Works but validation issues
   [0] Not implemented

8. Helper Methods - 1 point
   [1] All helper methods work correctly
   [0] Missing or not working

TOTAL: ___ / 20 points

NOTES:
"""
