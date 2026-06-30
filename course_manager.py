"""
CourseManager Class - Course Registration System
=================================================

TEAM MEMBER ASSIGNED TO THIS CLASS:
Name: David Azuka
Student ID: 000978013
Date Completed: 03/12/2025

PURPOSE:
Manages the collection of all courses in the system. Handles loading/saving
course data from/to CSV file and provides CRUD operations for courses.

RESPONSIBILITIES:
- Load course data from courses.csv file
- Save course data back to courses.csv file
- Add new courses to the system
- Remove courses from the system
- Search for courses by code or name
- Display course information
- Edit existing course information
- Update enrollment counts

FILE DEPENDENCIES:
- courses.csv (data file)
- course.py (Course class)
- enrollments.csv (to count enrollments)

"""

from course import Course


class CourseManager:
    def __init__(self):
        """
        Initialize the CourseManager.

        Creates an empty list of courses and loads data from courses.csv file.

        Implementation Notes:
        - Initialize empty _courses list (private attribute)
        - Call read_courses_file() to load existing data

        Author: David Azuka
        Date: 03/12/25
        Version: 1.0
        """
        # Initialize _courses as empty list
        self._courses = []
        # Load existing data from file
        self.read_courses_file()

    @property
    def courses(self):
        """
        Get the list of all courses.

        Returns:
            list: List of Course objects

        Author: David Azuka
        Date: 03/12/25
        """
        return self._courses

    def read_courses_file(self):
        """
        Read course data from courses.csv and populate the courses list.

        File Format:
        course_code,course_name,instructor,credits,capacity

        Implementation Notes:
        - Open courses.csv for reading
        - Skip the header line
        - For each data line, split by comma and create Course object
        - Add each Course to _courses list
        - Handle FileNotFoundError if file doesn't exist

        Author: David Azuka
        Date: 03/12/25
        """
        self._courses = []

        try:
            with open("courses.csv", "r", encoding="utf-8") as file:
                # Skip header line
                header = file.readline()

                # Read each remaining line
                for line in file:
                    line = line.strip()
                    if not line:
                        continue

                    parts = line.split(",")
                    # Expect exactly 5 columns
                    if len(parts) != 5:
                        continue

                    course_code, course_name, instructor, credits_str, capacity_str = parts

                    try:
                        credits = int(credits_str)
                        capacity = int(capacity_str)
                    except ValueError:
                        # Skip any malformed numeric data
                        print(f"Warning: Invalid numeric data in line: {line}")
                        continue

                    course = Course(
                        course_code.strip(),
                        course_name.strip(),
                        instructor.strip(),
                        credits,
                        capacity,
                    )
                    self._courses.append(course)

        except FileNotFoundError:
            # File does not exist yet; start with empty list
            print("Warning: courses.csv not found. Starting with an empty course list.")

    def write_courses_to_file(self):
        """
        Write all course data to courses.csv file.

        Writes header line followed by all courses in CSV format.

        Implementation Notes:
        - Open courses.csv for writing (will overwrite existing)
        - Write header: "course_code,course_name,instructor,credits,capacity"
        - For each course, write their to_csv_format() output

        Author: David Azuka
        Date: 03/12/25
        """
        with open("courses.csv", "w", encoding="utf-8") as file:
            # Write header
            file.write("course_code,course_name,instructor,credits,capacity\n")
            # Write each course using its CSV representation
            for course in self._courses:
                # Assuming Course has to_csv_format() -> "code,name,instructor,credits,capacity"
                file.write(course.to_csv_format() + "\n")

    def add_course(self):
        """
        Add a new course to the system through user input.

        Prompts:
        - Enter course code (e.g., CPRG216):
        - Enter course name:
        - Enter instructor name:
        - Enter number of credits (1-4):
        - Enter course capacity:

        Implementation Notes:
        - Check if course code already exists before adding
        - Convert credits and capacity to int
        - Add course to _courses list
        - Call write_courses_to_file() to save
        - Print confirmation or error message

        Author: David Azuka
        Date: 03/12/25
        """
        code = input("Enter course code (e.g., CPRG216): ").strip().upper()

        # Check for duplicate course code
        if self.find_course_by_code(code) is not None:
            print(f"Error: Course with code {code} already exists.")
            return

        name = input("Enter course name: ").strip()
        instructor = input("Enter instructor name: ").strip()

        # Get and validate credits
        while True:
            credits_str = input("Enter number of credits (1-4): ").strip()
            try:
                credits = int(credits_str)
                if credits < 1 or credits > 4:
                    print("Credits must be between 1 and 4.")
                    continue
                break
            except ValueError:
                print("Invalid input. Please enter a number between 1 and 4.")

        # Get and validate capacity
        while True:
            capacity_str = input("Enter course capacity: ").strip()
            try:
                capacity = int(capacity_str)
                if capacity <= 0:
                    print("Capacity must be a positive number.")
                    continue
                break
            except ValueError:
                print("Invalid input. Please enter a positive integer.")

        # Create and add course
        course = Course(code, name, instructor, credits, capacity)
        self._courses.append(course)

        # Save to file
        self.write_courses_to_file()

        print(f"Course {code} - {name} added successfully.")

    def remove_course(self):
        """
        Remove a course from the system by course code.

        Prompts:
        - Enter course code to remove:

        Outputs:
        - If found: "Course [CODE] - [NAME] removed successfully."
        - If not found: "Error: No course found with code [CODE]"

        Implementation Notes:
        - Search _courses list for matching course_code
        - If found, remove from list and save to file
        - If not found, display error message

        Author: David Azuka
        Date: 03/12/25
        """
        code = input("Enter course code to remove: ").strip().upper()

        for course in self._courses:
            if course.course_code.upper() == code:
                self._courses.remove(course)
                self.write_courses_to_file()
                print(
                    f"Course {course.course_code} - {course.course_name} removed successfully.")
                return

        print(f"Error: No course found with code {code}")

    def search_course_by_code(self):
        """
        Search for a course by its code and display its information.

        Prompts:
        - Enter course code to search:

        Outputs:
        - If found: Display course using display_course_info()
        - If not found: "Error: No course found with code [CODE]"

        Returns:
            Course or None: The found Course object, or None if not found

        Author: David Azuka
        Date: 03/12/25
        """
        code = input("Enter course code to search: ").strip().upper()

        for course in self._courses:
            if course.course_code.upper() == code:
                self.display_course_info(course)
                return course

        print(f"Error: No course found with code {code}")
        return None

    def search_courses_by_name(self):
        """
        Search for courses by name and display results.

        Searches for partial matches in course names (case-insensitive).

        Prompts:
        - Enter course name to search:

        Outputs:
        - If found: Display all matching courses
        - If not found: "No courses found matching '[name]'"

        Author: David Azuka
        Date: 03/12/25
        """
        term = input("Enter course name to search: ").strip().lower()

        matches = [
            course for course in self._courses
            if term in course.course_name.lower()
        ]

        if not matches:
            print(f"No courses found matching '{term}'")
            return

        print(f"Found {len(matches)} course(s) matching '{term}':")
        print()
        for course in matches:
            self.display_course_info(course)
            print()

    def edit_course_info(self):
        """
        Edit an existing course's information.

        Prompts:
        - Enter course code to edit:
        - Enter new course name (or press Enter to skip):
        - Enter new instructor (or press Enter to skip):
        - Enter new credits 1-4 (or press Enter to skip):
        - Enter new capacity (or press Enter to skip):

        Outputs:
        - If found: "Course [CODE] updated successfully!"
        - If not found: "Error: No course found with code [CODE]"

        Implementation Notes:
        - Only update fields where user provides input
        - Save to file after successful edit

        Author: David Azuka
        Date: 03/12/25
        """
        code = input("Enter course code to edit: ").strip().upper()
        course = self.find_course_by_code(code)

        if course is None:
            print(f"Error: No course found with code {code}")
            return

        print("Leave a field blank and press Enter to keep the current value.")
        print()

        # Current values shown in brackets
        new_name = input(
            f"Enter new course name (current: {course.course_name}): ").strip()
        new_instructor = input(
            f"Enter new instructor (current: {course.instructor}): ").strip()
        new_credits = input(
            f"Enter new credits 1-4 (current: {course.credits}): ").strip()
        new_capacity = input(
            f"Enter new capacity (current: {course.capacity}): ").strip()

        if new_name:
            course.course_name = new_name

        if new_instructor:
            course.instructor = new_instructor

        if new_credits:
            try:
                credits = int(new_credits)
                if 1 <= credits <= 4:
                    course.credits = credits
                else:
                    print(
                        "Invalid credits value (must be 1-4). Keeping previous value.")
            except ValueError:
                print("Invalid credits value. Keeping previous value.")

        if new_capacity:
            try:
                capacity = int(new_capacity)
                if capacity > 0:
                    course.capacity = capacity
                else:
                    print(
                        "Invalid capacity (must be positive). Keeping previous value.")
            except ValueError:
                print("Invalid capacity. Keeping previous value.")

        # Save changes
        self.write_courses_to_file()
        print(f"Course {course.course_code} updated successfully!")

    def display_course_info(self, course):
        """
        Display detailed information for a single course.

        Format:
        ==========================================
        COURSE INFORMATION
        ==========================================
        Course Code:  [code]
        Course Name:  [name]
        Instructor:   [instructor]
        Credits:      [credits]
        Capacity:     [capacity]
        Enrolled:     [enrolled_count]
        Available:    [available seats]
        Status:       [Full/Available]
        ==========================================

        Parameters:
            course (Course): The course object to display

        Author: David Azuka
        Date: 03/12/25
        """
        enrolled = getattr(course, "enrolled_count", 0)
        available = course.capacity - enrolled
        if available < 0:
            available = 0

        # Assume Course has is_full() method
        status = "Full" if course.is_full() else "Available"
        border_line = "=========================================="
        print(border_line)
        print("COURSE INFORMATION")
        print(border_line)
        print(f"Course Code:  {course.course_code}")
        print(f"Course Name:  {course.course_name}")
        print(f"Instructor:   {course.instructor}")
        print(f"Credits:      {course.credits}")
        print(f"Capacity:     {course.capacity}")
        print(f"Enrolled:     {enrolled}")
        print(f"Available:    {available}")
        print(f"Status:       {status}")
        print(border_line)

    def display_courses_list(self):
        """
        Display all courses in a formatted table.

        Format:
        ============================================================================================
        COURSE LIST
        ============================================================================================
        Code      Course Name                  Instructor        Credits  Enrolled  Capacity  Status
        --------------------------------------------------------------------------------------------
        CPRG216   Python Programming           Dr. Anderson      3        12        30        Open
        CPRG251   OOP Programming              Prof. Martinez    4        25        25        Full
        ============================================================================================
        Total Courses: [count]

        Author: David Azuka
        Date: 03/12/25
        """
        print("=" * 91)
        print("COURSE LIST")
        print("=" * 91)
        print(
            "Code      "
            "Course Name                  "
            "Instructor        "
            "Credits  Enrolled  Capacity  Status"
        )
        print("-" * 91)

        for course in self._courses:
            enrolled = getattr(course, "enrolled_count", 0)
            status = "Full" if course.is_full() else "Open"

            print(
                f"{course.course_code:<9}"
                f"{course.course_name:<30}"
                f"{course.instructor:<18}"
                f"{course.credits:<8}"
                f"{enrolled:<9}"
                f"{course.capacity:<9}"
                f"{status}"
            )

        print("=" * 91)
        print(f"Total Courses: {len(self._courses)}")

    def get_course_count(self):
        """
        Get the total number of courses in the system.

        Returns:
            int: Number of courses

        Author: David Azuka
        Date: 03/12/25
        """
        return len(self._courses)

    def find_course_by_code(self, course_code):
        """
        Find and return a course by its code (helper method for other classes).

        Parameters:
            course_code (str): The course code to search for

        Returns:
            Course or None: The Course object if found, None otherwise

        Author: David Azuka
        Date: 03/12/25
        """
        code = course_code.strip().upper()
        for course in self._courses:
            if course.course_code.upper() == code:
                return course
        return None

    def update_enrollment_counts(self, enrollment_manager):
        """
        Update enrollment counts for all courses based on actual enrollments.

        Parameters:
            enrollment_manager: EnrollmentManager object to get enrollment data

        Implementation Notes:
        - For each course, count how many enrollments exist
        - Call course.set_enrolled_count() with the count

        Author: David Azuka
        Date: 03/12/25
        """
        for course in self._courses:
            count = 0
            # Access the private _enrollments list
            for enrollment in enrollment_manager._enrollments:
                # enrollment is a dict, not an object
                if enrollment["course_code"].upper() == course.course_code.upper():
                    count += 1
            

            # Update the course's enrolled_count
            course.set_enrolled_count(count)


