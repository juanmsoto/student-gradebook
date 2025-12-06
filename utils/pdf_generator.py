"""
Utilidades para generar PDFs de calificaciones
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from backend.services.enrollment_service import EnrollmentService
from backend.services.course_service import CourseService
import tkinter as tk
from tkinter import filedialog
import os

def create_grades_pdf(user_id, output_path):
    """Crea un PDF con las calificaciones de un estudiante"""
    enrollment_service = EnrollmentService()
    course_service = CourseService()
    
    # Obtener inscripciones
    result = enrollment_service.get_user_enrollments(user_id, semester='all')
    if not result.success:
        grades_dict = {}
    else:
        grades_dict = result.data
    
    # Crear documento PDF
    document = SimpleDocTemplate(output_path, pagesize=letter)
    elements = []

    # Agregar título
    styles = getSampleStyleSheet()
    title = Paragraph(f'Student Records for ID: {user_id}', styles['Title'])
    elements.append(title)
    
    # Agregar calificaciones por semestre
    for semester, courses in grades_dict.items():
        elements.append(Paragraph(f'Semester {semester}', styles['Heading2']))
        
        data = [['Course ID', 'Course Name', 'Grade']]
        for course_id, grade in courses.items():
            course_result = course_service.get_course(course_id)
            course_name = course_result.data['course_name'] if course_result.success else 'N/A'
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
    
    # Calcular y agregar GPA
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

    # Construir el documento
    document.build(elements)

def select_save_location_and_create_document(user_id):
    """Abre un diálogo para seleccionar ubicación y crea el PDF"""
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana principal

    # Establecer nombre de archivo por defecto
    default_filename = f"{user_id} Grades.pdf"
    default_directory = os.path.join(os.path.expanduser("~"), "Downloads")

    file_path = filedialog.asksaveasfilename(
        initialdir=default_directory,
        initialfile=default_filename,
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
    )
    if file_path:
        create_grades_pdf(user_id, file_path)

