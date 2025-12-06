"""
Utilidades para generar gráficos de GPA
"""
import matplotlib.pyplot as plt
from backend.services.enrollment_service import EnrollmentService
from config.settings import GPA_PLOT_PATH

def calculate_gpa(grades):
    """Calcula el GPA promedio de un diccionario de calificaciones"""
    if not grades:
        return 0
    return sum(float(grade) for grade in grades.values()) / len(grades)

def create_gpa_plot(user_id):
    """Crea un gráfico de GPA por semestre para un usuario"""
    enrollment_service = EnrollmentService()
    result = enrollment_service.get_user_enrollments(user_id, semester='all')
    
    if not result.success or not result.data:
        grades_dict = {}
    else:
        grades_dict = result.data

    # Calcular GPA para cada semestre
    semester_gpas = {semester: calculate_gpa(grades) for semester, grades in grades_dict.items()}

    # Preparar datos para el gráfico
    semesters = list(semester_gpas.keys())
    gpas = list(semester_gpas.values())

    # Crear el gráfico de líneas
    fig, ax = plt.subplots(figsize=(8, 4))
    if semesters:
        ax.plot(semesters, gpas, marker='o', linestyle='-', color='b')
        
        # Anotar los valores de GPA
        for i, gpa in enumerate(gpas):
            ax.annotate(f'{gpa:.2f}', (semesters[i], gpas[i]), 
                       textcoords="offset points", xytext=(0,10), ha='center')

    ax.set_xlabel('Semester')
    ax.set_ylabel('GPA')
    ax.set_title('GPA by Semester')
    ax.grid(True)

    # Establecer límites de los ejes
    if gpas:
        y_min = min(gpas) - 0.5
        y_max = max(gpas) + 0.5
    else:
        y_min = -0.5
        y_max = 0.5
    
    ax.set_ylim(y_min, y_max)
    
    if semesters:
        ax.set_xlim(0.5, max(semesters) + 0.5)
        ax.set_xticks(range(min(semesters), max(semesters) + 1))
    else:
        ax.set_xlim(0, 1)
        ax.set_xticks([1])

    # Guardar el gráfico
    plt.savefig(str(GPA_PLOT_PATH))
    plt.close()

