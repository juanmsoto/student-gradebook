import csv
import os

file_path = 'data/courses.csv'

def is_empty_csv(file_path):
    if os.path.isfile(file_path):
        with open(file_path, mode='r') as file:
            csv_reader = csv.reader(file)
            return len(list(csv_reader)) < 1
    return True

def course_exists(course_id, file_path=file_path):
    with open(file_path, mode='r') as file:
        data_reader = csv.reader(file)
        try:
            next(data_reader)  # Skip headers
        except StopIteration:
            return False
        
        for row in data_reader:
            if row[0].upper() == course_id.upper():
                return True
    return False

def get_courses(file_path=file_path):
    sort_courses_by_semester(file_path)
    data = {}
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        for row in data_reader:
            data[row['course_id']] = row['course_name']
    return data

def get_course_name(course_id, file_path=file_path):
    with open(file_path, mode='r') as file:
        data_reader = csv.reader(file)
        try:
            next(data_reader)  # Skip headers
        except StopIteration:
            return None
        
        for row in data_reader:
            if row[0].upper() == course_id.upper():
                return row[1]
    return None

def sort_courses_by_semester(file_path=file_path):
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        courses = list(data_reader)

    def get_semester(course):
        return int(course['course_id'][-1])

    sorted_courses = sorted(courses, key=get_semester)

    with open(file_path, mode='w', newline='') as file:
        fieldnames = ['course_id', 'course_name', 'instructor']
        data_writer = csv.DictWriter(file, fieldnames=fieldnames)
        data_writer.writeheader()
        for course in sorted_courses:
            data_writer.writerow(course)

def load_courses(file_path=file_path):
    courses = {}
    with open(file_path, mode='r') as file:
        data_reader = csv.DictReader(file)
        for row in data_reader:
            courses[row['course_id']] = {
                "course_name": row['course_name'],
                "instructor": row['instructor']
            }
    return courses

def save_courses(courses, file_path=file_path):
    with open(file_path, mode='w', newline='') as file:
        fieldnames = ['course_id', 'course_name', 'instructor']
        data_writer = csv.DictWriter(file, fieldnames=fieldnames)
        data_writer.writeheader()
        for course_id, course_info in courses.items():
            row = {"course_id": course_id}
            row.update(course_info)
            data_writer.writerow(row)

def add_course(course_id, course_name, instructor, file_path=file_path):
    file_exists = os.path.isfile(file_path)
    course_data = [f'{course_id}', f'{course_name}', f'{instructor}']

    with open(file_path, mode='a', newline='') as file:
        data_writer = csv.writer(file)
        if not file_exists or is_empty_csv(file_path):
            data_writer.writerow(['course_id', 'course_name', 'instructor'])
        
        if course_exists(course_id, file_path):
            return False
        else:
            data_writer.writerow(course_data)
            return True

def modify_course(course_id, new_course_name, new_instructor, file_path=file_path):
    courses = load_courses(file_path)
    if course_id in courses:
        if new_course_name:
            courses[course_id]['course_name'] = new_course_name
        if new_instructor:
            courses[course_id]['instructor'] = new_instructor
        save_courses(courses, file_path)
        return True
    return False

def delete_course(course_id, file_path=file_path):
    courses = load_courses(file_path)
    if course_id in courses:
        del courses[course_id]
        save_courses(courses, file_path)
        return True
    return False