# ==============================================================================
# TESTING CODE (Do not modify)
# ==============================================================================

def test_course_manager():
    """Test the CourseManager class implementation."""
    print("=" * 70)
    print("TESTING COURSE MANAGER CLASS")
    print("=" * 70)
    print()

    # Test 1: Initialize and load data
    print("Test 1: Initialize CourseManager...")
    manager = CourseManager()
    print(f"✓ Manager created")
    print(f"  Courses loaded: {manager.get_course_count()}")
    print()

    # Test 2: Display all courses
    print("Test 2: Display all courses...")
    manager.display_courses_list()
    print()

    # Test 3: Find course by code
    print("Test 3: Find course by code...")
    course = manager.find_course_by_code("CPRG216")
    if course:
        print(f"✓ Found: {course}")
        manager.display_course_info(course)
    print()


if __name__ == "__main__":
    test_course_manager()


# ==============================================================================
# GRADING RUBRIC
# ==============================================================================
"""
COURSE MANAGER CLASS RUBRIC (20 points total)

1. Constructor and File Loading - 4 points
   [4] Correctly initializes list and loads from file with error handling
   [3] Loads data but minor issues
   [2] Loads data but significant issues
   [1] Constructor exists but doesn't load properly
   [0] Not implemented or doesn't work

2. File Writing - 2 points
   [2] Correctly writes all courses to CSV file
   [1] Writes to file but format issues
   [0] Not implemented or doesn't work

3. Add Course Method - 3 points
   [3] Prompts for all info, checks duplicates, adds to list, saves
   [2] Works but missing some functionality
   [1] Partially working
   [0] Not implemented

4. Remove Course Method - 2 points
   [2] Finds course, removes, saves, appropriate messages
   [1] Works but issues
   [0] Not implemented

5. Search Methods - 3 points
   [3] Both search methods work correctly
   [2] Both work but minor issues
   [1] One works correctly
   [0] Not implemented

6. Edit Course Method - 2 points
   [2] Allows editing all fields, handles empty input, saves
   [1] Works but issues
   [0] Not implemented

7. Display Methods - 2 points
   [2] Both display methods format correctly
   [1] Display works but formatting issues
   [0] Not implemented

8. Helper Methods - 2 points
   [2] find_course_by_code() and update_enrollment_counts() work
   [1] One method works
   [0] Not implemented

TOTAL: ___ / 20 points

NOTES:
"""
