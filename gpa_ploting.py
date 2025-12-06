import matplotlib.pyplot as plt
from collections import defaultdict
from enrollments_data_handling import get_user_semesters_data

def calculate_gpa(grades):
    return sum(float(grade) for grade in grades.values()) / len(grades)

def create_gpa_plot(id):
    grades_dict = get_user_semesters_data(id)

    # Calculate GPA for each semester
    semester_gpas = {semester: calculate_gpa(grades) for semester, grades in grades_dict.items()}

    # Prepare data for plotting
    semesters = list(semester_gpas.keys())
    gpas = list(semester_gpas.values())

    # Create the line plot
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(semesters, gpas, marker='o', linestyle='-', color='b')

    # Annotate the GPA values
    for i, gpa in enumerate(gpas):
        ax.annotate(f'{gpa:.2f}', (semesters[i], gpas[i]), textcoords="offset points", xytext=(0,10), ha='center')

    ax.set_xlabel('Semester')
    ax.set_ylabel('GPA')
    ax.set_title('GPA by Semester')
    ax.grid(True)

    # Set x-axis and y-axis limits with some padding
    if gpas:
        y_min = min(gpas) - 0.5
        y_max = max(gpas) + 0.5
    else:
        y_min = -0.5
        y_max = 0.5
    
    ax.set_ylim(y_min, y_max)
    
    if semesters:
        ax.set_xlim(0.5, max(semesters) + 0.5)
        # Set x-axis ticks to natural numbers
        ax.set_xticks(range(min(semesters), max(semesters) + 1))
    else:
        ax.set_xlim(0, 1)
        # Set x-axis ticks to natural numbers
        ax.set_xticks([1])

    # Save the plot as a PNG image
    plt.savefig('images/gpa_by_semester.png')