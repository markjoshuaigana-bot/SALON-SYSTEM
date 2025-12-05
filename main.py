import tkinter as tk
from salon_gui import LoginWindow
from salon_logic import Salon

if __name__ == "__main__":
    salon_instance = Salon()
    root = tk.Tk()
    LoginWindow(root, salon_instance)
    root.mainloop()