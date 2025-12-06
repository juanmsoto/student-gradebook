from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from PIL import Image, ImageTk
from gpa_ploting import create_gpa_plot
from get_grades_pdf import select_save_location_and_create_document
from user_deleting import delete_user
from user_register import register_user, change_user_password
from user_data_handling import store_user_data, get_user_data, change_user_data
from user_verification import user_verificate, user_exists
from course_manage import course_exists, get_course_name, get_courses, add_course, modify_course, delete_course
from enrollments_data_handling import available_student_semesters, get_user_semesters_data, course_enrollment_exists, add_student_enrollment, modify_student_enrollment, delete_student_enrollment

VALID_MAJORS = ('Electromechanical', 'Civil', 'Information', 'Industrial')
VALID_GRADES = ('1', '2', '2.7', '3', '3.7', '4', '5')

def is_numeric_input(P):
    return P.isdigit() or P == ""

def is_natural_decimal_input(P):
    if P == "":
        return True
    try:
        float(P)
        return True
    except ValueError:
        return False

def no_spaces(P):
    return " " not in P

class ScrollableFrame(Frame):
    def __init__(self, parent, *args, **kwargs):
        Frame.__init__(self, parent, *args, **kwargs)
        
        # Creating a canvas object and a scrollbar to scroll it
        vscrollbar = Scrollbar(self, orient=VERTICAL)
        vscrollbar.pack(fill=Y, side=RIGHT, expand=False)
        self.canvas = Canvas(self, bd=0, highlightthickness=0, width=200, height=300, yscrollcommand=vscrollbar.set)
        self.canvas.pack(side=LEFT, fill=BOTH, expand=True)
        
        vscrollbar.config(command=self.canvas.yview)
        
        # Create a frame inside the canvas which will be scrolled with it
        self.interior = Frame(self.canvas)
        self.interior.bind('<Configure>', self.configure_interior)
        self.canvas.bind('<Configure>', self.configure_canvas)
        self.interior_id = self.canvas.create_window(0, 0, window=self.interior, anchor=NW)

    def configure_interior(self, event):
        # Update the scrollbar to match the size of the inner frame
        size = (self.interior.winfo_reqwidth(), self.interior.winfo_reqheight())
        self.canvas.config(scrollregion=(0, 0, size[0], size[1]))
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            # Update the canvas's width to fit the inner frame.
            self.canvas.config(width=self.interior.winfo_reqwidth())

    def configure_canvas(self, event):
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            # Update the inner frame's width to fill the canvas
            self.canvas.itemconfigure(self.interior_id, width=self.canvas.winfo_width())

