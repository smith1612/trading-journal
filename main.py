import customtkinter as ctk
from database import Database
from gui_login import LoginView
from gui_main_app import MainAppView


class App(ctk.CTk):


    def __init__(self, db_conn):
        super().__init__()
        self.db = db_conn
        self.current_user_id = None

        self.title("Trading Journal")
        self.geometry("1200x800")
        self.minsize(960, 720)

        self.is_main_app_initialized = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.login_view = LoginView(self, self.db, self.show_main_app)
    
        self.main_app_view = None

        self.show_login_view()

    def show_login_view(self):
        """
        Packs the login view into the main window, making it visible.
        If the main app view exists, it is hidden.
        """
        if self.main_app_view:
            self.main_app_view.grid_forget()
        self.login_view.grid(row=0, column=0, sticky="nsew")

    def show_main_app(self, user_id):
        """
        Switches from the login view to the main application view upon successful login.
        Args:
            user_id (int): The ID of the user who has just logged in.
        """
        self.current_user_id = user_id
        self.login_view.grid_forget()  

        # Initialize the main app view only once
        if not self.is_main_app_initialized:
            self.main_app_view = MainAppView(self, self.db, self.current_user_id, self.logout)
            self.is_main_app_initialized = True

        self.main_app_view.grid(row=0, column=0, sticky="nsew")
        self.main_app_view.initialize_dashboard()  # Refresh data on show

    def logout(self):
        """
        Logs the current user out and returns to the login screen.
        """
        self.current_user_id = None
        self.is_main_app_initialized = False
        self.main_app_view.destroy()  # Destroy the view to re-create on next login
        self.main_app_view = None
        self.show_login_view()


# --- Application Entry Point ---
if __name__ == "__main__":
    ctk.set_appearance_mode("dark")  # Modes: "System" (default), "Dark", "Light"
    ctk.set_default_color_theme("blue")  # Themes: "blue", "green", "dark-blue"

    db_connection = Database('trading_journal.db')
    app = App(db_connection)
    app.mainloop()

