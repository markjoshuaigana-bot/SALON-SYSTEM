# =====================================================
# COMPACT LOGIN WINDOW (Blue & Gold Theme)
# =====================================================
import tkinter as tk
from tkinter import messagebox
from salon_gui import SalonGUI

class LoginWindow:
    def __init__(self, root, salon):
        BLUE = "#000080"
        GOLD = "#FFD700"
        LIGHT_BLUE = "#E6F0FF"
        DARK_BLUE = "#000050"
        
        self.root = root
        self.salon = salon
        root.title("Login - HAIR TODAY, DYE TOMORROW")

        # Set window size for ThinkPad X260
        self.root.geometry("500x400")
        self.root.configure(bg=LIGHT_BLUE)

        # Center the window
        self.root.eval('tk::PlaceWindow . center')

        # Main container
        main_frame = tk.Frame(root, bg=LIGHT_BLUE)
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Header
        header_frame = tk.Frame(main_frame, bg=BLUE, height=80)
        header_frame.pack(fill="x", pady=(0, 30))
        
        tk.Label(header_frame, text="HAIR TODAY, DYE TOMORROW", font=("Helvetica", 20, "bold"),
                 bg=BLUE, fg=GOLD).pack(pady=15)
        
        tk.Label(header_frame, text="Salon Management System", font=("Segoe UI", 12, "italic"),
                 bg=BLUE, fg="white").pack()

        # Login container
        login_container = tk.Frame(main_frame, bg="white", bd=2, relief="groove",
                                 highlightbackground=GOLD, highlightthickness=2)
        login_container.pack(pady=10, ipadx=15, ipady=15)

        tk.Label(login_container, text="🔐 Staff Login", font=("Segoe UI", 18, "bold"),
                 bg="white", fg=BLUE).pack(pady=15)

        # Form frame
        form_frame = tk.Frame(login_container, bg="white")
        form_frame.pack(padx=30, pady=15)

        # Email
        tk.Label(form_frame, text="📧 Email:", font=("Segoe UI", 11, "bold"),
                 bg="white", fg=DARK_BLUE).grid(row=0, column=0, sticky="w", pady=10)
        
        self.email_entry = tk.Entry(form_frame, width=25, font=("Segoe UI", 10),
                                  bg=LIGHT_BLUE, relief="solid", bd=1)
        self.email_entry.grid(row=0, column=1, padx=12, pady=10)
        self.email_entry.insert(0, "amielsalon@gmail.com")

        # Password
        tk.Label(form_frame, text="🔒 Password:", font=("Segoe UI", 11, "bold"),
                 bg="white", fg=DARK_BLUE).grid(row=1, column=0, sticky="w", pady=10)
        
        self.password_entry = tk.Entry(form_frame, width=25, font=("Segoe UI", 10), 
                                     show="•", bg=LIGHT_BLUE, relief="solid", bd=1)
        self.password_entry.grid(row=1, column=1, padx=12, pady=10)
        self.password_entry.insert(0, "salon2025")

        # Login button
        login_btn = tk.Button(login_container, text="🚪 Login", width=15, bg=BLUE, fg="white",
                              font=("Segoe UI", 12, "bold"), height=1,
                              command=self.login)
        login_btn.pack(pady=20)
        
        # Add hover effect
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg=DARK_BLUE, fg=GOLD))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg=BLUE, fg="white"))

        # Footer
        footer_frame = tk.Frame(main_frame, bg=LIGHT_BLUE)
        footer_frame.pack(side="bottom", pady=10)
        
        tk.Label(footer_frame, text="© 2025 HAIR TODAY, DYE TOMORROW Salon", 
                 font=("Segoe UI", 9), bg=LIGHT_BLUE, fg=BLUE).pack()

        # Bind Enter key for login
        root.bind("<Return>", lambda event: self.login())
        self.email_entry.bind("<Return>", lambda event: self.login())
        self.password_entry.bind("<Return>", lambda event: self.login())
        
        # Set focus to password field
        self.password_entry.focus_set()

    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if email == "amielsalon@gmail.com" and password == "salon2025":
            messagebox.showinfo("Success", "✅ Login Successful!")
            self.root.destroy()
            main = tk.Tk()
            SalonGUI(main, self.salon)
            main.mainloop()
        else:
            messagebox.showerror("Error", "❌ Invalid email or password.")