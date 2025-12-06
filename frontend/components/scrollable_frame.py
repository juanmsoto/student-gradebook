"""
Componente de frame con scroll
"""
from tkinter import Frame, Scrollbar, Canvas

class ScrollableFrame(Frame):
    """Frame con scroll vertical"""
    def __init__(self, parent, *args, **kwargs):
        Frame.__init__(self, parent, *args, **kwargs)
        
        # Crear scrollbar y canvas
        vscrollbar = Scrollbar(self, orient='vertical')
        vscrollbar.pack(fill='y', side='right', expand=False)
        
        self.canvas = Canvas(self, bd=0, highlightthickness=0, 
                           width=200, height=300, yscrollcommand=vscrollbar.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        
        vscrollbar.config(command=self.canvas.yview)
        
        # Crear frame interior
        self.interior = Frame(self.canvas)
        self.interior.bind('<Configure>', self._configure_interior)
        self.canvas.bind('<Configure>', self._configure_canvas)
        self.interior_id = self.canvas.create_window(0, 0, window=self.interior, anchor='nw')

    def _configure_interior(self, event):
        """Actualiza el scrollbar cuando cambia el tamaño del frame interior"""
        size = (self.interior.winfo_reqwidth(), self.interior.winfo_reqheight())
        self.canvas.config(scrollregion=(0, 0, size[0], size[1]))
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            self.canvas.config(width=self.interior.winfo_reqwidth())

    def _configure_canvas(self, event):
        """Actualiza el ancho del frame interior cuando cambia el canvas"""
        if self.interior.winfo_reqwidth() != self.canvas.winfo_width():
            self.canvas.itemconfigure(self.interior_id, width=self.canvas.winfo_width())

