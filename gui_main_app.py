import customtkinter as ctk
import calendar
from datetime import datetime
from tkinter import simpledialog
from gui_trade_window import TradeWindow
from gui_knowledge_base import KnowledgeBaseWindow


class MainAppView(ctk.CTkFrame):
    """
    The main application view shown after a user logs in.
    """

    def __init__(self, master, db_conn, user_id, logout_callback):
        super().__init__(master)
        self.master = master
        self.db = db_conn
        self.user_id = user_id
        self.logout_callback = logout_callback

        self.current_date = datetime.now()

        # --- Configure Main Grid Layout ---
        self.grid_columnconfigure(0, weight=1, minsize=200)  # Left Pane
        self.grid_columnconfigure(1, weight=5)  # Right Pane (Calendar)
        self.grid_rowconfigure(0, weight=0)  # Top Pane (Dashboard)
        self.grid_rowconfigure(1, weight=1)  # Main Content

        # --- Create Widgets ---
        self.create_dashboard_frame()
        self.create_left_pane()
        self.create_calendar_frame()

    def initialize_dashboard(self):
        """
        Initializes or refreshes all data displayed in the main view.
        Checks for capital and prompts if not set.
        """
        self.check_initial_capital()
        self.update_dashboard_stats()
        self.populate_calendar()

    def check_initial_capital(self):
        """
        Checks if the user has set their initial capital. If not, it prompts them to do so.
        """
        capital = self.db.get_capital(self.user_id)
        if capital is None:
            # simpledialog is part of tkinter, not customtkinter, but it's the easiest for this
            amount = simpledialog.askfloat("Initial Capital", "Please enter your starting capital:", parent=self)
            if amount is not None and amount > 0:
                self.db.set_capital(self.user_id, amount)
            else:
                # If they cancel or enter invalid amount, set a default
                self.db.set_capital(self.user_id, 0.0)

    # --- Widget Creation Methods ---

    def create_dashboard_frame(self):
        """Creates the top frame for displaying summary statistics."""
        self.dashboard_frame = ctk.CTkFrame(self, height=80, corner_radius=0)
        self.dashboard_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0, pady=0)
        self.dashboard_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.capital_label = ctk.CTkLabel(self.dashboard_frame, text="Capital: --", font=ctk.CTkFont(size=16))
        self.capital_label.grid(row=0, column=0, padx=20, pady=20)

        self.total_pl_label = ctk.CTkLabel(self.dashboard_frame, text="Total P/L: --", font=ctk.CTkFont(size=16))
        self.total_pl_label.grid(row=0, column=1, padx=20, pady=20)

        self.daily_win_ratio_label = ctk.CTkLabel(self.dashboard_frame, text="Daily Win %: --",
                                                  font=ctk.CTkFont(size=16))
        self.daily_win_ratio_label.grid(row=0, column=2, padx=20, pady=20)

        self.total_win_ratio_label = ctk.CTkLabel(self.dashboard_frame, text="Total Win %: --",
                                                  font=ctk.CTkFont(size=16))
        self.total_win_ratio_label.grid(row=0, column=3, padx=20, pady=20)

    def create_left_pane(self):
        """Creates the left pane with action buttons."""
        self.left_pane = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.left_pane.grid(row=1, column=0, sticky="nsw", padx=0, pady=0)
        self.left_pane.grid_rowconfigure(5, weight=1)  # Push logout button to the bottom

        self.record_trade_btn = ctk.CTkButton(self.left_pane, text="Record Trade",
                                              command=self.open_record_trade_window)
        self.record_trade_btn.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

        self.edit_trades_btn = ctk.CTkButton(self.left_pane, text="View/Edit Trades",
                                             command=self.open_edit_trades_window)
        self.edit_trades_btn.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

        self.knowledge_btn = ctk.CTkButton(self.left_pane, text="Knowledge Base", command=self.open_knowledge_base)
        self.knowledge_btn.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")

        self.edit_capital_btn = ctk.CTkButton(self.left_pane, text="Edit Capital", command=self.edit_capital)
        self.edit_capital_btn.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="ew")

        self.logout_btn = ctk.CTkButton(self.left_pane, text="Logout", command=self.logout_callback,
                                        fg_color="transparent", border_width=1)
        self.logout_btn.grid(row=5, column=0, padx=20, pady=20, sticky="sew")

    def create_calendar_frame(self):
        """Creates the main frame for the calendar view."""
        self.calendar_container = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.calendar_container.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        self.calendar_container.grid_rowconfigure(1, weight=1)
        self.calendar_container.grid_columnconfigure(0, weight=1)

        # --- Calendar Header (Month/Year and Navigation) ---
        self.calendar_header = ctk.CTkFrame(self.calendar_container, fg_color="transparent")
        self.calendar_header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.calendar_header.grid_columnconfigure(1, weight=1)

        self.prev_month_btn = ctk.CTkButton(self.calendar_header, text="<", width=30, command=self.prev_month)
        self.prev_month_btn.grid(row=0, column=0, padx=5)

        self.month_year_label = ctk.CTkLabel(self.calendar_header, text="", font=ctk.CTkFont(size=20, weight="bold"))
        self.month_year_label.grid(row=0, column=1)

        self.next_month_btn = ctk.CTkButton(self.calendar_header, text=">", width=30, command=self.next_month)
        self.next_month_btn.grid(row=0, column=2, padx=5)

        # --- Frame for the calendar grid ---
        self.calendar_grid_frame = ctk.CTkFrame(self.calendar_container)
        self.calendar_grid_frame.grid(row=1, column=0, sticky="nsew")

    # --- Data Update Methods ---

    def update_dashboard_stats(self):
        """Fetches latest data from DB and updates the dashboard labels."""
        # Update Capital
        capital = self.db.get_capital(self.user_id)
        self.capital_label.configure(text=f"Capital: ₹{capital:,.2f}" if capital is not None else "Capital: --")

        # Get all trades
        all_trades = self.db.get_all_trades(self.user_id)
        if not all_trades:
            self.total_pl_label.configure(text="Total P/L: ₹0.00", text_color="white")
            self.daily_win_ratio_label.configure(text="Daily Win %: --")
            self.total_win_ratio_label.configure(text="Total Win %: --")
            return

        # Calculate Total P/L
        total_pl = sum(trade[10] for trade in all_trades)
        pl_color = "lightgreen" if total_pl >= 0 else "#FF5733"
        self.total_pl_label.configure(text=f"Total P/L: ₹{total_pl:,.2f}", text_color=pl_color)

        # Calculate Total Win Ratio
        total_trades = len(all_trades)
        winning_trades = sum(1 for trade in all_trades if trade[10] > 0)
        total_win_ratio = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        self.total_win_ratio_label.configure(text=f"Total Win %: {total_win_ratio:.2f}%")

        # Calculate Daily Win Ratio (for today)
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_trades = [t for t in all_trades if t[2] == today_str]

        if today_trades:
            winning_today = sum(1 for t in today_trades if t[10] > 0)
            daily_win_ratio = (winning_today / len(today_trades) * 100)
            self.daily_win_ratio_label.configure(text=f"Daily Win %: {daily_win_ratio:.2f}%")
        else:
            self.daily_win_ratio_label.configure(text="Daily Win %: --")

    def populate_calendar(self):
        """Clears and redraws the calendar grid for the current month."""
        # Clear existing calendar widgets
        for widget in self.calendar_grid_frame.winfo_children():
            widget.destroy()

        # Update month/year label
        self.month_year_label.configure(text=self.current_date.strftime("%B %Y"))

        # Get monthly P/L data
        year, month = self.current_date.year, self.current_date.month
        monthly_data = self.db.get_trades_for_month(self.user_id, year, month)
        daily_pnl = {item[0]: item[1] for item in monthly_data}

        # Configure grid weights for dynamic resizing
        for i in range(7):  # 7 days
            self.calendar_grid_frame.grid_columnconfigure(i, weight=1)
        for i in range(7):  # Max 6 weeks + header
            self.calendar_grid_frame.grid_rowconfigure(i, weight=1)

        # Create day headers
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for i, day in enumerate(days):
            header = ctk.CTkLabel(self.calendar_grid_frame, text=day, font=ctk.CTkFont(weight="bold"))
            header.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)

        # Get calendar for the month
        month_calendar = calendar.monthcalendar(year, month)

        # Create day cells
        for week_num, week in enumerate(month_calendar, start=1):
            for day_num, day in enumerate(week):
                if day == 0:
                    continue  # Skip days not in the current month

                day_frame = ctk.CTkFrame(self.calendar_grid_frame, border_width=1)
                day_frame.grid(row=week_num, column=day_num, sticky="nsew", padx=1, pady=1)
                day_frame.grid_rowconfigure(1, weight=1)
                day_frame.grid_columnconfigure(0, weight=1)

                date_label = ctk.CTkLabel(day_frame, text=str(day))
                date_label.grid(row=0, column=0, sticky="ne", padx=5, pady=2)

                # Check for P/L on this date
                date_str = f"{year}-{month:02d}-{day:02d}"
                if date_str in daily_pnl:
                    pnl = daily_pnl[date_str]
                    pnl_color = "lightgreen" if pnl >= 0 else "#FF5733"
                    pnl_label = ctk.CTkLabel(day_frame, text=f"₹{pnl:,.0f}", text_color=pnl_color,
                                             font=ctk.CTkFont(weight="bold"))
                    pnl_label.grid(row=1, column=0, sticky="s", padx=5, pady=5)

    # --- Event Handlers ---

    def prev_month(self):
        """Navigate to the previous month in the calendar."""
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        self.populate_calendar()

    def next_month(self):
        """Navigate to the next month in the calendar."""
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        self.populate_calendar()

    def edit_capital(self):
        """Opens a dialog to edit the user's total capital."""
        current_capital = self.db.get_capital(self.user_id) or 0.0
        new_capital = simpledialog.askfloat("Edit Capital", "Enter new total capital:",
                                            initialvalue=current_capital, parent=self)
        if new_capital is not None:
            self.db.set_capital(self.user_id, new_capital)
            self.update_dashboard_stats()

    def open_record_trade_window(self):
        """Opens a window to add a new trade. `trade_id=None` for new trades."""
        if hasattr(self, 'trade_window') and self.trade_window.winfo_exists():
            self.trade_window.focus()
            return
        self.trade_window = TradeWindow(self, self.db, self.user_id, trade_id=None, callback=self.initialize_dashboard)

    def open_edit_trades_window(self):
        """Opens a window to view and edit all trades."""
        # For simplicity, we reuse the TradeWindow but with a list view.
        # A more complex app might have a dedicated "view all trades" window.
        if hasattr(self, 'trade_window') and self.trade_window.winfo_exists():
            self.trade_window.focus()
            return
        self.trade_window = TradeWindow(self, self.db, self.user_id, trade_id=None, view_all=True,
                                        callback=self.initialize_dashboard)

    def open_knowledge_base(self):
        """Opens the knowledge base window."""
        if hasattr(self, 'kb_window') and self.kb_window.winfo_exists():
            self.kb_window.focus()
            return
        self.kb_window = KnowledgeBaseWindow(self, self.db, self.user_id)
