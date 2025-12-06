import csv
import os
from collections import defaultdict

file_path = 'data/enrollments.csv'

def file_exists(file_path=file_path):
    return os.path.exists(file_path)

def is_empty_csv(file_path=file_path):
    return os.stat(file_path).st_size == 0

#FUNCTIONS TO OBTAIN AND ORGANIZE STUDENT ENROLLMENTS DATA
def load_student_enrollments(student_id, file_path=file_path): #loads student enrollments only
    enrollments = []
    
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        
        for row in data_reader:
            if row['id'] == student_id:
                enrollments.append(row)
    
    sorted_enrollments = sorted(enrollments, key=lambda x: int(x['course_id'][-1]))
    return sorted_enrollments

def available_student_semesters(student_id): #Shows the available semesters in a normal list
    semesters = []
    enrollments = load_student_enrollments(str(student_id))
    
    for enrollment in enrollments:
        semester_number = enrollment['course_id'][-1]
        if semester_number not in semesters:
            semesters.append(semester_number)
    return semesters
    
def sort_enrollments_by_semester(enrollments, semester): #This sorts the enrollments by semester
    student_semesters = defaultdict(dict)
    
    for enrollment in enrollments:
        course_id = enrollment['course_id']    
        semester_number = int(course_id[-1])
        
        if semester.lower() == 'all':
            grade = enrollment['grade']
            student_semesters[semester_number][course_id] = grade
        else:
            if semester_number == int(semester):
                grade = enrollment['grade']
                student_semesters[semester_number][course_id] = grade
    return student_semesters

def get_user_semesters_data(student_id, semester='all'): #This returns the student data per semester
    enrollments = load_student_enrollments(str(student_id))
    student_semesters = sort_enrollments_by_semester(enrollments, semester)
    return student_semesters

#FUNCTIONS TO ADD, MODIFY, AND DELETE STUDENT ENROLLMENT DATA
def load_enrollments(file_path=file_path): #this loads all students enrollments
    enrollments = defaultdict(dict)
    
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        
        for row in data_reader:
            enrollments[row['id']][row['course_id']] = row['grade']
        
    return enrollments

def save_enrollments(student_enrollments, file_path=file_path): #this receives an enrollment nested dictionary and rewrites every line with modifications included
    with open(file_path, mode='w', newline='') as file:
        fieldnames = ['id', 'course_id', 'grade']
        data_writer = csv.DictWriter(file, fieldnames=fieldnames)
        data_writer.writeheader()
        
        for id, enrollments in student_enrollments.items():
            for course, grade in enrollments.items():
                row = {"id": id, "course_id": course, "grade": grade}
                data_writer.writerow(row)  

def course_enrollment_exists(student_id, course_id, file_path=file_path): #This checks if there is an enrollment from a student in a specific course
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        
        for row in data_reader:
            if row['id'] == str(student_id) and row['course_id'] == course_id.upper():
                return True
    return False

def add_student_enrollment(student_id, course_id, grade): #This appends a student enrollment to the database
    course_data = [f'{student_id}', f'{course_id.upper()}', f'{grade}']
    
    with open(file_path, mode='a', newline='') as file:
        data_writer = csv.writer(file)
        
        if not file_exists() or is_empty_csv():
            data_writer.writerow(['id', 'course_id', 'grade'])
        
        if not course_enrollment_exists(student_id, course_id):
            data_writer.writerow(course_data)
            return True
    return False

def modify_student_enrollment(student_id, course_id, grade): #This modifies a student enrollment data in a specific course
    enrollments = load_enrollments()
    if str(student_id) in enrollments:
        if course_id.upper() in enrollments[str(student_id)]:
            enrollments[str(student_id)][course_id.upper()] = grade
            save_enrollments(enrollments)
            return True
    return False

def delete_student_enrollment(student_id, course_id): #This deletes a student enrollment data in a specific course
    enrollments = load_enrollments()
    if str(student_id) in enrollments:
        if course_id.upper() in enrollments[str(student_id)]:
            del enrollments[str(student_id)][course_id.upper()]
            save_enrollments(enrollments)
            return True
    return False