class StudentGradebook:
    def __init__(self, root, icon_path, logo_path):
        #Setting the root window initial config
        self.root = root
        self.root.title("UPTP Student Gradebook")
        self.root.iconbitmap(icon_path)
        self.root.geometry("1280x720")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1)
        
        self.nvcmd = (self.root.register(is_numeric_input), '%P')
        self.svcmd = (self.root.register(no_spaces), '%P')
        self.ndvcmd = (self.root.register(is_natural_decimal_input), '%P')
        
        self.USER_LOGGED = None

        """HEADER"""
        #Setting the frame for the logo, the header frame
        self.logo_frame = Frame(self.root, background="#bfbfbf", padx=10, pady=10)
        self.logo_frame.grid(row=0, column=0, sticky="new")
        self.logo_frame.columnconfigure(0, weight=0)
        self.logo_frame.columnconfigure(1, weight=1)

        # Setting the image label
        self.img = ImageTk.PhotoImage(Image.open(logo_path))
        self.img_label = Label(self.logo_frame, image=self.img, background="#bfbfbf")
        self.img_label.grid(row=0, column=0, sticky="w")

        # Setting the student gradebook label title
        self.logo_title = Label(self.logo_frame, text="Student Gradebook", font=("Microsoft JhengHei UI", 35), background="#bfbfbf")
        self.logo_title.grid(row=0, column=1, sticky="e")
        
        """MAIN CONTENT FRAME"""
        #Setting the frame where the content will be placed at
        self.main_content_frame = Frame(self.root, padx=20, pady=20, background="#d8d8d8")
        self.main_content_frame.grid(row=1, column=0, sticky="nsew")
        self.main_content_frame.columnconfigure(0, weight=1)
        self.main_content_frame.rowconfigure(0, weight=1, uniform='a')
        
        #Starting the main frame
        self.options_login()
        
    #FUNCTION TO CLEAR MAIN SCREEN
    def clear_screen(self):
        for widget in self.main_content_frame.winfo_children():
            widget.destroy()
    
    #FUNCTION TO LOG OUT AN USER
    def log_out(self):
        self.USER_LOGGED = None
        self.clear_screen()
        self.options_login()
    
    #FUNCTION TO MAKE A TREEVIEW LIKE FOR STUDENT SEMESTRAL DATA
    def get_treeview_widget(self, root, data):
        
        # Configure styles
        style = ttk.Style()
        style.configure("Treeview", font=("Microsoft JhengHei UI", 12), rowheight=20)
        style.configure("Treeview.Heading", font=("Microsoft JhengHei UI", 16, "bold"))
        
        style.map("Treeview", background=[('selected', 'blue')],
                  foreground=[('selected', 'white')])
        style.configure("Treeview", background="white", foreground="black", fieldbackground="white")
        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])

        # Define a frame for the tree
        self.treeview_frame = Frame(root, background="#d8d8d8")
        
        # Define the Treeview
        self.tree = ttk.Treeview(self.treeview_frame, height=15, show='tree headings')
        # Define columns
        self.tree['columns'] = ('Course_ID', 'Course_Name','Grade')
        # Formatting columns
        self.tree.column("#0", width=120, minwidth=25)
        self.tree.column("Course_ID", anchor=CENTER, width=80)
        self.tree.column("Course_Name", anchor=CENTER, width=80)
        self.tree.column("Grade", anchor=CENTER, width=80)
        # Creating headings
        self.tree.heading("#0", text="Semester", anchor=W)
        self.tree.heading("Course_ID", text="Course ID", anchor=CENTER)
        self.tree.heading("Course_Name", text="Course name", anchor=CENTER)
        self.tree.heading("Grade", text="Grade", anchor=CENTER)
        
        # Inserting data into the Treeview
        mean_grade = 0
        taken_courses = 0
        for semester, courses in data.items():
            semester_id = self.tree.insert("", "end", text=f"Semester {semester}", open=True)
            for course, grade in courses.items():
                course_name = get_course_name(course)
                self.tree.insert(semester_id, "end", values=(course, course_name, grade))
                
                #GPA Calculation
                mean_grade += float(grade)
                taken_courses += 1

        try:
            mean_grade /= taken_courses
            mean_grade = round(mean_grade, 2)
            mean_score = self.tree.insert("", "end", text=f"GPA", open=True)
            self.tree.insert(mean_score, "end", values=('', '', mean_grade))
        except ZeroDivisionError:
            pass
        
        # Add vertical scrollbar
        self.tree_scroll = Scrollbar(self.treeview_frame, orient="vertical", command=self.tree.yview)
        self.tree_scroll.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=self.tree_scroll.set)
        
        # Pack the Treeview widget
        self.tree.pack(fill='both', expand=True)
        
        return self.treeview_frame
    
    #FUNCTIONS FOR LOGIN
    def options_login(self):
        """LOGIN OPTION"""
        self.clear_screen()
        
        #Setting the frame for the log in
        self.options_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.options_frame.grid(row=0, column=0, sticky="nswe")
        self.options_frame.columnconfigure(0, weight=1)
        self.options_frame.rowconfigure((0, 1), weight=1)
        
        #Logo home page
        self.logo = ImageTk.PhotoImage(Image.open('images/logo_homepage.png'))
        self.logo_label = Label(self.options_frame, image=self.logo, background="#d8d8d8")
        self.logo_label.grid(row=0, column=0, sticky="n")

        #Setting the button
        self.options_login_button = Button(self.options_frame, text="Log In", font=("Microsoft JhengHei UI", 12), command= self.login, padx=50)
        self.options_login_button.grid(row=1, column=0, sticky="n")
        
    def login(self):
        """LOGIN FRAME"""
        self.clear_screen()
        
        #Setting the login frame
        self.login_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.login_frame.grid(row=0, column=0, sticky="nswe")
        self.login_frame.columnconfigure((0,1), weight=1)
        self.login_frame.rowconfigure((0,1,2,3,4,5), weight=0, uniform='a')
        
        #Back button
        self.options_back = Button(self.login_frame, text="<<", command=self.options_login, font=("Microsoft JhengHei UI", 12))
        self.options_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Title label
        self.login_title_label = Label(self.login_frame, text="Log In", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.login_title_label.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        #Setting the labels and entries
        self.login_id_label = Label(self.login_frame, text="ID:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #ID
        self.login_id_label.grid(row=2, column=0, sticky="ne")
        self.login_id_entry = Entry(self.login_frame, borderwidth=5, validate='key', validatecommand=self.nvcmd, font=("Microsoft JhengHei UI", 12))
        self.login_id_entry.grid(row=2, column=1, sticky="nw", padx=20)
        
        self.login_password_label = Label(self.login_frame, text="Password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #PASSWORD
        self.login_password_label.grid(row=3, column=0, sticky="ne")
        self.login_password_entry = Entry(self.login_frame, borderwidth=5, show="*", validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.login_password_entry.grid(row=3, column=1, sticky="nw", padx=20)
        
        #Adding login button
        self.login_log_button = Button(self.login_frame, text="Log in", command=self.login_send, font=("Microsoft JhengHei UI", 12))
        self.login_log_button.grid(row=4, column=0, columnspan=2, sticky="n")
        
    def login_send(self):
        """Performs field evaluation and executes the verification of user data, and logs in the user if verification is successful"""
        id = self.login_id_entry.get()
        password = self.login_password_entry.get()
        
        if id and password:
            result = user_verificate(id, password)
            
            if result == 'logged':
                self.USER_LOGGED = id
                if self.USER_LOGGED == '01010100':
                    self.goduser_options()
                else:
                    self.logged_in_user()
                
            elif result == 'incorrectpassword':
                self.login_uncomplete_label = Label(self.login_frame, text="Incorrect password", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.login_uncomplete_label.grid(row=5, column=0, columnspan=2, sticky="we")
            else:
                self.login_uncomplete_label = Label(self.login_frame, text="User does not exist", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.login_uncomplete_label.grid(row=5, column=0, columnspan=2, sticky="we")
        else:
            self.login_uncomplete_label = Label(self.login_frame, text="Complete all fields", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
            self.login_uncomplete_label.grid(row=5, column=0, columnspan=2, sticky="we")
    
    #USER LOGGED IN - OPTIONS
    def logged_in_user(self):
        self.clear_screen()
        
        create_gpa_plot(self.USER_LOGGED)
        
        student_data = get_user_data(self.USER_LOGGED)
        
        #Setting the frame
        self.logged_in_user_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.logged_in_user_frame.grid(row=0, column=0, sticky="nwse")
        self.logged_in_user_frame.columnconfigure(0, weight=1)
        self.logged_in_user_frame.rowconfigure((0,1,2,3,4), weight=0, uniform='a')
        
        #Log out button
        self.logged_in_user_back_button = Button(self.logged_in_user_frame, text="Log out", command=self.log_out, font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Setting a welcome title
        self.logged_in_user_title_label = Label(self.logged_in_user_frame, text=f"Welcome, {student_data['name'].title()} {student_data['lastname'].title()}!", background="#d8d8d8", font=("Microsoft JhengHei UI", 24))
        self.logged_in_user_title_label.grid(row=1, column=0, sticky="n")
        
        self.logged_in_user_register_button = Button(self.logged_in_user_frame, text="See my grades", padx=40, command=self.see_user_grades, font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_register_button.grid(row=2, column= 0, sticky="n", pady=5)
        
        self.logged_in_user_input_data_button = Button(self.logged_in_user_frame, text="Download my grades pdf", command=self.download_grades_pdf, font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_input_data_button.grid(row=3, column= 0, sticky="n", pady=5)
        
        self.logged_in_user_input_data_button = Button(self.logged_in_user_frame, text="Change password", padx=29, command=self.logged_in_user_change_password, font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_input_data_button.grid(row=4, column= 0, sticky="n", pady=5)
    
    def download_grades_pdf(self):
        select_save_location_and_create_document(str(self.USER_LOGGED))
    
    def see_user_grades(self):
        self.clear_screen()
                
        #A semester option
        semesters = available_student_semesters(self.USER_LOGGED)
        semesters.append('All')
        data = get_user_semesters_data(self.USER_LOGGED, semester=semesters[-1])
        student_data = get_user_data(self.USER_LOGGED)
        
        # Setting the frame
        self.see_user_grades_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.see_user_grades_frame.grid(row=0, column=0, sticky="nswe")
        self.see_user_grades_frame.columnconfigure((0,1,2), weight=1, uniform='a')
        self.see_user_grades_frame.rowconfigure((0,1,2,3,4), weight=0)
        
        # Back button
        self.see_user_grades_back = Button(self.see_user_grades_frame, text="<<", command=self.logged_in_user, font=("Microsoft JhengHei UI", 12))
        self.see_user_grades_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.see_user_grades_title = Label(self.see_user_grades_frame, text=f"My grades", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.see_user_grades_title.grid(row=1, column=0, columnspan=3, sticky="nwe", pady=5)
        
        #Labels for user data
        self.see_user_grades_name_label = Label(self.see_user_grades_frame, text=f"Name: {student_data['name'].title()} {student_data['lastname'].title()}", background="#d8d8d8", font=("Microsoft JhengHei UI", 14))
        self.see_user_grades_name_label.grid(row=2, column=0, sticky="nwe", pady=5)
        
        self.see_user_grades_id_label = Label(self.see_user_grades_frame, text=f"ID: {student_data['id']}", background="#d8d8d8", font=("Microsoft JhengHei UI", 14))
        self.see_user_grades_id_label.grid(row=2, column=1, sticky="nwe", pady=5)
        
        self.see_user_grades_major_label = Label(self.see_user_grades_frame, text=f"Major: {student_data['major'].title()}", background="#d8d8d8", font=("Microsoft JhengHei UI", 14))
        self.see_user_grades_major_label.grid(row=2, column=2, sticky="nwe", pady=5)
        
        # Choosing a semester to display info and a button to show
        self.see_user_grades_clicked_semester = StringVar()
        self.see_user_grades_clicked_semester.set(semesters[-1])
        self.see_user_grades_semester_menu = OptionMenu(self.see_user_grades_frame, self.see_user_grades_clicked_semester, *semesters)
        self.see_user_grades_semester_menu.grid(row=3, column=0, sticky="nswe", pady=10)
        
        # Show button
        self.see_user_grades_show_button = Button(self.see_user_grades_frame, text="Show semester", command=self.see_user_grades_show_records, font=("Microsoft JhengHei UI", 12))
        self.see_user_grades_show_button.grid(row=3, column=1, sticky="nwe", padx=5, pady=10)
        
        # Show gpa button
        self.see_user_grades_show_gpa_button = Button(self.see_user_grades_frame, text="Show GPA plot", command=self.see_user_grades_show_gpa, font=("Microsoft JhengHei UI", 12))
        self.see_user_grades_show_gpa_button.grid(row=3, column=2, sticky="nwe", padx=5, pady=10)
        
        #Defining a treeview widget to display semester information
        self.treeview_student_records = self.get_treeview_widget(self.see_user_grades_frame, data)
        self.treeview_student_records.grid(row=4, column=0, columnspan=3, rowspan=3,sticky="nswe", pady=10)
    
    def see_user_grades_show_gpa(self):
        self.clear_screen()
        
        # Setting the frame
        self.see_user_grades_show_gpa_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.see_user_grades_show_gpa_frame.grid(row=0, column=0, sticky="nswe")
        self.see_user_grades_show_gpa_frame.columnconfigure((0), weight=1, uniform='a')
        self.see_user_grades_show_gpa_frame.rowconfigure((0,1,2), weight=0)
        
        # Back button
        self.see_user_grades_back = Button(self.see_user_grades_show_gpa_frame, text="<<", command=self.see_user_grades, font=("Microsoft JhengHei UI", 12))
        self.see_user_grades_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.see_user_grades_show_gpa_title = Label(self.see_user_grades_show_gpa_frame, text=f"My GPA plot", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.see_user_grades_show_gpa_title.grid(row=1, column=0, sticky="nwe", pady=5)
        
        image = Image.open('images/gpa_by_semester.png')
        photo = ImageTk.PhotoImage(image)
        self.gpa_plot = Label(self.see_user_grades_show_gpa_frame, image=photo, background="#d8d8d8")
        self.gpa_plot.image = photo
        self.gpa_plot.grid(row=2, column=0, sticky="nswe", pady=5)
    
    def see_user_grades_show_records(self):
        semester = self.see_user_grades_clicked_semester.get()
        
        data = get_user_semesters_data(self.USER_LOGGED, semester=semester)
        
        self.treeview_student_records.grid_forget()
        self.treeview_student_records = self.get_treeview_widget(self.see_user_grades_frame, data)
        self.treeview_student_records.grid(row=5, column=0, columnspan=3, rowspan=3,sticky="nswe", pady=10)
    
    def logged_in_user_change_password(self):
        self.clear_screen()
        
        #Setting the frame
        self.logged_in_user_change_password_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.logged_in_user_change_password_frame.grid(row=0, column=0, sticky="nwse")
        self.logged_in_user_change_password_frame.columnconfigure((0,1), weight=1)
        self.logged_in_user_change_password_frame.rowconfigure((0,1,2,3,4,5,6), weight=0, uniform='a')
        
        # Back button
        self.logged_in_user_change_password_back = Button(self.logged_in_user_change_password_frame, text="<<", command=self.logged_in_user, font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_change_password_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Title
        self.logged_in_user_change_password_title = Label(self.logged_in_user_change_password_frame, text="Change your password", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.logged_in_user_change_password_title.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        #Setting the labels and entrys for password, new password and confirm password
        self.logged_in_user_change_password_password_label = Label(self.logged_in_user_change_password_frame, text="Password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_change_password_password_label.grid(row=2, column=0, sticky="ne")
        self.logged_in_user_change_password_password_entry = Entry(self.logged_in_user_change_password_frame, width=30, borderwidth=5, show="*", validate='key', validatecommand=self.svcmd)
        self.logged_in_user_change_password_password_entry.grid(row=2, column=1, sticky="nw")
        
        self.logged_in_user_change_password_new_password_label = Label(self.logged_in_user_change_password_frame, text="New password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_change_password_new_password_label.grid(row=3, column=0, sticky="ne")
        self.logged_in_user_change_password_new_password_entry = Entry(self.logged_in_user_change_password_frame, width=30, borderwidth=5, show="*", validate='key', validatecommand=self.svcmd)
        self.logged_in_user_change_password_new_password_entry.grid(row=3, column=1, sticky="nw")
        
        self.logged_in_user_change_password_confirm_new_password_label = Label(self.logged_in_user_change_password_frame, text="Confirm new password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_change_password_confirm_new_password_label.grid(row=4, column=0, sticky="ne")
        self.logged_in_user_change_password_confirm_new_password_entry = Entry(self.logged_in_user_change_password_frame, width=30, borderwidth=5, show="*", validate='key', validatecommand=self.svcmd)
        self.logged_in_user_change_password_confirm_new_password_entry.grid(row=4, column=1, sticky="nw")
        
        #Button to send new password
        self.logged_in_user_change_password_send_button = Button(self.logged_in_user_change_password_frame, text="Change", command=self.logged_in_user_change_password_send, font=("Microsoft JhengHei UI", 12))
        self.logged_in_user_change_password_send_button.grid(row=5, column=0, columnspan=2, sticky="n")
    
    def logged_in_user_change_password_send(self):
        password = self.logged_in_user_change_password_password_entry.get()
        new_password = self.logged_in_user_change_password_new_password_entry.get()
        confirm_new_password = self.logged_in_user_change_password_confirm_new_password_entry.get()
        
        if password and new_password and confirm_new_password:
            if new_password == confirm_new_password:
                result = change_user_password(self.USER_LOGGED, password, new_password)
                if result:
                    self.logged_in_user()
                else:
                    self.logged_in_user_change_password_fail_label = Label(self.logged_in_user_change_password_frame, text="Password is not correct", background="#d8d8d8", fg="red", font=("Microsoft JhengHei UI", 12))     
                    self.logged_in_user_change_password_fail_label.grid(row=6, column=0, columnspan=2, sticky="nwe")         
            else:
                self.logged_in_user_change_password_fail_label = Label(self.logged_in_user_change_password_frame, text="New password fields do not match", background="#d8d8d8", fg="red", font=("Microsoft JhengHei UI", 12))     
                self.logged_in_user_change_password_fail_label.grid(row=6, column=0, columnspan=2, sticky="nwe")
        else:
            self.logged_in_user_change_password_fail_label = Label(self.logged_in_user_change_password_frame, text="Complete all fields", background="#d8d8d8", fg="red", font=("Microsoft JhengHei UI", 12))     
            self.logged_in_user_change_password_fail_label.grid(row=6, column=0, columnspan=2, sticky="nwe")

    #GOD USER OPTIONS        
    def goduser_options(self):
        """GOD USER OPTIONS FRAME"""
        self.clear_screen()
        
        #Setting the frame
        self.goduser_options_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_options_frame.grid(row=0, column=0, sticky="nwse")
        self.goduser_options_frame.columnconfigure(0, weight=1)
        self.goduser_options_frame.rowconfigure((0,1,2,3,4,5,6,7), weight=0, uniform='a')
        
        #Log out button
        self.goduser_options_back_button = Button(self.goduser_options_frame, text="Log out", command=self.log_out, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Setting a welcome title
        self.goduser_options_title_label = Label(self.goduser_options_frame, text="Welcome, admin!", background="#d8d8d8", font=("Microsoft JhengHei UI", 24))
        self.goduser_options_title_label.grid(row=1, column=0, sticky="nwe")
        
        #Setting a button for register students
        self.goduser_options_register_button = Button(self.goduser_options_frame, text="Register student", command=self.goduser_register_option, padx=40, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_register_button.grid(row=2, column= 0, sticky="n", pady=15)
        
        #Setting a button for to set data for students
        self.goduser_options_input_data_button = Button(self.goduser_options_frame, text="Input student data", command=self.goduser_input_user_data_option, padx=33, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_input_data_button.grid(row=3, column= 0, sticky="n", pady=15)
        
        #Button to manage courses
        self.goduser_options_manage_course_button = Button(self.goduser_options_frame, text="Manage courses", command=self.goduser_manage_course_option, padx=42, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_manage_course_button.grid(row=4, column= 0, sticky="n", pady=15)
        
        #Button to change user data
        self.goduser_options_change_user_button = Button(self.goduser_options_frame, text="Change student data", padx=25, command=self.goduser_change_student_data_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_change_user_button.grid(row=5, column= 0, sticky="n", pady=15)
        
        #Button to delete user
        self.goduser_options_delete_user_button = Button(self.goduser_options_frame, text="Delete student", padx=47, command=self.goduser_delete_user_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_delete_user_button.grid(row=6, column= 0, sticky="n", pady=15)
        
        #Button to change goduser password
        self.goduser_options_change_admin_password_button = Button(self.goduser_options_frame, text="Change admin password", padx=11, command=self.goduser_change_admin_password_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_change_admin_password_button.grid(row=7, column= 0, sticky="n", pady=15)
    
    #GOD USER REGISTER OPTIONS
    def goduser_register_option(self):
        """GOD USER REGISTER OPTION FRAME"""
        self.clear_screen()
        
        #Setting the frame
        self.goduser_register_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_register_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_register_frame.columnconfigure((0,1), weight=1)
        self.goduser_register_frame.rowconfigure((0,1,2,3,4,5,6,7,8,9,10), weight=0, uniform='a')
        
        #Back button
        self.goduser_options_back = Button(self.goduser_register_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_back.grid(row=0, column=0, sticky="nw", padx=10, pady=5)
        
        #Setting a title for the frame
        self.goduser_register_title_label = Label(self.goduser_register_frame, text="Register a student", font=("Microsoft JhengHei UI", 20), background="#d8d8d8")
        self.goduser_register_title_label.grid(row=1, column=0, columnspan=2, sticky="we")
        
        #Creating the labels and its entrys
        self.goduser_register_name_label = Label(self.goduser_register_frame, text="Name:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_name_label.grid(row=2, column=0, sticky="e")
        self.goduser_register_name_entry = Entry(self.goduser_register_frame, width=40, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_name_entry.grid(row=2, column=1, sticky="w")
        
        self.goduser_register_lastname_label = Label(self.goduser_register_frame, text="Last:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_lastname_label.grid(row=3, column=0, sticky="e")
        self.goduser_register_lastname_entry = Entry(self.goduser_register_frame, width=40, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_lastname_entry.grid(row=3, column=1, sticky="w")
        
        self.goduser_register_id_label = Label(self.goduser_register_frame, text="ID:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_id_label.grid(row=4, column=0, sticky="e")
        self.goduser_register_id_entry = Entry(self.goduser_register_frame, width=40, borderwidth=5, validate='key', validatecommand=self.nvcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_id_entry.grid(row=4, column=1, sticky="w")
        
        
        self.goduser_register_major_label = Label(self.goduser_register_frame, text="Major:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_major_label.grid(row=5, column=0, sticky="e")
        self.goduser_register_major_clicked = StringVar()
        self.goduser_register_major_clicked.set(VALID_MAJORS[0])
        self.goduser_register_major_menu = OptionMenu(self.goduser_register_frame, self.goduser_register_major_clicked, *VALID_MAJORS)
        self.goduser_register_major_menu.grid(row=5, column=1, sticky="w")
        
        self.goduser_register_email_label = Label(self.goduser_register_frame, text="Email:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_email_label.grid(row=6, column=0, sticky="e")
        self.goduser_register_email_entry = Entry(self.goduser_register_frame, width=40, borderwidth=5, validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_email_entry.grid(row=6, column=1, sticky="w")
        
        self.goduser_register_password_label = Label(self.goduser_register_frame, text="Temporary password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_password_label.grid(row=7, column=0, sticky="e")
        self.goduser_register_password_entry = Entry(self.goduser_register_frame, width=40, borderwidth=5, show="*", validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_password_entry.grid(row=7, column=1, sticky="w")
        
        self.goduser_register_confirmpw_label = Label(self.goduser_register_frame, text="Confirm password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_register_confirmpw_label.grid(row=8, column=0, sticky="e")
        self.goduser_register_confirmpw_entry = Entry(self.goduser_register_frame, width=40, borderwidth=5, show="*", validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_confirmpw_entry.grid(row=8, column=1, sticky="w")
        
        #Setting button to send information
        self.goduser_register_send_button = Button(self.goduser_register_frame, text="Send", command=self.goduser_register_send, font=("Microsoft JhengHei UI", 12))
        self.goduser_register_send_button.grid(row=9, column=0, columnspan=2, sticky="n")
    
    def goduser_register_send(self):
        """Performs the field validation and registration of users."""
        #Getting inputs
        name = self.goduser_register_name_entry.get()
        lastname = self.goduser_register_lastname_entry.get()
        id = self.goduser_register_id_entry.get()
        major = self.goduser_register_major_clicked.get()
        email = self.goduser_register_email_entry.get()
        password = self.goduser_register_password_entry.get()
        confirmpw = self.goduser_register_confirmpw_entry.get()
        
        #Confirming inputs before sending the register request
        if name and lastname and id and major and email and password and confirmpw:
            if major.title() in VALID_MAJORS:
                if '@' in email:
                    if password == confirmpw:
                        result = register_user(id, password) # requesting registration for user
                        
                        if result:
                            store_user_data(id, name.lower().strip(), lastname.lower().strip(), major.lower(), email.lower())
                            self.clear_screen()
                            self.goduser_options()
                        else:
                            Label(self.goduser_register_frame, text="Student already registered", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=10, column=0, columnspan=2, sticky="we")
                    else:
                        Label(self.goduser_register_frame, text="Passwords are not equal", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=10, column=0, columnspan=2, sticky="we")
                else:
                    Label(self.goduser_register_frame, text="Email not valid", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=10, column=0, columnspan=2, sticky="we")
            else:
                Label(self.goduser_register_frame, text="Degree not valid", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=10, column=0, columnspan=2, sticky="we")
        else:
            Label(self.goduser_register_frame, text="Complete all fields", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=10, column=0, columnspan=2, sticky="we")
    
    #GOD USER INPUT USER DATA OPTIONS
    def goduser_input_user_data_option(self):
        """USER DATA INPUT SEARCH FRAME"""
        self.clear_screen()
        
        # Setting the frame
        self.goduser_input_user_data_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_input_user_data_option_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_input_user_data_option_frame.columnconfigure((0,1), weight=1)
        self.goduser_input_user_data_option_frame.rowconfigure((0,1,2,3,4), weight=0, uniform='a')
        
        # Back button
        self.goduser_input_user_data_option_back = Button(self.goduser_input_user_data_option_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.goduser_input_user_data_option_title = Label(self.goduser_input_user_data_option_frame, text="Search for student record", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_input_user_data_option_title.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        # Course id label and entry
        self.goduser_input_user_data_option_student_id_label = Label(self.goduser_input_user_data_option_frame, text="Student id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_student_id_label.grid(row=2, column=0, sticky="ne")
        self.goduser_input_user_data_option_student_id_entry = Entry(self.goduser_input_user_data_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.nvcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_student_id_entry.grid(row=2, column=1, sticky="nw")
        
        # Search button
        self.goduser_input_user_data_option_student_id_search_button = Button(self.goduser_input_user_data_option_frame, text="Search", command=self.goduser_input_user_data_option_student_records, font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_student_id_search_button.grid(row=3, column=0, columnspan=2, sticky="n")

    def goduser_input_user_data_option_student_records(self, id=False):
        if id:
            self.student_id = id
        else:
            self.student_id = self.goduser_input_user_data_option_student_id_entry.get()
        
        if self.student_id:
            search = user_exists(self.student_id)
            
            if search:
                self.clear_screen()
                
                create_gpa_plot(self.student_id)
                
                #A semester option
                semesters = available_student_semesters(self.student_id)
                semesters.append('All')
                data = get_user_semesters_data(self.student_id, semester=semesters[-1])
                student_data = get_user_data(self.student_id)
                
                # Setting the frame
                self.goduser_input_user_data_option_student_records_frame = Frame(self.main_content_frame, background="#d8d8d8")
                self.goduser_input_user_data_option_student_records_frame.grid(row=0, column=0, sticky="nswe")
                self.goduser_input_user_data_option_student_records_frame.columnconfigure((0,1,2), weight=1, uniform='a')
                self.goduser_input_user_data_option_student_records_frame.rowconfigure((0,1,2,3,4,5), weight=0)
                
                # Back button
                self.goduser_input_user_data_option_student_records_back = Button(self.goduser_input_user_data_option_student_records_frame, text="<<", command=self.goduser_input_user_data_option, font=("Microsoft JhengHei UI", 12))
                self.goduser_input_user_data_option_student_records_back.grid(row=0, column=0, sticky="nw", padx=10, pady=15)
                
                # Title
                self.goduser_input_user_data_option_student_records_title = Label(self.goduser_input_user_data_option_student_records_frame, text=f"Student records", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
                self.goduser_input_user_data_option_student_records_title.grid(row=1, column=0, columnspan=3, sticky="nwe")
                
                #Labels for user data
                self.goduser_input_user_data_option_student_records_name_label = Label(self.goduser_input_user_data_option_student_records_frame, text=f"Name: {student_data['name'].title()} {student_data['lastname'].title()}", background="#d8d8d8", font=("Microsoft JhengHei UI", 14))
                self.goduser_input_user_data_option_student_records_name_label.grid(row=2, column=0, sticky="nwe")
                
                self.goduser_input_user_data_option_student_records_id_label = Label(self.goduser_input_user_data_option_student_records_frame, text=f"ID: {student_data['id']}", background="#d8d8d8", font=("Microsoft JhengHei UI", 14))
                self.goduser_input_user_data_option_student_records_id_label.grid(row=2, column=1, sticky="nwe")
                
                self.goduser_input_user_data_option_student_records_major_label = Label(self.goduser_input_user_data_option_student_records_frame, text=f"Major: {student_data['major'].title()}", background="#d8d8d8", font=("Microsoft JhengHei UI", 14))
                self.goduser_input_user_data_option_student_records_major_label.grid(row=2, column=2, sticky="nwe")
                
                # Choosing a semester to display info and a button to show
                self.goduser_input_user_data_option_student_records_clicked_semester = StringVar()
                self.goduser_input_user_data_option_student_records_clicked_semester.set(semesters[-1])
                self.goduser_input_user_data_option_student_records_semester_menu = OptionMenu(self.goduser_input_user_data_option_student_records_frame, self.goduser_input_user_data_option_student_records_clicked_semester, *semesters)
                self.goduser_input_user_data_option_student_records_semester_menu.grid(row=3, column=0, sticky="nswe")
                
                # Show button
                self.goduser_input_user_data_option_student_records_show_button = Button(self.goduser_input_user_data_option_student_records_frame, text="Show semester", command=lambda:self.goduser_input_user_data_option_show_records(self.student_id), padx=200, font=("Microsoft JhengHei UI", 12))
                self.goduser_input_user_data_option_student_records_show_button.grid(row=3, column=1, sticky="nwe", padx=5)
                
                # Show gpa plot button
                self.goduser_input_user_data_option_student_records_show_gpa_button = Button(self.goduser_input_user_data_option_student_records_frame, text="Show GPA plot", padx=200, command=self.goduser_input_user_data_option_show_gpa, font=("Microsoft JhengHei UI", 12))
                self.goduser_input_user_data_option_student_records_show_gpa_button.grid(row=3, column=2, sticky="nwe", padx=5)
                
                #Creating buttons for adding a record, modifying a record, and deleting a record
                self.goduser_input_user_data_option_student_records_add_button = Button(self.goduser_input_user_data_option_student_records_frame, text="Add record", command=lambda:self.goduser_input_user_data_option_add_record_option(self.student_id), font=("Microsoft JhengHei UI", 12))
                self.goduser_input_user_data_option_student_records_add_button.grid(row=4, column=0, sticky="nwe", padx=5)
                
                self.goduser_input_user_data_option_student_records_modify_button = Button(self.goduser_input_user_data_option_student_records_frame, text="Modify record", command=lambda:self.goduser_input_user_data_option_modify_record_option(self.student_id), font=("Microsoft JhengHei UI", 12))
                self.goduser_input_user_data_option_student_records_modify_button.grid(row=4, column=1, sticky="nwe", padx=5)
                
                self.goduser_input_user_data_option_student_records_delete_button = Button(self.goduser_input_user_data_option_student_records_frame, text="Delete record", command=lambda:self.goduser_input_user_data_option_delete_record_option(self.student_id), font=("Microsoft JhengHei UI", 12))
                self.goduser_input_user_data_option_student_records_delete_button.grid(row=4, column=2, sticky="nwe", padx=5)
                
                #Defining a treeview widget to display semester information
                self.treeview_student_records = self.get_treeview_widget(self.goduser_input_user_data_option_student_records_frame, data)
                self.treeview_student_records.grid(row=5, column=0, columnspan=3, rowspan=3,sticky="nswe")
            else:
                if not id:
                    # Setting a fail label
                    Label(self.goduser_input_user_data_option_frame, text="Student not found", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
        else:
            if not id:
                # Setting a fail label
                Label(self.goduser_input_user_data_option_frame, text="Complete the field", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
    
    def goduser_input_user_data_option_show_gpa(self):
        self.clear_screen()
        
        # Setting the frame
        self.goduser_input_user_data_option_show_gpa_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_input_user_data_option_show_gpa_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_input_user_data_option_show_gpa_frame.columnconfigure((0), weight=1, uniform='a')
        self.goduser_input_user_data_option_show_gpa_frame.rowconfigure((0,1,2), weight=0)
        
        # Back button
        self.goduser_input_user_data_option_student_records_back = Button(self.goduser_input_user_data_option_show_gpa_frame, text="<<", command=lambda:self.goduser_input_user_data_option_student_records(self.student_id), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_student_records_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.goduser_input_user_data_option_show_gpa_title = Label(self.goduser_input_user_data_option_show_gpa_frame, text=f"Student ID's {self.student_id} GPA", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_input_user_data_option_show_gpa_title.grid(row=1, column=0, sticky="nwe", pady=5)
        
        image = Image.open('images/gpa_by_semester.png')
        photo = ImageTk.PhotoImage(image)
        self.gpa_plot = Label(self.goduser_input_user_data_option_show_gpa_frame, image=photo, background="#d8d8d8")
        self.gpa_plot.image = photo
        self.gpa_plot.grid(row=2, column=0, sticky="nswe", pady=5)
    
    def goduser_input_user_data_option_show_records(self, student_id):
        semester = self.goduser_input_user_data_option_student_records_clicked_semester.get()
        
        data = get_user_semesters_data(student_id, semester=semester)
        
        self.treeview_student_records.grid_forget()
        self.treeview_student_records = self.get_treeview_widget(self.goduser_input_user_data_option_student_records_frame, data)
        self.treeview_student_records.grid(row=5, column=0, columnspan=3, rowspan=3,sticky="nswe", pady=10)

    def goduser_input_user_data_option_add_record_option(self, student_id):
        self.clear_screen()
        
        courses = get_courses()
        
        #Setting a student id variable to get the value later
        self.student_id = student_id
        
        # Setting the frame
        self.goduser_input_user_data_option_add_record_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_input_user_data_option_add_record_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_input_user_data_option_add_record_frame.columnconfigure((0,1,2), weight=1)
        self.goduser_input_user_data_option_add_record_frame.rowconfigure((0,1,2,3,4,5), weight=1)
        
        # Back button
        self.goduser_input_user_data_option_add_record_back = Button(self.goduser_input_user_data_option_add_record_frame, text="<<", command=lambda: self.goduser_input_user_data_option_student_records(self.student_id), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_add_record_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.goduser_input_user_data_option_add_record_title = Label(self.goduser_input_user_data_option_add_record_frame, text=f"Add record for student ID: {student_id}", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_input_user_data_option_add_record_title.grid(row=1, column=0, columnspan=3, sticky="nwe", pady=5)
        
        #Available courses scrollable frame
        self.goduser_input_user_data_option_add_record_available_courses_label = Label(self.goduser_input_user_data_option_add_record_frame, text="Available course ID's", font=("Microsoft JhengHei UI", 18), background="#d8d8d8")
        self.goduser_input_user_data_option_add_record_available_courses_label.grid(row=2, column=0, sticky="nwe")
        
        self.scrollable_course_ids_frame = ScrollableFrame(self.goduser_input_user_data_option_add_record_frame)
        for course, course_name in courses.items():
            Label(self.scrollable_course_ids_frame.interior, text=f"{course}: {course_name}", font=("Microsoft JhengHei UI", 14)).pack(fill=X, expand=True)
        self.scrollable_course_ids_frame.grid(row=3, column=0, rowspan=2, sticky="nwe")
        
        # Course id entry
        self.goduser_input_user_data_option_add_record_course_id_label = Label(self.goduser_input_user_data_option_add_record_frame, text="Course id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_add_record_course_id_label.grid(row=2, column=1, sticky="ne", pady=5)
        self.goduser_input_user_data_option_add_record_course_id_entry = Entry(self.goduser_input_user_data_option_add_record_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_add_record_course_id_entry.grid(row=2, column=2, sticky="nw", pady=5)
        
        # Grade entry
        self.goduser_input_user_data_option_add_record_grade_label = Label(self.goduser_input_user_data_option_add_record_frame, text="Grade:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_add_record_grade_label.grid(row=3, column=1, sticky="ne", pady=5)
        
        self.goduser_input_user_data_option_add_record_grade_clicked = StringVar()
        self.goduser_input_user_data_option_add_record_grade_clicked.set(VALID_GRADES[-1])
        self.goduser_input_user_data_option_add_record_grade_menu = OptionMenu(self.goduser_input_user_data_option_add_record_frame, self.goduser_input_user_data_option_add_record_grade_clicked, *VALID_GRADES)
        self.goduser_input_user_data_option_add_record_grade_menu.config(width=27)
        self.goduser_input_user_data_option_add_record_grade_menu.grid(row=3, column=2, sticky="nw", pady=5)
        
        # Add record button
        self.goduser_input_user_data_option_add_record_send = Button(self.goduser_input_user_data_option_add_record_frame, text="Add record", command=lambda:self.goduser_input_user_data_option_records_send('add'), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_add_record_send.grid(row=4, column=1, columnspan=2, sticky="n", padx=10, pady=10)
    
    def goduser_input_user_data_option_modify_record_option(self, student_id):
        self.clear_screen()
        
        #Setting a student id variable to get the value later
        self.student_id = student_id
        
        # Setting the frame
        self.goduser_input_user_data_option_modify_record_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_input_user_data_option_modify_record_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_input_user_data_option_modify_record_frame.columnconfigure((0,1), weight=1)
        self.goduser_input_user_data_option_modify_record_frame.rowconfigure((0,1,2,3,4,5), weight=1)
        
        # Back button
        self.goduser_input_user_data_option_modify_record_back = Button(self.goduser_input_user_data_option_modify_record_frame, text="<<", command=lambda: self.goduser_input_user_data_option_student_records(self.student_id), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_modify_record_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.goduser_input_user_data_option_modify_record_title = Label(self.goduser_input_user_data_option_modify_record_frame, text=f"Modify record for student ID: {student_id}", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_input_user_data_option_modify_record_title.grid(row=1, column=0, columnspan=2, sticky="nwe", pady=5)
        
        # Course id entry
        self.goduser_input_user_data_option_modify_record_course_id_label = Label(self.goduser_input_user_data_option_modify_record_frame, text="Course id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_modify_record_course_id_label.grid(row=2, column=0, sticky="ne")
        self.goduser_input_user_data_option_modify_record_course_id_entry = Entry(self.goduser_input_user_data_option_modify_record_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_modify_record_course_id_entry.grid(row=2, column=1, sticky="nw")
        
        # New grade entry
        self.goduser_input_user_data_option_modify_record_grade_label = Label(self.goduser_input_user_data_option_modify_record_frame, text="New grade:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_modify_record_grade_label.grid(row=3, column=0, sticky="ne")
        
        self.goduser_input_user_data_option_modify_record_grade_clicked = StringVar()
        self.goduser_input_user_data_option_modify_record_grade_clicked.set(VALID_GRADES[-1])
        self.goduser_input_user_data_option_modify_record_grade_menu = OptionMenu(self.goduser_input_user_data_option_modify_record_frame, self.goduser_input_user_data_option_modify_record_grade_clicked, *VALID_GRADES)
        self.goduser_input_user_data_option_modify_record_grade_menu.config(width=27)
        self.goduser_input_user_data_option_modify_record_grade_menu.grid(row=3, column=1, sticky="nw")
        
        # Modify record button
        self.goduser_input_user_data_option_modify_record_send = Button(self.goduser_input_user_data_option_modify_record_frame, text="Modify record", command=lambda:self.goduser_input_user_data_option_records_send('modify'), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_modify_record_send.grid(row=4, column=0, columnspan=2, sticky="n", padx=10, pady=10)
    
    def goduser_input_user_data_option_delete_record_option(self, student_id):
        self.clear_screen()
        
        #Setting a student id variable to get the value later
        self.student_id = student_id
        
        # Setting the frame
        self.goduser_input_user_data_option_delete_record_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_input_user_data_option_delete_record_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_input_user_data_option_delete_record_frame.columnconfigure((0,1), weight=1)
        self.goduser_input_user_data_option_delete_record_frame.rowconfigure((0,1,2,3,4), weight=1)
        
        # Back button
        self.goduser_input_user_data_option_delete_record_back = Button(self.goduser_input_user_data_option_delete_record_frame, text="<<", command=lambda: self.goduser_input_user_data_option_student_records(self.student_id), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_delete_record_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.goduser_input_user_data_option_delete_record_title = Label(self.goduser_input_user_data_option_delete_record_frame, text=f"Delete record for student ID: {student_id}", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_input_user_data_option_delete_record_title.grid(row=1, column=0, columnspan=2, sticky="nwe", pady=5)
        
        # Course id entry
        self.goduser_input_user_data_option_delete_record_course_id_label = Label(self.goduser_input_user_data_option_delete_record_frame, text="Course id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_delete_record_course_id_label.grid(row=2, column=0, sticky="ne")
        self.goduser_input_user_data_option_delete_record_course_id_entry = Entry(self.goduser_input_user_data_option_delete_record_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_delete_record_course_id_entry.grid(row=2, column=1, sticky="nw")
        
        # delete record button
        self.goduser_input_user_data_option_delete_record_send = Button(self.goduser_input_user_data_option_delete_record_frame, text="Delete record", command=lambda:self.goduser_input_user_data_option_records_send('delete'), font=("Microsoft JhengHei UI", 12))
        self.goduser_input_user_data_option_delete_record_send.grid(row=3, column=0, columnspan=2, sticky="n", padx=10, pady=10)
    
    def goduser_input_user_data_option_records_send(self, action):
        if action == 'add':
            course_id = self.goduser_input_user_data_option_add_record_course_id_entry.get()
            grade = self.goduser_input_user_data_option_add_record_grade_clicked.get()
            
            if course_id:
                if course_exists(course_id):
                    result = add_student_enrollment(self.student_id, course_id, grade)
                    if result:
                        self.goduser_input_user_data_option_student_records(self.student_id)
                    else:
                        # Setting a fail label
                        Label(self.goduser_input_user_data_option_add_record_frame, text="Course enrollment already exists, try to modify it", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=5, column=1, columnspan=2, sticky="nwe")
                else:
                    # Setting a fail label
                    Label(self.goduser_input_user_data_option_add_record_frame, text="Course does not exist", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=5, column=1, columnspan=2, sticky="nwe")
            else:
                # Setting a fail label
                Label(self.goduser_input_user_data_option_add_record_frame, text="Complete course id field", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=5, column=1, columnspan=2, sticky="nwe")
                
        if action == 'modify':
            course_id = self.goduser_input_user_data_option_modify_record_course_id_entry.get()
            grade = self.goduser_input_user_data_option_modify_record_grade_clicked.get()
            
            if course_id:
                if course_enrollment_exists(self.student_id, course_id):
                    result = modify_student_enrollment(self.student_id, course_id, grade)
                    if result:
                        self.goduser_input_user_data_option_student_records(self.student_id)
                    else:
                        # Setting a fail label
                        Label(self.goduser_input_user_data_option_modify_record_frame, text="Enrollment could not be modified", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=5, column=0, columnspan=2, sticky="nwe")
                else:
                    # Setting a fail label
                    Label(self.goduser_input_user_data_option_modify_record_frame, text="Enrollment does not exist", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=5, column=0, columnspan=2, sticky="nwe")
            else:
                # Setting a fail label
                Label(self.goduser_input_user_data_option_modify_record_frame, text="Complete course id field", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=5, column=0, columnspan=2, sticky="nwe")
        
        if action == 'delete':
            course_id = self.goduser_input_user_data_option_delete_record_course_id_entry.get()
            
            if course_id:
                if course_enrollment_exists(self.student_id, course_id):
                    result = delete_student_enrollment(self.student_id, course_id)
                    if result:
                        self.goduser_input_user_data_option_student_records(self.student_id)
                    else:
                        # Setting a fail label
                        Label(self.goduser_input_user_data_option_delete_record_frame, text="Enrollment could not be deleted", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
                else:
                    # Setting a fail label
                    Label(self.goduser_input_user_data_option_delete_record_frame, text="Enrollment does not exist", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
            else:
                # Setting a fail label
                Label(self.goduser_input_user_data_option_delete_record_frame, text="Complete course id field", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
    
    #GOD USER CHANGE STUDENT DATA FRAMES
    def goduser_change_student_data_option(self):
        self.clear_screen()

        # Setting the frame
        self.goduser_change_student_data_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_change_student_data_option_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_change_student_data_option_frame.columnconfigure((0,1), weight=1)
        self.goduser_change_student_data_option_frame.rowconfigure((0,1,2,3,4), weight=0)

        # Back button
        self.goduser_change_student_data_option_back = Button(self.goduser_change_student_data_option_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
        self.goduser_change_student_data_option_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Title
        self.goduser_change_student_data_option_title = Label(self.goduser_change_student_data_option_frame, text="Change student data", font=('Microsoft JhengHei UI', 24) ,background="#d8d8d8")
        self.goduser_change_student_data_option_title.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        #Label and entry for student's id
        self.goduser_change_student_data_option_student_id = Label(self.goduser_change_student_data_option_frame, text="Student ID:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_change_student_data_option_student_id.grid(row=2, column=0, sticky="ne", pady=10)
        self.goduser_change_student_data_option_student_id_entry = Entry(self.goduser_change_student_data_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.nvcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_change_student_data_option_student_id_entry.grid(row=2, column=1, sticky="nw", pady=10)
        
        #Button to search student ID
        self.goduser_change_student_data_option_send = Button(self.goduser_change_student_data_option_frame, text="Search for student", command=self.goduser_change_id_student_data_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_change_student_data_option_send.grid(row=3, column=0, columnspan=2, sticky="n", padx=10, pady=10)
    
    def goduser_change_id_student_data_option(self):
        self.student_id = self.goduser_change_student_data_option_student_id_entry.get()
        
        if self.student_id:
            if user_exists(self.student_id):
                
                self.clear_screen()
                # Setting the frame
                self.goduser_change_id_student_data_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
                self.goduser_change_id_student_data_option_frame.grid(row=0, column=0, sticky="nswe")
                self.goduser_change_id_student_data_option_frame.columnconfigure((0,1), weight=1)
                self.goduser_change_id_student_data_option_frame.rowconfigure((0,1,2,3,4,5,6,7,8), weight=0)

                # Back button
                self.goduser_change_id_student_data_option_back = Button(self.goduser_change_id_student_data_option_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
                
                #Title
                self.goduser_change_id_student_data_option_title = Label(self.goduser_change_id_student_data_option_frame, text=f"Change data of student ID's: {self.student_id}", font=('Microsoft JhengHei UI', 24) ,background="#d8d8d8")
                self.goduser_change_id_student_data_option_title.grid(row=1, column=0, columnspan=2, sticky="nwe")
                
                #Label and entry for student's data
                self.goduser_change_id_student_data_option_student_name = Label(self.goduser_change_id_student_data_option_frame, text="Name:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_name.grid(row=2, column=0, sticky="ne", pady=20)
                self.goduser_change_id_student_data_option_student_name_entry = Entry(self.goduser_change_id_student_data_option_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_name_entry.grid(row=2, column=1, sticky="nw", pady=20)
                
                self.goduser_change_id_student_data_option_student_lastname = Label(self.goduser_change_id_student_data_option_frame, text="Last name:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_lastname.grid(row=3, column=0, sticky="ne", pady=20)
                self.goduser_change_id_student_data_option_student_lastname_entry = Entry(self.goduser_change_id_student_data_option_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_lastname_entry.grid(row=3, column=1, sticky="nw", pady=20)
                
                self.goduser_change_id_student_data_option_student_email = Label(self.goduser_change_id_student_data_option_frame, text="Email:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_email.grid(row=4, column=0, sticky="ne", pady=20)
                self.goduser_change_id_student_data_option_student_email_entry = Entry(self.goduser_change_id_student_data_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_email_entry.grid(row=4, column=1, sticky="nw", pady=20)
                
                self.goduser_change_id_student_data_option_student_major_label = Label(self.goduser_change_id_student_data_option_frame, text="Major:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_major_label.grid(row=5, column=0, sticky="e", pady=20)
                self.goduser_change_id_student_data_option_student_major_clicked = StringVar()
                self.goduser_change_id_student_data_option_student_major_clicked.set(VALID_MAJORS[0])
                self.goduser_change_id_student_data_option_student_major_menu = OptionMenu(self.goduser_change_id_student_data_option_frame, self.goduser_change_id_student_data_option_student_major_clicked, *VALID_MAJORS)
                self.goduser_change_id_student_data_option_student_major_menu.grid(row=5, column=1, sticky="w", pady=20)
                
                self.goduser_change_id_student_data_option_student_indication_label = Label(self.goduser_change_id_student_data_option_frame, text="Leave blank the spaces that are not to be modified", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_student_indication_label.grid(row=6, column=0, columnspan=2, sticky="nwe", pady=20)
                
                #Button to search student ID
                self.goduser_change_id_student_data_option_send_button = Button(self.goduser_change_id_student_data_option_frame, text="Change data", command=self.goduser_change_id_student_data_option_send, font=("Microsoft JhengHei UI", 12))
                self.goduser_change_id_student_data_option_send_button.grid(row=7, column=0, columnspan=2, sticky="n", padx=10, pady=20)
                
            else:
                # Setting a fail label
                Label(self.goduser_change_student_data_option_frame, text="Student does not exists", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
        else:
            # Setting a fail label
            Label(self.goduser_change_student_data_option_frame, text="Complete the field", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="nwe")
    
    def goduser_change_id_student_data_option_send(self):
        student_id = self.student_id
        name = self.goduser_change_id_student_data_option_student_name_entry.get().strip().lower()
        lastname = self.goduser_change_id_student_data_option_student_lastname_entry.get().strip().lower()
        email = self.goduser_change_id_student_data_option_student_email_entry.get().lower()
        major = self.goduser_change_id_student_data_option_student_major_clicked.get().lower()
        
        if '@' in email or not email:
            result = change_user_data(student_id, name, lastname, major, email)
            if result:
                self.goduser_options()
            else:
                # Setting a fail label
                Label(self.goduser_change_id_student_data_option_frame, text="Change could not be performed", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=8, column=0, columnspan=2, sticky="nwe")
        else:
            # Setting a fail label
            Label(self.goduser_change_id_student_data_option_frame, text="Enter a valid email", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=8, column=0, columnspan=2, sticky="nwe")
    
    #GOD USER MANAGE COURSE OPTION            
    def goduser_manage_course_option(self):
        """MANAGE COURSES FRAME"""
        self.clear_screen()
        
        #Setting the frame
        self.goduser_manage_course_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_manage_course_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_manage_course_frame.columnconfigure((0), weight=1)
        self.goduser_manage_course_frame.rowconfigure((0,1,2,3,4), weight=0, uniform='a')
        
        #Back button
        self.goduser_options_back = Button(self.goduser_manage_course_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Setting a title
        self.goduser_manage_course_title = Label(self.goduser_manage_course_frame, text="Manage courses", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_manage_course_title.grid(row=1, column=0, sticky=" nwe")
        
        #Setting a button to add a course
        self.goduser_manage_course_add_button = Button(self.goduser_manage_course_frame, text="Add course", command=self.goduser_manage_course_add_option, padx=68.2, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_add_button.grid(row=2, column=0, sticky="n")
        
        #Setting a button to modify a course
        self.goduser_manage_course_modify_button = Button(self.goduser_manage_course_frame, text="Modify course", command=self.goduser_manage_course_modify_option, padx=60, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_modify_button.grid(row=3, column=0, sticky="n")
        
        #Setting a button to delete a course
        self.goduser_manage_course_delete_button = Button(self.goduser_manage_course_frame, text="Delete course", command=self.goduser_manage_course_delete_option, padx=61.2, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_delete_button.grid(row=4, column=0, sticky="n")

    def goduser_manage_course_add_option(self):
        """ADD COURSE FRAME"""
        self.clear_screen()
        
        #Setting the frame
        self.goduser_manage_course_add_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_manage_course_add_option_frame.grid(row=0, column=0, sticky="nwse")
        self.goduser_manage_course_add_option_frame.columnconfigure((0,1), weight=1)
        self.goduser_manage_course_add_option_frame.rowconfigure((0,1,2,3,4,5,6), weight=0, uniform='a')
        
        #Back button
        self.goduser_options_manage_back = Button(self.goduser_manage_course_add_option_frame, text="<<", command=self.goduser_manage_course_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_manage_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Title
        self.goduser_manage_course_add_option_title = Label(self.goduser_manage_course_add_option_frame, text="Add a course", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_manage_course_add_option_title.grid(row=1, column=0, columnspan=2, sticky=" nwe")
        
        #Setting the labels with its entries
        self.goduser_manage_course_add_option_course_id_label = Label(self.goduser_manage_course_add_option_frame, text="Course id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #Course id
        self.goduser_manage_course_add_option_course_id_label.grid(row=2, column=0, sticky="ne", pady=10, padx=5)
        self.goduser_manage_course_add_option_course_id_entry = Entry(self.goduser_manage_course_add_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_add_option_course_id_entry.grid(row=2, column=1, sticky="nw", pady=10, padx=5)
        
        self.goduser_manage_course_add_option_course_name_label = Label(self.goduser_manage_course_add_option_frame, text="Course name:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #Course name
        self.goduser_manage_course_add_option_course_name_label.grid(row=3, column=0, sticky="ne", pady=10, padx=5)
        self.goduser_manage_course_add_option_course_name_entry = Entry(self.goduser_manage_course_add_option_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_add_option_course_name_entry.grid(row=3, column=1, sticky="nw", pady=10, padx=5)
        
        self.goduser_manage_course_add_option_instructor_label = Label(self.goduser_manage_course_add_option_frame, text="Instructor:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #Instructor
        self.goduser_manage_course_add_option_instructor_label.grid(row=4, column=0, sticky="ne", pady=10, padx=5)
        self.goduser_manage_course_add_option_instructor_entry = Entry(self.goduser_manage_course_add_option_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_add_option_instructor_entry.grid(row=4, column=1, sticky="nw", pady=10, padx=5)
        
        #Setting button to send information
        self.goduser_manage_course_add_option_send_course_button = Button(self.goduser_manage_course_add_option_frame, text="Add", command=self.goduser_manage_course_add_send, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_add_option_send_course_button.grid(row=5, column=0, columnspan=2,sticky="n")

    def goduser_manage_course_add_send(self):
        course_id = self.goduser_manage_course_add_option_course_id_entry.get()
        course_name = self.goduser_manage_course_add_option_course_name_entry.get()
        course_instructor = self.goduser_manage_course_add_option_instructor_entry.get()
        
        if course_id and course_name and course_instructor:
            result = add_course(course_id.upper(), course_name.strip().title(), course_instructor.strip().title())
            if result:
                self.goduser_manage_course_option()
            else:
                #Setting a fail label
                Label(self.goduser_manage_course_add_option_frame, text="Course already added", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=6, column=0, columnspan=2, sticky="we")
        else:
            #Setting a fail label
            Label(self.goduser_manage_course_add_option_frame, text="Complete all fields", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=6, column=0, columnspan=2, sticky="we")

    def goduser_manage_course_modify_option(self):
        """MODIFY COURSE FRAME"""
        self.clear_screen()
        
        # Setting the frame
        self.goduser_manage_course_modify_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_manage_course_modify_option_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_manage_course_modify_option_frame.columnconfigure((0,1,2), weight=1)
        self.goduser_manage_course_modify_option_frame.rowconfigure((0,1,2,3,4,5,6,7), weight=1)
        
        # Back button
        self.goduser_options_manage_back = Button(self.goduser_manage_course_modify_option_frame, text="<<", command=self.goduser_manage_course_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_manage_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        # Title
        self.goduser_manage_course_modify_option_title = Label(self.goduser_manage_course_modify_option_frame, text="Modify a course", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_manage_course_modify_option_title.grid(row=1, column=0, columnspan=3, sticky="nwe", pady=10)
        
        # Setting the courses available scrollable frame
        courses = get_courses()
        
        self.goduser_manage_course_modify_option_available_courses_label = Label(self.goduser_manage_course_modify_option_frame, text="Available course ID's", font=("Microsoft JhengHei UI", 18), background="#d8d8d8")
        self.goduser_manage_course_modify_option_available_courses_label.grid(row=2, column=0, sticky="nwe", pady=10)
        
        self.scrollable_course_ids_frame = ScrollableFrame(self.goduser_manage_course_modify_option_frame)
        for course, course_name in courses.items():
            Label(self.scrollable_course_ids_frame.interior, text=f"{course}: {course_name}", font=("Microsoft JhengHei UI", 14)).pack(fill=X, expand=True)
        self.scrollable_course_ids_frame.grid(row=3, column=0, sticky="nwe", pady=10)
        
        # Setting the search label, entry, and button for course id
        self.goduser_manage_course_modify_option_course_id_label = Label(self.goduser_manage_course_modify_option_frame, text="Course id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #Course id
        self.goduser_manage_course_modify_option_course_id_label.grid(row=2, column=1, sticky="ne", pady=10)
        self.goduser_manage_course_modify_option_course_id_entry = Entry(self.goduser_manage_course_modify_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_modify_option_course_id_entry.grid(row=2, column=2, sticky="nw", pady=10)
        
        self.goduser_manage_course_modify_option_course_id_send_button = Button(self.goduser_manage_course_modify_option_frame, text="Search", command=self.goduser_manage_course_modify_option_search_tool, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_modify_option_course_id_send_button.grid(row=3, column=1, columnspan=2, sticky="n", pady=10)

    def goduser_manage_course_modify_option_search_tool(self):
        course_id = self.goduser_manage_course_modify_option_course_id_entry.get().upper()
        
        if course_exists(course_id):
            self.goduser_manage_course_modify_option_course_id_send_button.grid_forget()
            
            # Handling the fail label if there exists one
            try:
                self.goduser_manage_course_modify_option_search_fail_label.grid_forget()
            except AttributeError:
                pass
            
            # Resizing the scrollable frame
            self.scrollable_course_ids_frame.grid_forget()
            self.scrollable_course_ids_frame.grid(row=3, column=0, rowspan=5, sticky="nwe", pady=10)
            
            # Setting the new course name and instructor labels and entries
            self.goduser_manage_course_modify_option_course_name_label = Label(self.goduser_manage_course_modify_option_frame, text="New course name:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
            self.goduser_manage_course_modify_option_course_name_label.grid(row=3, column=1, sticky="ne", pady=10)
            self.goduser_manage_course_modify_option_course_name_entry = Entry(self.goduser_manage_course_modify_option_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
            self.goduser_manage_course_modify_option_course_name_entry.grid(row=3, column=2, sticky="nw", pady=10)
            
            self.goduser_manage_course_modify_option_instructor_label = Label(self.goduser_manage_course_modify_option_frame, text="New instructor:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
            self.goduser_manage_course_modify_option_instructor_label.grid(row=4, column=1, sticky="ne", pady=10)
            self.goduser_manage_course_modify_option_instructor_entry = Entry(self.goduser_manage_course_modify_option_frame, width=30, borderwidth=5, font=("Microsoft JhengHei UI", 12))
            self.goduser_manage_course_modify_option_instructor_entry.grid(row=4, column=2, sticky="nw", pady=10)
            
            self.goduser_manage_course_modify_option_indication_label = Label(self.goduser_manage_course_modify_option_frame, text="Leave blank if a field is to not be changed", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
            self.goduser_manage_course_modify_option_indication_label.grid(row=5, column=1, columnspan=2, sticky="nwe", pady=10)
            
            self.goduser_manage_course_modify_option_send_button = Button(self.goduser_manage_course_modify_option_frame, text="Modify", command=self.goduser_manage_course_modify_option_search_tool_helper, font=("Microsoft JhengHei UI", 12))
            self.goduser_manage_course_modify_option_send_button.grid(row=6, column=1, columnspan=2, sticky="n", pady=10)
        else:
            # Setting a fail label
            Label(self.goduser_manage_course_modify_option_frame, text="Course does not exist", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=1, columnspan=2, sticky="nwe", pady=10)

    def goduser_manage_course_modify_option_search_tool_helper(self):
        course_id = self.goduser_manage_course_modify_option_course_id_entry.get()
        new_course_name = self.goduser_manage_course_modify_option_course_name_entry.get()
        new_instructor = self.goduser_manage_course_modify_option_instructor_entry.get()
        
        result = modify_course(course_id.upper(), new_course_name.title(), new_instructor.title())
        
        if result:
            self.clear_screen()
            self.goduser_manage_course_option()
        else:
            # Setting a fail label
            self.rows = 7
            Label(self.goduser_manage_course_modify_option_frame, text="Course modification was not possible", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=7, column=1, columnspan=2, sticky="we", pady=10)

    def goduser_manage_course_delete_option(self):
        """MODIFY COURSE FRAME"""
        self.clear_screen()
        
        #Setting the frame
        self.goduser_manage_course_delete_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_manage_course_delete_option_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_manage_course_delete_option_frame.columnconfigure((0,1,2), weight=1)
        self.goduser_manage_course_delete_option_frame.rowconfigure((0,1,2,3,4), weight=1)
        
        #Back button
        self.goduser_options_manage_back = Button(self.goduser_manage_course_delete_option_frame, text="<<", command=self.goduser_manage_course_option, font=("Microsoft JhengHei UI", 12))
        self.goduser_options_manage_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Title
        self.goduser_manage_course_delete_option_title = Label(self.goduser_manage_course_delete_option_frame, text="Delete a course", font=("Microsoft JhengHei UI", 24), background="#d8d8d8")
        self.goduser_manage_course_delete_option_title.grid(row=1, column=0, columnspan=3,sticky="nwe")
        
        #List of all courses
        courses = get_courses()
        
        self.goduser_manage_course_delete_option_available_courses_label = Label(self.goduser_manage_course_delete_option_frame, text="Available course ID's", font=("Microsoft JhengHei UI", 18), background="#d8d8d8")
        self.goduser_manage_course_delete_option_available_courses_label.grid(row=2, column=0, sticky="nwe", pady=10)
        
        self.scrollable_course_ids_frame = ScrollableFrame(self.goduser_manage_course_delete_option_frame)
        for course, course_name in courses.items():
            Label(self.scrollable_course_ids_frame.interior, text=f"{course}: {course_name}", font=("Microsoft JhengHei UI", 14)).pack(fill=X, expand=True)
        self.scrollable_course_ids_frame.grid(row=3, column=0, sticky="nwe", pady=10)
        
        #Setting the search label, entry and button for course id
        self.goduser_manage_course_delete_option_course_id_label = Label(self.goduser_manage_course_delete_option_frame, text="Course id:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)) #Course id
        self.goduser_manage_course_delete_option_course_id_label.grid(row=2, column=1, sticky="ne", padx=10, pady=10)
        self.goduser_manage_course_delete_option_course_id_entry = Entry(self.goduser_manage_course_delete_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_delete_option_course_id_entry.grid(row=2, column=2, sticky="nw", padx=10, pady=10)
        
        self.goduser_manage_course_delete_option_course_id_send_button = Button(self.goduser_manage_course_delete_option_frame, text="Delete", command=self.goduser_manage_course_delete_option_search_tool, font=("Microsoft JhengHei UI", 12))
        self.goduser_manage_course_delete_option_course_id_send_button.grid(row=3, column=1, columnspan=2, sticky="n")
    
    def goduser_manage_course_delete_option_search_tool(self):
        course_id = self.goduser_manage_course_delete_option_course_id_entry.get()
        search = course_exists(course_id.upper())
        
        if search:
            answer = messagebox.askyesno('Confirm deletion', f'Do you want to proceed with deletion of {course_id.upper()}?')
            if answer:
                result_of_deletion = delete_course(course_id.upper())
                if result_of_deletion:
                    self.clear_screen()
                    self.goduser_manage_course_option()
                else:
                    Label(self.goduser_manage_course_delete_option_frame, text="Course could not be deleted", fg="red",background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="we")
            else:
                pass
        else:
            Label(self.goduser_manage_course_delete_option_frame, text="Course does not exists", fg="red",background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="we")

    #GOD USER CHANGE ADMIN PASSWORD
    def goduser_change_admin_password_option(self):
        self.clear_screen()

        # Setting the frame
        self.goduser_change_admin_password_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_change_admin_password_option_frame.grid(row=0, column=0, sticky="nswe")
        self.goduser_change_admin_password_option_frame.columnconfigure((0,1), weight=1)
        self.goduser_change_admin_password_option_frame.rowconfigure((0,1,2,3,4,5,6), weight=0)

        # Back button
        self.goduser_change_admin_password_option_back = Button(self.goduser_change_admin_password_option_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_back.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Title
        self.goduser_change_admin_password_option_title = Label(self.goduser_change_admin_password_option_frame, text="Change admin password", font=('Microsoft JhengHei UI', 24) ,background="#d8d8d8")
        self.goduser_change_admin_password_option_title.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        #Label and entry for passwords
        self.goduser_change_admin_password_option_password = Label(self.goduser_change_admin_password_option_frame, text="Password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_password.grid(row=2, column=0, sticky="ne", pady=10)
        self.goduser_change_admin_password_option_password = Entry(self.goduser_change_admin_password_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, show='*', font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_password.grid(row=2, column=1, sticky="nw", pady=10)
        
        self.goduser_change_admin_password_option_new_password = Label(self.goduser_change_admin_password_option_frame, text="New password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_new_password.grid(row=3, column=0, sticky="ne", pady=10)
        self.goduser_change_admin_password_option_new_password = Entry(self.goduser_change_admin_password_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, show='*', font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_new_password.grid(row=3, column=1, sticky="nw", pady=10)
        
        self.goduser_change_admin_password_option_confirm_new_password = Label(self.goduser_change_admin_password_option_frame, text="Confirm new password:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_confirm_new_password.grid(row=4, column=0, sticky="ne", pady=10)
        self.goduser_change_admin_password_option_confirm_new_password = Entry(self.goduser_change_admin_password_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.svcmd, show='*', font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_confirm_new_password.grid(row=4, column=1, sticky="nw", pady=10)
        
        #Button to change admin password
        self.goduser_change_admin_password_option_send_button = Button(self.goduser_change_admin_password_option_frame, text="Change password", command=self.goduser_change_admin_password_option_send, font=("Microsoft JhengHei UI", 12))
        self.goduser_change_admin_password_option_send_button.grid(row=5, column=0, columnspan=2, sticky="n", padx=10, pady=10)
    
    def goduser_change_admin_password_option_send(self):
        password = self.goduser_change_admin_password_option_password.get()
        new_password = self.goduser_change_admin_password_option_new_password.get()
        confirm_new_password = self.goduser_change_admin_password_option_confirm_new_password.get()
        
        if password and new_password and confirm_new_password:
            if new_password == confirm_new_password:
                result = change_user_password('01010100', password, new_password)
                if result:
                    self.goduser_options()
                else:
                    Label(self.goduser_change_admin_password_option_frame, text="Password is not correct", background="#d8d8d8", fg="red", font=("Microsoft JhengHei UI", 12)).grid(row=6, column=0, columnspan=2, sticky="nwe")         
            else:
                Label(self.goduser_change_admin_password_option_frame, text="New password fields do not match", background="#d8d8d8", fg="red", font=("Microsoft JhengHei UI", 12)).grid(row=6, column=0, columnspan=2, sticky="nwe")
        else:
            Label(self.goduser_change_admin_password_option_frame, text="Complete all fields", background="#d8d8d8", fg="red", font=("Microsoft JhengHei UI", 12)).grid(row=6, column=0, columnspan=2, sticky="nwe")
    
    #GOD USER DELETE STUDENT FRAME
    def goduser_delete_user_option(self):
        self.clear_screen()
        
        #Setting the frame
        self.goduser_delete_user_option_frame = Frame(self.main_content_frame, background="#d8d8d8")
        self.goduser_delete_user_option_frame.grid(row=0, column=0, sticky="nwse")
        self.goduser_delete_user_option_frame.columnconfigure((0, 1), weight=1)
        self.goduser_delete_user_option_frame.rowconfigure((0,1,2,3,4), weight=0, uniform='a')
        
        #Back button
        self.goduser_delete_user_option_back_button = Button(self.goduser_delete_user_option_frame, text="<<", command=self.goduser_options, font=("Microsoft JhengHei UI", 12))
        self.goduser_delete_user_option_back_button.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        
        #Setting a welcome title
        self.goduser_delete_user_option_title_label = Label(self.goduser_delete_user_option_frame, text="Delete a student", background="#d8d8d8", font=("Microsoft JhengHei UI", 24))
        self.goduser_delete_user_option_title_label.grid(row=1, column=0, columnspan=2, sticky="nwe")
        
        #Setting label and entry for student id
        self.goduser_delete_user_option_student_id = Label(self.goduser_delete_user_option_frame, text="Student ID:", background="#d8d8d8", font=("Microsoft JhengHei UI", 12))
        self.goduser_delete_user_option_student_id.grid(row=2, column=0, sticky="ne", pady=20)
        self.goduser_delete_user_option_student_id_entry = Entry(self.goduser_delete_user_option_frame, width=30, borderwidth=5, validate='key', validatecommand=self.nvcmd, font=("Microsoft JhengHei UI", 12))
        self.goduser_delete_user_option_student_id_entry.grid(row=2, column=1, sticky="nw", pady=20)
        
        #Button to search student ID
        self.goduser_delete_user_option_send_button = Button(self.goduser_delete_user_option_frame, text="Search for student", command=self.goduser_delete_user_option_send, font=("Microsoft JhengHei UI", 12))
        self.goduser_delete_user_option_send_button.grid(row=3, column=0, columnspan=2, sticky="n", padx=10, pady=10)
    
    def goduser_delete_user_option_send(self):
        student_id = self.goduser_delete_user_option_student_id_entry.get()
        
        if student_id:
            if user_exists(student_id):
                answer = messagebox.askyesno('Confirm deletion', f"Do you want to proceed with deletion of student {student_id}? All its data will be deleted...")
                if answer:
                    delete_user(student_id)
                    self.goduser_options()
                else:
                    pass
            else:
                Label(self.goduser_delete_user_option_frame, text="Student does not exist", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="n", pady=10)
        else:
            Label(self.goduser_delete_user_option_frame, text="Complete the field", fg="red", background="#d8d8d8", font=("Microsoft JhengHei UI", 12)).grid(row=4, column=0, columnspan=2, sticky="n", pady=10)

if __name__ == "__main__":
    root = Tk()
    app = StudentGradebook(root, "images/logo.ico", "images/uptplogo.png")
    root.mainloop()