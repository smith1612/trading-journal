import customtkinter as ctk


class LoginView(ctk.CTkFrame):
    """
    GUI Frame for user login and registration.
    """

    def __init__(self, master, db_conn, show_main_app_callback):
        """
        Initializes the LoginView frame.
        Args:
            master: The parent widget (the main App instance).
            db_conn: The database connection object.
            show_main_app_callback: A function to call upon successful login.
        """
        super().__init__(master)
        self.db = db_conn
        self.show_main_app = show_main_app_callback

        # --- Configure Grid Layout ---
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # --- Main Container ---
        self.container = ctk.CTkFrame(self, width=350, height=400, corner_radius=15)
        self.container.grid(row=0, column=0)
        self.container.grid_propagate(False)  # Prevent resizing
        self.container.grid_rowconfigure(6, weight=1)  # Push content to top

        # --- Widgets ---
        self.header_label = ctk.CTkLabel(self.container, text="Trading Journal",
                                         font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.username_entry = ctk.CTkEntry(self.container, placeholder_text="Username")
        self.username_entry.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.password_entry = ctk.CTkEntry(self.container, placeholder_text="Password", show="*")
        self.password_entry.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

        # Bind Enter key to login
        self.password_entry.bind('<Return>', self.login_event)

        self.login_button = ctk.CTkButton(self.container, text="Login", command=self.login_event)
        self.login_button.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.register_button = ctk.CTkButton(self.container, text="Register", command=self.register_event,
                                             fg_color="transparent", border_width=1)
        self.register_button.grid(row=4, column=0, padx=20, pady=10, sticky="ew")

        self.message_label = ctk.CTkLabel(self.container, text="", text_color="red")
        self.message_label.grid(row=5, column=0, padx=20, pady=5)

    def login_event(self, event=None):
        """Handles the login button click event."""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.show_message("Please enter both username and password.", "red")
            return

        user_id = self.db.check_user(username, password)

        if user_id:
            self.show_message("Login successful!", "green")
            # Clear fields after successful login
            self.username_entry.delete(0, 'end')
            self.password_entry.delete(0, 'end')
            self.message_label.configure(text="")
            # Callback to the main app to switch views
            self.show_main_app(user_id)
        else:
            self.show_message("Invalid username or password.", "red")

    def register_event(self):
        """Handles the register button click event."""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.show_message("Please enter username and password to register.", "red")
            return

        if self.db.add_user(username, password):
            self.show_message("Registration successful! You can now log in.", "green")
        else:
            self.show_message("Username already exists.", "red")

    def show_message(self, message, color):
        """Displays a status message to the user."""
        self.message_label.configure(text=message, text_color=color)
