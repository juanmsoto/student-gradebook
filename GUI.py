"""
GUI refactorizado usando la nueva arquitectura de servicios
"""
from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from PIL import Image, ImageTk
# ScrollableFrame se usa pero no se importa directamente en este archivo
from frontend.controllers.app_controller import AppController
from utils.gpa_ploting import create_gpa_plot
from utils.pdf_generator import select_save_location_and_create_document
from config.settings import (
    VALID_MAJORS, VALID_GRADES, WINDOW_SIZE, FONT_FAMILY, COLORS,
    LOGO_PATH, ICON_PATH, HOMEPAGE_LOGO_PATH, ADMIN_USER_ID
)
from config.logging_config import setup_logging

# Configurar logging
logger = setup_logging()

def is_numeric_input(P):
    """Valida entrada numérica"""
    return P.isdigit() or P == ""

def no_spaces(P):
    """Valida que no haya espacios"""
    return " " not in P

class StudentGradebook:
    """Aplicación principal de Student Gradebook"""
    
    def __init__(self, root, icon_path, logo_path):
        # Configuración inicial de la ventana
        self.root = root
        self.root.title("UPTP Student Gradebook")
        self.root.iconbitmap(icon_path)
        self.root.geometry(f"{WINDOW_SIZE[0]}x{WINDOW_SIZE[1]}")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1)
        
        # Validaciones de entrada
        self.nvcmd = (self.root.register(is_numeric_input), '%P')
        self.svcmd = (self.root.register(no_spaces), '%P')
        
        # Controlador de la aplicación
        self.controller = AppController()
        self.USER_LOGGED = None
        
        # HEADER
        self.logo_frame = Frame(self.root, background=COLORS['header'], padx=10, pady=10)
        self.logo_frame.grid(row=0, column=0, sticky="new")
        self.logo_frame.columnconfigure(0, weight=0)
        self.logo_frame.columnconfigure(1, weight=1)
        
        # Imagen del logo
        self.img = ImageTk.PhotoImage(Image.open(logo_path))
        self.img_label = Label(self.logo_frame, image=self.img, background=COLORS['header'])
        self.img_label.grid(row=0, column=0, sticky="w")
        
        # Título
        self.logo_title = Label(
            self.logo_frame, text="Student Gradebook",
            font=(FONT_FAMILY, 35), background=COLORS['header']
        )
        self.logo_title.grid(row=0, column=1, sticky="e")
        
        # FRAME PRINCIPAL
        self.main_content_frame = Frame(
            self.root, padx=20, pady=20, background=COLORS['background']
        )
        self.main_content_frame.grid(row=1, column=0, sticky="nsew")
        self.main_content_frame.columnconfigure(0, weight=1)
        self.main_content_frame.rowconfigure(0, weight=1, uniform='a')
        
        # Iniciar con pantalla de login
        self.options_login()
    
    def clear_screen(self):
        """Limpia la pantalla principal"""
        for widget in self.main_content_frame.winfo_children():
            widget.destroy()
    
    def log_out(self):
        """Cierra sesión del usuario"""
        self.USER_LOGGED = None
        self.clear_screen()
        self.options_login()
    
    def get_treeview_widget(self, root, data):
        """Crea un widget Treeview para mostrar datos semestrales"""
        style = ttk.Style()
        style.configure("Treeview", font=(FONT_FAMILY, 12), rowheight=20)
        style.configure("Treeview.Heading", font=(FONT_FAMILY, 16, "bold"))
        style.map("Treeview", background=[('selected', 'blue')],
                  foreground=[('selected', 'white')])
        style.configure("Treeview", background="white", foreground="black", 
                       fieldbackground="white")
        
        treeview_frame = Frame(root, background=COLORS['background'])
        tree = ttk.Treeview(treeview_frame, height=15, show='tree headings')
        tree['columns'] = ('Course_ID', 'Course_Name', 'Grade')
        
        tree.column("#0", width=120, minwidth=25)
        tree.column("Course_ID", anchor=CENTER, width=80)
        tree.column("Course_Name", anchor=CENTER, width=80)
        tree.column("Grade", anchor=CENTER, width=80)
        
        tree.heading("#0", text="Semester", anchor=W)
        tree.heading("Course_ID", text="Course ID", anchor=CENTER)
        tree.heading("Course_Name", text="Course name", anchor=CENTER)
        tree.heading("Grade", text="Grade", anchor=CENTER)
        
        # Insertar datos
        mean_grade = 0
        taken_courses = 0
        for semester, courses in data.items():
            semester_id = tree.insert("", "end", text=f"Semester {semester}", open=True)
            for course, grade in courses.items():
                # Obtener nombre del curso
                course_result = self.controller.course_service.get_course(course)
                course_name = course_result.data['course_name'] if course_result.success else 'N/A'
                tree.insert(semester_id, "end", values=(course, course_name, grade))
                mean_grade += float(grade)
                taken_courses += 1
        
        # Calcular y mostrar GPA
        try:
            mean_grade /= taken_courses
            mean_grade = round(mean_grade, 2)
            mean_score = tree.insert("", "end", text="GPA", open=True)
            tree.insert(mean_score, "end", values=('', '', mean_grade))
        except ZeroDivisionError:
            pass
        
        # Scrollbar
        tree_scroll = Scrollbar(treeview_frame, orient="vertical", command=tree.yview)
        tree_scroll.pack(side='right', fill='y')
        tree.configure(yscrollcommand=tree_scroll.set)
        tree.pack(fill='both', expand=True)
        
        return treeview_frame
    
    # FUNCIONES DE LOGIN
    def options_login(self):
        """Pantalla inicial con opción de login"""
        self.clear_screen()
        
        options_frame = Frame(self.main_content_frame, background=COLORS['background'])
        options_frame.grid(row=0, column=0, sticky="nswe")
        options_frame.columnconfigure(0, weight=1)
        options_frame.rowconfigure((0, 1), weight=1)
        
        # Logo
        logo = ImageTk.PhotoImage(Image.open(HOMEPAGE_LOGO_PATH))
        logo_label = Label(options_frame, image=logo, background=COLORS['background'])
        logo_label.image = logo  # Mantener referencia
        logo_label.grid(row=0, column=0, sticky="n")
        
        # Botón de login
        login_button = Button(
            options_frame, text="Log In", font=(FONT_FAMILY, 12),
            command=self.login, padx=50
        )
        login_button.grid(row=1, column=0, sticky="n")
    
    def login(self):
        """Pantalla de login"""
        self.clear_screen()
        
        login_frame = Frame(self.main_content_frame, background=COLORS['background'])
        login_frame.grid(row=0, column=0, sticky="nswe")
        login_frame.columnconfigure((0, 1), weight=1)
        login_frame.rowconfigure((0, 1, 2, 3, 4, 5), weight=0, uniform='a')
        
        # Botón de regreso
        back_button = Button(
            login_frame, text="<<", command=self.options_login,
            font=(FONT_FAMILY, 12)
        )
        back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Título
        title_label = Label(
            login_frame, text="Log In", font=(FONT_FAMILY, 24),
            background=COLORS['background']
        )
        title_label.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        # Campos de entrada
        id_label = Label(
            login_frame, text="ID:", background=COLORS['background'],
            font=(FONT_FAMILY, 12)
        )
        id_label.grid(row=2, column=0, sticky="ne")
        id_entry = Entry(
            login_frame, borderwidth=5, validate='key',
            validatecommand=self.nvcmd, font=(FONT_FAMILY, 12)
        )
        id_entry.grid(row=2, column=1, sticky="nw", padx=20)
        
        password_label = Label(
            login_frame, text="Password:", background=COLORS['background'],
            font=(FONT_FAMILY, 12)
        )
        password_label.grid(row=3, column=0, sticky="ne")
        password_entry = Entry(
            login_frame, borderwidth=5, show="*", validate='key',
            validatecommand=self.svcmd, font=(FONT_FAMILY, 12)
        )
        password_entry.grid(row=3, column=1, sticky="nw", padx=20)
        
        # Botón de login
        login_button = Button(
            login_frame, text="Log in", command=lambda: self.login_send(
                id_entry, password_entry, login_frame
            ), font=(FONT_FAMILY, 12)
        )
        login_button.grid(row=4, column=0, columnspan=2, sticky="n")
    
    def login_send(self, id_entry, password_entry, frame):
        """Procesa el login"""
        user_id = id_entry.get()
        password = password_entry.get()
        
        if not user_id or not password:
            error_label = Label(
                frame, text="Complete all fields", fg=COLORS['error'],
                background=COLORS['background'], font=(FONT_FAMILY, 12)
            )
            error_label.grid(row=5, column=0, columnspan=2, sticky="we")
            return
        
        result = self.controller.auth_service.authenticate(user_id, password)
        
        if result.success:
            self.USER_LOGGED = user_id
            if self.controller.auth_service.is_admin(user_id):
                self.goduser_options()
            else:
                self.logged_in_user()
        else:
            error_label = Label(
                frame, text=result.error, fg=COLORS['error'],
                background=COLORS['background'], font=(FONT_FAMILY, 12)
            )
            error_label.grid(row=5, column=0, columnspan=2, sticky="we")
    
    # USUARIO LOGEADO
    def logged_in_user(self):
        """Pantalla principal del usuario logueado"""
        self.clear_screen()
        
        create_gpa_plot(self.USER_LOGGED)
        
        user_data_result = self.controller.user_service.get_user_data(self.USER_LOGGED)
        if not user_data_result.success:
            student_data = {'name': '', 'lastname': ''}
        else:
            student_data = user_data_result.data
        
        logged_frame = Frame(self.main_content_frame, background=COLORS['background'])
        logged_frame.grid(row=0, column=0, sticky="nwse")
        logged_frame.columnconfigure(0, weight=1)
        logged_frame.rowconfigure((0, 1, 2, 3, 4), weight=0, uniform='a')
        
        # Botón de logout
        logout_button = Button(
            logged_frame, text="Log out", command=self.log_out,
            font=(FONT_FAMILY, 12)
        )
        logout_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Título de bienvenida
        welcome_label = Label(
            logged_frame,
            text=f"Welcome, {student_data.get('name', '').title()} {student_data.get('lastname', '').title()}!",
            background=COLORS['background'], font=(FONT_FAMILY, 24)
        )
        welcome_label.grid(row=1, column=0, sticky="n")
        
        # Botones de opciones
        grades_button = Button(
            logged_frame, text="See my grades", padx=40,
            command=self.see_user_grades, font=(FONT_FAMILY, 12)
        )
        grades_button.grid(row=2, column=0, sticky="n", pady=5)
        
        pdf_button = Button(
            logged_frame, text="Download my grades pdf",
            command=self.download_grades_pdf, font=(FONT_FAMILY, 12)
        )
        pdf_button.grid(row=3, column=0, sticky="n", pady=5)
        
        password_button = Button(
            logged_frame, text="Change password", padx=29,
            command=self.logged_in_user_change_password, font=(FONT_FAMILY, 12)
        )
        password_button.grid(row=4, column=0, sticky="n", pady=5)
    
    def download_grades_pdf(self):
        """Descarga el PDF de calificaciones"""
        select_save_location_and_create_document(str(self.USER_LOGGED))
    
    def see_user_grades(self):
        """Muestra las calificaciones del usuario"""
        self.clear_screen()
        
        # Obtener semestres disponibles
        semesters_result = self.controller.enrollment_service.get_available_semesters(
            self.USER_LOGGED
        )
        semesters = semesters_result.data if semesters_result.success else []
        semesters.append('All')
        
        # Obtener datos
        enrollments_result = self.controller.enrollment_service.get_user_enrollments(
            self.USER_LOGGED, semester='all'
        )
        data = enrollments_result.data if enrollments_result.success else {}
        
        user_data_result = self.controller.user_service.get_user_data(self.USER_LOGGED)
        student_data = user_data_result.data if user_data_result.success else {}
        
        grades_frame = Frame(self.main_content_frame, background=COLORS['background'])
        grades_frame.grid(row=0, column=0, sticky="nswe")
        grades_frame.columnconfigure((0, 1, 2), weight=1, uniform='a')
        grades_frame.rowconfigure((0, 1, 2, 3, 4), weight=0)
        
        # Botón de regreso
        back_button = Button(
            grades_frame, text="<<", command=self.logged_in_user,
            font=(FONT_FAMILY, 12)
        )
        back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Título
        title = Label(
            grades_frame, text="My grades", font=(FONT_FAMILY, 24),
            background=COLORS['background']
        )
        title.grid(row=1, column=0, columnspan=3, sticky="nwe", pady=5)
        
        # Información del estudiante
        name_label = Label(
            grades_frame,
            text=f"Name: {student_data.get('name', '').title()} {student_data.get('lastname', '').title()}",
            background=COLORS['background'], font=(FONT_FAMILY, 14)
        )
        name_label.grid(row=2, column=0, sticky="nwe", pady=5)
        
        id_label = Label(
            grades_frame, text=f"ID: {student_data.get('id', '')}",
            background=COLORS['background'], font=(FONT_FAMILY, 14)
        )
        id_label.grid(row=2, column=1, sticky="nwe", pady=5)
        
        major_label = Label(
            grades_frame, text=f"Major: {student_data.get('major', '').title()}",
            background=COLORS['background'], font=(FONT_FAMILY, 14)
        )
        major_label.grid(row=2, column=2, sticky="nwe", pady=5)
        
        # Selector de semestre
        from tkinter import StringVar, OptionMenu
        semester_var = StringVar()
        semester_var.set(semesters[-1] if semesters else 'All')
        semester_menu = OptionMenu(grades_frame, semester_var, *semesters)
        semester_menu.grid(row=3, column=0, sticky="nswe", pady=10)
        
        # Botones
        show_button = Button(
            grades_frame, text="Show semester",
            command=lambda: self.see_user_grades_show_records(
                semester_var.get(), grades_frame
            ), font=(FONT_FAMILY, 12)
        )
        show_button.grid(row=3, column=1, sticky="nwe", padx=5, pady=10)
        
        gpa_button = Button(
            grades_frame, text="Show GPA plot",
            command=self.see_user_grades_show_gpa, font=(FONT_FAMILY, 12)
        )
        gpa_button.grid(row=3, column=2, sticky="nwe", padx=5, pady=10)
        
        # Treeview con datos
        self.treeview_student_records = self.get_treeview_widget(grades_frame, data)
        self.treeview_student_records.grid(
            row=4, column=0, columnspan=3, rowspan=3, sticky="nswe", pady=10
        )
        self.current_grades_frame = grades_frame
        self.current_semester_var = semester_var
    
    def see_user_grades_show_records(self, semester, frame):
        """Actualiza el treeview con datos del semestre seleccionado"""
        enrollments_result = self.controller.enrollment_service.get_user_enrollments(
            self.USER_LOGGED, semester=semester
        )
        data = enrollments_result.data if enrollments_result.success else {}
        
        self.treeview_student_records.grid_forget()
        self.treeview_student_records = self.get_treeview_widget(frame, data)
        self.treeview_student_records.grid(
            row=4, column=0, columnspan=3, rowspan=3, sticky="nswe", pady=10
        )
    
    def see_user_grades_show_gpa(self):
        """Muestra el gráfico de GPA"""
        self.clear_screen()
        
        gpa_frame = Frame(self.main_content_frame, background=COLORS['background'])
        gpa_frame.grid(row=0, column=0, sticky="nswe")
        gpa_frame.columnconfigure(0, weight=1, uniform='a')
        gpa_frame.rowconfigure((0, 1, 2), weight=0)
        
        back_button = Button(
            gpa_frame, text="<<", command=self.see_user_grades,
            font=(FONT_FAMILY, 12)
        )
        back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        title = Label(
            gpa_frame, text="My GPA plot", font=(FONT_FAMILY, 24),
            background=COLORS['background']
        )
        title.grid(row=1, column=0, sticky="nwe", pady=5)
        
        from config.settings import GPA_PLOT_PATH
        image = Image.open(GPA_PLOT_PATH)
        photo = ImageTk.PhotoImage(image)
        gpa_plot = Label(gpa_frame, image=photo, background=COLORS['background'])
        gpa_plot.image = photo
        gpa_plot.grid(row=2, column=0, sticky="nswe", pady=5)
    
    def logged_in_user_change_password(self):
        """Pantalla para cambiar contraseña"""
        self.clear_screen()
        
        password_frame = Frame(self.main_content_frame, background=COLORS['background'])
        password_frame.grid(row=0, column=0, sticky="nwse")
        password_frame.columnconfigure((0, 1), weight=1)
        password_frame.rowconfigure((0, 1, 2, 3, 4, 5, 6), weight=0, uniform='a')
        
        back_button = Button(
            password_frame, text="<<", command=self.logged_in_user,
            font=(FONT_FAMILY, 12)
        )
        back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        title = Label(
            password_frame, text="Change your password",
            font=(FONT_FAMILY, 24), background=COLORS['background']
        )
        title.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        # Campos de contraseña
        current_label = Label(
            password_frame, text="Password:", background=COLORS['background'],
            font=(FONT_FAMILY, 12)
        )
        current_label.grid(row=2, column=0, sticky="ne")
        current_entry = Entry(
            password_frame, width=30, borderwidth=5, show="*",
            validate='key', validatecommand=self.svcmd
        )
        current_entry.grid(row=2, column=1, sticky="nw")
        
        new_label = Label(
            password_frame, text="New password:", background=COLORS['background'],
            font=(FONT_FAMILY, 12)
        )
        new_label.grid(row=3, column=0, sticky="ne")
        new_entry = Entry(
            password_frame, width=30, borderwidth=5, show="*",
            validate='key', validatecommand=self.svcmd
        )
        new_entry.grid(row=3, column=1, sticky="nw")
        
        confirm_label = Label(
            password_frame, text="Confirm new password:",
            background=COLORS['background'], font=(FONT_FAMILY, 12)
        )
        confirm_label.grid(row=4, column=0, sticky="ne")
        confirm_entry = Entry(
            password_frame, width=30, borderwidth=5, show="*",
            validate='key', validatecommand=self.svcmd
        )
        confirm_entry.grid(row=4, column=1, sticky="nw")
        
        change_button = Button(
            password_frame, text="Change",
            command=lambda: self.logged_in_user_change_password_send(
                current_entry, new_entry, confirm_entry, password_frame
            ), font=(FONT_FAMILY, 12)
        )
        change_button.grid(row=5, column=0, columnspan=2, sticky="n")
    
    def logged_in_user_change_password_send(self, current_entry, new_entry, 
                                           confirm_entry, frame):
        """Procesa el cambio de contraseña"""
        current = current_entry.get()
        new = new_entry.get()
        confirm = confirm_entry.get()
        
        if not current or not new or not confirm:
            error_label = Label(
                frame, text="Complete all fields", fg=COLORS['error'],
                background=COLORS['background'], font=(FONT_FAMILY, 12)
            )
            error_label.grid(row=6, column=0, columnspan=2, sticky="nwe")
            return
        
        if new != confirm:
            error_label = Label(
                frame, text="New password fields do not match",
                fg=COLORS['error'], background=COLORS['background'],
                font=(FONT_FAMILY, 12)
            )
            error_label.grid(row=6, column=0, columnspan=2, sticky="nwe")
            return
        
        result = self.controller.user_service.change_password(
            self.USER_LOGGED, current, new
        )
        
        if result.success:
            self.logged_in_user()
        else:
            error_label = Label(
                frame, text=result.errors[0] if result.errors else "Password change failed",
                fg=COLORS['error'], background=COLORS['background'],
                font=(FONT_FAMILY, 12)
            )
            error_label.grid(row=6, column=0, columnspan=2, sticky="nwe")
    
    # OPCIONES DE ADMINISTRADOR
    def goduser_options(self):
        """Pantalla principal del administrador"""
        self.clear_screen()
        
        admin_frame = Frame(self.main_content_frame, background=COLORS['background'])
        admin_frame.grid(row=0, column=0, sticky="nwse")
        admin_frame.columnconfigure(0, weight=1)
        admin_frame.rowconfigure((0, 1, 2, 3, 4, 5, 6, 7), weight=0, uniform='a')
        
        logout_button = Button(
            admin_frame, text="Log out", command=self.log_out,
            font=(FONT_FAMILY, 12)
        )
        logout_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        title = Label(
            admin_frame, text="Welcome, admin!",
            background=COLORS['background'], font=(FONT_FAMILY, 24)
        )
        title.grid(row=1, column=0, sticky="nwe")
        
        # Botones de opciones de admin
        buttons = [
            ("Register student", self.goduser_register_option),
            ("Input student data", self.goduser_input_user_data_option),
            ("Manage courses", self.goduser_manage_course_option),
            ("Change student data", self.goduser_change_student_data_option),
            ("Delete student", self.goduser_delete_user_option),
            ("Change admin password", self.goduser_change_admin_password_option),
        ]
        
        for i, (text, command) in enumerate(buttons, start=2):
            button = Button(
                admin_frame, text=text, command=command,
                padx=40, font=(FONT_FAMILY, 12)
            )
            button.grid(row=i, column=0, sticky="n", pady=15)
    
    def goduser_register_option(self):
        """Pantalla para registrar estudiante"""
        self.clear_screen()
        
        frame = Frame(self.main_content_frame, background=COLORS['background'])
        frame.grid(row=0, column=0, sticky="nwse")
        frame.columnconfigure((0, 1), weight=1, uniform='a')
        frame.rowconfigure(tuple(range(0, 9)), weight=0)
        
        back = Button(frame, text="<<", command=self.goduser_options,
                      font=(FONT_FAMILY, 12))
        back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        title = Label(frame, text="Register student", background=COLORS['background'],
                      font=(FONT_FAMILY, 24))
        title.grid(row=1, column=0, columnspan=2, sticky="nwe", pady=5)
        
        # Campos
        Label(frame, text="Student ID:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=2, column=0, sticky="ne", pady=3)
        id_entry = Entry(frame, validate='key', validatecommand=self.nvcmd,
                         font=(FONT_FAMILY, 12))
        id_entry.grid(row=2, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Password:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=3, column=0, sticky="ne", pady=3)
        pwd_entry = Entry(frame, show="*", validate='key', validatecommand=self.svcmd,
                          font=(FONT_FAMILY, 12))
        pwd_entry.grid(row=3, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Name:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=4, column=0, sticky="ne", pady=3)
        name_entry = Entry(frame, font=(FONT_FAMILY, 12))
        name_entry.grid(row=4, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Lastname:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=5, column=0, sticky="ne", pady=3)
        lastname_entry = Entry(frame, font=(FONT_FAMILY, 12))
        lastname_entry.grid(row=5, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Major:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=6, column=0, sticky="ne", pady=3)
        major_var = StringVar(value=VALID_MAJORS[0])
        OptionMenu(frame, major_var, *VALID_MAJORS).grid(
            row=6, column=1, sticky="nw", padx=5, pady=3
        )
        
        Label(frame, text="Email:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=7, column=0, sticky="ne", pady=3)
        email_entry = Entry(frame, font=(FONT_FAMILY, 12))
        email_entry.grid(row=7, column=1, sticky="nw", padx=5, pady=3)
        
        status_label = Label(frame, text="", background=COLORS['background'],
                             font=(FONT_FAMILY, 12))
        status_label.grid(row=9, column=0, columnspan=2, sticky="nwe", pady=5)
        
        def submit():
            status_label.config(text="", fg="black")
            user_id = id_entry.get().strip()
            pwd = pwd_entry.get().strip()
            name = name_entry.get().strip()
            lastname = lastname_entry.get().strip()
            email = email_entry.get().strip()
            major = major_var.get()
            
            result = self.controller.user_service.register_student(
                user_id, pwd, name, lastname, major, email
            )
            if result.success:
                status_label.config(text="Student registered successfully",
                                    fg=COLORS['success'])
                for entry in (id_entry, pwd_entry, name_entry, lastname_entry, email_entry):
                    entry.delete(0, END)
            else:
                status_label.config(text="; ".join(result.errors),
                                    fg=COLORS['error'])
        
        submit_btn = Button(frame, text="Register", command=submit,
                            font=(FONT_FAMILY, 12))
        submit_btn.grid(row=8, column=0, columnspan=2, sticky="n", pady=10)
    
    def goduser_input_user_data_option(self):
        """Pantalla para ingresar/actualizar calificaciones de estudiante"""
        self.clear_screen()
        
        frame = Frame(self.main_content_frame, background=COLORS['background'])
        frame.grid(row=0, column=0, sticky="nwse")
        frame.columnconfigure((0, 1, 2), weight=1, uniform='a')
        frame.rowconfigure(tuple(range(0, 7)), weight=0)
        
        Button(frame, text="<<", command=self.goduser_options,
               font=(FONT_FAMILY, 12)).grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        Label(frame, text="Input student grade", background=COLORS['background'],
              font=(FONT_FAMILY, 24)).grid(row=1, column=0, columnspan=3, sticky="nwe", pady=5)
        
        Label(frame, text="Student ID:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=2, column=0, sticky="ne", pady=3)
        user_entry = Entry(frame, validate='key', validatecommand=self.nvcmd,
                           font=(FONT_FAMILY, 12))
        user_entry.grid(row=2, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Course ID:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=3, column=0, sticky="ne", pady=3)
        course_entry = Entry(frame, font=(FONT_FAMILY, 12))
        course_entry.grid(row=3, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Grade:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=4, column=0, sticky="ne", pady=3)
        grade_var = StringVar(value=VALID_GRADES[0])
        OptionMenu(frame, grade_var, *VALID_GRADES).grid(
            row=4, column=1, sticky="nw", padx=5, pady=3
        )
        
        status_label = Label(frame, text="", background=COLORS['background'],
                             font=(FONT_FAMILY, 12))
        status_label.grid(row=6, column=0, columnspan=3, sticky="nwe", pady=5)
        
        def _validate_fields():
            if not user_entry.get().strip() or not course_entry.get().strip():
                status_label.config(text="ID and Course are required", fg=COLORS['error'])
                return False
            if not self.controller.user_service.user_exists(user_entry.get().strip()):
                status_label.config(text="Student does not exist", fg=COLORS['error'])
                return False
            return True
        
        def add_grade():
            if not _validate_fields():
                return
            result = self.controller.enrollment_service.add_enrollment(
                user_entry.get().strip(), course_entry.get().strip(),
                grade_var.get().strip()
            )
            if result.success:
                status_label.config(text="Grade added", fg=COLORS['success'])
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        def update_grade():
            if not _validate_fields():
                return
            result = self.controller.enrollment_service.update_enrollment(
                user_entry.get().strip(), course_entry.get().strip(),
                grade_var.get().strip()
            )
            if result.success:
                status_label.config(text="Grade updated", fg=COLORS['success'])
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        Button(frame, text="Add grade", command=add_grade,
               font=(FONT_FAMILY, 12)).grid(row=5, column=0, sticky="nwe", padx=5, pady=10)
        Button(frame, text="Update grade", command=update_grade,
               font=(FONT_FAMILY, 12)).grid(row=5, column=1, sticky="nwe", padx=5, pady=10)
    
    def goduser_manage_course_option(self):
        """Pantalla para gestionar cursos"""
        self.clear_screen()
        
        frame = Frame(self.main_content_frame, background=COLORS['background'])
        frame.grid(row=0, column=0, sticky="nwse")
        frame.columnconfigure((0, 1, 2), weight=1, uniform='a')
        frame.rowconfigure(tuple(range(0, 7)), weight=0)
        
        Button(frame, text="<<", command=self.goduser_options,
               font=(FONT_FAMILY, 12)).grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        Label(frame, text="Manage courses", background=COLORS['background'],
              font=(FONT_FAMILY, 24)).grid(row=1, column=0, columnspan=3, sticky="nwe", pady=5)
        
        Label(frame, text="Course ID:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=2, column=0, sticky="ne", pady=3)
        course_entry = Entry(frame, font=(FONT_FAMILY, 12))
        course_entry.grid(row=2, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Course name:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=3, column=0, sticky="ne", pady=3)
        name_entry = Entry(frame, font=(FONT_FAMILY, 12))
        name_entry.grid(row=3, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Instructor:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=4, column=0, sticky="ne", pady=3)
        instructor_entry = Entry(frame, font=(FONT_FAMILY, 12))
        instructor_entry.grid(row=4, column=1, sticky="nw", padx=5, pady=3)
        
        status_label = Label(frame, text="", background=COLORS['background'],
                             font=(FONT_FAMILY, 12))
        status_label.grid(row=6, column=0, columnspan=3, sticky="nwe", pady=5)
        
        def add_course():
            result = self.controller.course_service.add_course(
                course_entry.get().strip(), name_entry.get().strip(),
                instructor_entry.get().strip()
            )
            if result.success:
                status_label.config(text="Course added", fg=COLORS['success'])
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        def update_course():
            if not course_entry.get().strip():
                status_label.config(text="Course ID is required", fg=COLORS['error'])
                return
            result = self.controller.course_service.update_course(
                course_entry.get().strip(),
                course_name=name_entry.get().strip() or None,
                instructor=instructor_entry.get().strip() or None
            )
            if result.success:
                status_label.config(text="Course updated", fg=COLORS['success'])
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        def delete_course():
            course_id = course_entry.get().strip()
            if not course_id:
                status_label.config(text="Course ID is required", fg=COLORS['error'])
                return
            result = self.controller.course_service.delete_course(course_id)
            if result.success:
                status_label.config(text="Course deleted", fg=COLORS['success'])
                course_entry.delete(0, END)
                name_entry.delete(0, END)
                instructor_entry.delete(0, END)
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        Button(frame, text="Add course", command=add_course,
               font=(FONT_FAMILY, 12)).grid(row=5, column=0, sticky="nwe", padx=5, pady=10)
        Button(frame, text="Update course", command=update_course,
               font=(FONT_FAMILY, 12)).grid(row=5, column=1, sticky="nwe", padx=5, pady=10)
        Button(frame, text="Delete course", command=delete_course,
               font=(FONT_FAMILY, 12)).grid(row=5, column=2, sticky="nwe", padx=5, pady=10)
    
    def goduser_change_student_data_option(self):
        """Pantalla para cambiar datos de estudiante"""
        self.clear_screen()
        
        frame = Frame(self.main_content_frame, background=COLORS['background'])
        frame.grid(row=0, column=0, sticky="nwse")
        frame.columnconfigure((0, 1), weight=1, uniform='a')
        frame.rowconfigure(tuple(range(0, 9)), weight=0)
        
        Button(frame, text="<<", command=self.goduser_options,
               font=(FONT_FAMILY, 12)).grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        Label(frame, text="Update student data", background=COLORS['background'],
              font=(FONT_FAMILY, 24)).grid(row=1, column=0, columnspan=2, sticky="nwe", pady=5)
        
        Label(frame, text="Student ID:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=2, column=0, sticky="ne", pady=3)
        user_entry = Entry(frame, validate='key', validatecommand=self.nvcmd,
                           font=(FONT_FAMILY, 12))
        user_entry.grid(row=2, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Name (optional):", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=3, column=0, sticky="ne", pady=3)
        name_entry = Entry(frame, font=(FONT_FAMILY, 12))
        name_entry.grid(row=3, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Lastname (optional):", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=4, column=0, sticky="ne", pady=3)
        lastname_entry = Entry(frame, font=(FONT_FAMILY, 12))
        lastname_entry.grid(row=4, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Major (optional):", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=5, column=0, sticky="ne", pady=3)
        major_var = StringVar(value="")
        OptionMenu(frame, major_var, "", *VALID_MAJORS).grid(
            row=5, column=1, sticky="nw", padx=5, pady=3
        )
        
        Label(frame, text="Email (optional):", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=6, column=0, sticky="ne", pady=3)
        email_entry = Entry(frame, font=(FONT_FAMILY, 12))
        email_entry.grid(row=6, column=1, sticky="nw", padx=5, pady=3)
        
        status_label = Label(frame, text="", background=COLORS['background'],
                             font=(FONT_FAMILY, 12))
        status_label.grid(row=8, column=0, columnspan=2, sticky="nwe", pady=5)
        
        def submit():
            user_id = user_entry.get().strip()
            if not user_id:
                status_label.config(text="Student ID is required", fg=COLORS['error'])
                return
            if not self.controller.user_service.user_exists(user_id):
                status_label.config(text="Student does not exist", fg=COLORS['error'])
                return
            name = name_entry.get().strip() or None
            lastname = lastname_entry.get().strip() or None
            major = major_var.get().strip() or None
            email = email_entry.get().strip() or None
            
            if not any([name, lastname, major, email]):
                status_label.config(text="Provide at least one field to update",
                                    fg=COLORS['error'])
                return
            
            result = self.controller.user_service.update_user_data(
                user_id, name=name, lastname=lastname, major=major, email=email
            )
            if result.success:
                status_label.config(text="Student data updated", fg=COLORS['success'])
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        Button(frame, text="Update", command=submit,
               font=(FONT_FAMILY, 12)).grid(row=7, column=0, columnspan=2,
                                            sticky="n", pady=10)
    
    def goduser_delete_user_option(self):
        """Pantalla para eliminar estudiante"""
        self.clear_screen()
        
        frame = Frame(self.main_content_frame, background=COLORS['background'])
        frame.grid(row=0, column=0, sticky="nwse")
        frame.columnconfigure((0, 1), weight=1, uniform='a')
        frame.rowconfigure(tuple(range(0, 5)), weight=0)
        
        Button(frame, text="<<", command=self.goduser_options,
               font=(FONT_FAMILY, 12)).grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        Label(frame, text="Delete student", background=COLORS['background'],
              font=(FONT_FAMILY, 24)).grid(row=1, column=0, columnspan=2, sticky="nwe", pady=5)
        
        Label(frame, text="Student ID:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=2, column=0, sticky="ne", pady=3)
        user_entry = Entry(frame, validate='key', validatecommand=self.nvcmd,
                           font=(FONT_FAMILY, 12))
        user_entry.grid(row=2, column=1, sticky="nw", padx=5, pady=3)
        
        status_label = Label(frame, text="", background=COLORS['background'],
                             font=(FONT_FAMILY, 12))
        status_label.grid(row=4, column=0, columnspan=2, sticky="nwe", pady=5)
        
        def delete_user():
            user_id = user_entry.get().strip()
            if not user_id:
                status_label.config(text="Student ID is required", fg=COLORS['error'])
                return
            if user_id == ADMIN_USER_ID:
                status_label.config(text="Admin account cannot be deleted",
                                    fg=COLORS['error'])
                return
            result = self.controller.user_service.delete_user(user_id)
            if result.success:
                status_label.config(text="Student deleted", fg=COLORS['success'])
                user_entry.delete(0, END)
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        Button(frame, text="Delete", command=delete_user,
               font=(FONT_FAMILY, 12)).grid(row=3, column=0, columnspan=2,
                                            sticky="n", pady=10)
    
    def goduser_change_admin_password_option(self):
        """Pantalla para cambiar contraseña de admin"""
        self.clear_screen()
        
        frame = Frame(self.main_content_frame, background=COLORS['background'])
        frame.grid(row=0, column=0, sticky="nwse")
        frame.columnconfigure((0, 1), weight=1, uniform='a')
        frame.rowconfigure(tuple(range(0, 7)), weight=0)
        
        Button(frame, text="<<", command=self.goduser_options,
               font=(FONT_FAMILY, 12)).grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        Label(frame, text="Change admin password", background=COLORS['background'],
              font=(FONT_FAMILY, 24)).grid(row=1, column=0, columnspan=2, sticky="nwe", pady=5)
        
        Label(frame, text="Current password:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=2, column=0, sticky="ne", pady=3)
        current_entry = Entry(frame, show="*", validate='key',
                              validatecommand=self.svcmd, font=(FONT_FAMILY, 12))
        current_entry.grid(row=2, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="New password:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=3, column=0, sticky="ne", pady=3)
        new_entry = Entry(frame, show="*", validate='key',
                          validatecommand=self.svcmd, font=(FONT_FAMILY, 12))
        new_entry.grid(row=3, column=1, sticky="nw", padx=5, pady=3)
        
        Label(frame, text="Confirm new password:", background=COLORS['background'],
              font=(FONT_FAMILY, 12)).grid(row=4, column=0, sticky="ne", pady=3)
        confirm_entry = Entry(frame, show="*", validate='key',
                              validatecommand=self.svcmd, font=(FONT_FAMILY, 12))
        confirm_entry.grid(row=4, column=1, sticky="nw", padx=5, pady=3)
        
        status_label = Label(frame, text="", background=COLORS['background'],
                             font=(FONT_FAMILY, 12))
        status_label.grid(row=6, column=0, columnspan=2, sticky="nwe", pady=5)
        
        def submit():
            current_pwd = current_entry.get().strip()
            new_pwd = new_entry.get().strip()
            confirm_pwd = confirm_entry.get().strip()
            
            if not current_pwd or not new_pwd or not confirm_pwd:
                status_label.config(text="Complete all fields", fg=COLORS['error'])
                return
            if new_pwd != confirm_pwd:
                status_label.config(text="New password fields do not match",
                                    fg=COLORS['error'])
                return
            
            result = self.controller.user_service.change_password(
                ADMIN_USER_ID, current_pwd, new_pwd
            )
            if result.success:
                status_label.config(text="Admin password updated", fg=COLORS['success'])
                for entry in (current_entry, new_entry, confirm_entry):
                    entry.delete(0, END)
            else:
                status_label.config(text="; ".join(result.errors), fg=COLORS['error'])
        
        Button(frame, text="Change", command=submit,
               font=(FONT_FAMILY, 12)).grid(row=5, column=0, columnspan=2,
                                            sticky="n", pady=10)


if __name__ == "__main__":
    root = Tk()
    app = StudentGradebook(root, str(ICON_PATH), str(LOGO_PATH))
    root.mainloop()
