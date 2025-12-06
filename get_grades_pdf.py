from collections import defaultdict
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from enrollments_data_handling import get_user_semesters_data
from course_manage import get_course_name
import tkinter as tk
from tkinter import filedialog
import os

def create_gpa_pdf_document(id, output_path):
    grades_dict = get_user_semesters_data(id)
    
    # Create a PDF document
    document = SimpleDocTemplate(output_path, pagesize=letter)
    elements = []

    # Add a title
    styles = getSampleStyleSheet()
    title = Paragraph(f'Student Records for ID: {id}', styles['Title'])
    elements.append(title)
    
    # Add the grades for each semester
    for semester, courses in grades_dict.items():
        elements.append(Paragraph(f'Semester {semester}', styles['Heading2']))
        
        data = [['Course ID', 'Course Name', 'Grade']]
        for course_id, grade in courses.items():
            course_name = get_course_name(course_id)
            data.append([course_id, course_name, grade])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(table)
    
    # Calculate and add the GPA
    mean_grade = 0
    taken_courses = 0
    for semester, courses in grades_dict.items():
        for grade in courses.values():
            mean_grade += float(grade)
            taken_courses += 1

    try:
        mean_grade /= taken_courses
        mean_grade = round(mean_grade, 2)
        elements.append(Paragraph('GPA', styles['Heading2']))
        center_style = ParagraphStyle(name='Center', alignment=TA_CENTER)
        elements.append(Paragraph(f'{mean_grade}', center_style))
    except ZeroDivisionError:
        elements.append(Paragraph('GPA', styles['Heading2']))
        center_style = ParagraphStyle(name='Center', alignment=TA_CENTER)
        elements.append(Paragraph('N/A', center_style))

    # Build the PDF document
    document.build(elements)

def select_save_location_and_create_document(id):
    root = tk.Tk()
    root.withdraw()  # Hide the root window

    # Set the default file name and default directory to the user's Downloads folder
    default_filename = f"{id} Grades.pdf"
    default_directory = os.path.join(os.path.expanduser("~"), "Downloads")

    file_path = filedialog.asksaveasfilename(
        initialdir=default_directory,
        initialfile=default_filename,
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
    )
    if file_path:
        create_gpa_pdf_document(id, file_path)
    else:
        pass