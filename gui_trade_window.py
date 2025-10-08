import customtkinter as ctk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from calculations import calculate_trade
from datetime import datetime


class TradeWindow(ctk.CTkToplevel):
    """
    A Toplevel window for adding, viewing, and editing trades.
    """

    def __init__(self, master, db_conn, user_id, trade_id=None, view_all=False, callback=None):
        super().__init__(master)
        self.master = master
        self.db = db_conn
        self.user_id = user_id
        self.trade_id = trade_id
        self.view_all = view_all
        self.callback = callback  # Callback function to refresh main GUI

        self.title("Trade Management")
        self.geometry("900x600")
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.grab_set()  # Make window modal

        if self.view_all:
            self.create_view_all_widgets()
            self.populate_trade_table()
        else:
            self.create_trade_form_widgets()
            if self.trade_id:
                self.load_trade_data()

    def on_close(self):
        """Handle window close event and run callback if it exists."""
        if self.callback:
            self.callback()
        self.destroy()

    # --- WIDGET CREATION for View/Edit All Trades ---

    def create_view_all_widgets(self):
        """Creates widgets for the trade list view."""
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

        # --- Treeview for displaying trades ---
        style = ttk.Style()
        style.theme_use("default")
        # Configure Treeview colors to match customtkinter theme
        style.configure("Treeview", background="#2a2d2e", foreground="white", fieldbackground="#2a2d2e", borderwidth=0)
        style.map('Treeview', background=[('selected', '#245f92')])
        style.configure("Treeview.Heading", background="#565b5e", foreground="white", relief="flat")
        style.map("Treeview.Heading", background=[('active', '#3484B0')])

        self.tree = ttk.Treeview(self.main_frame, columns=(
            "ID", "Date", "Type", "Symbol", "Buy", "Sell", "Qty", "P/L"
        ), show='headings')

        self.tree.heading("ID", text="ID")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Symbol", text="Symbol")
        self.tree.heading("Buy", text="Buy Price")
        self.tree.heading("Sell", text="Sell Price")
        self.tree.heading("Qty", text="Quantity")
        self.tree.heading("P/L", text="Net P/L")

        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Qty", width=60, anchor="center")
        self.tree.column("P/L", width=100, anchor="e")

        self.tree.grid(row=0, column=0, columnspan=2, sticky="nsew")

        # --- Scrollbar ---
        scrollbar = ctk.CTkScrollbar(self.main_frame, command=self.tree.yview)
        scrollbar.grid(row=0, column=2, sticky='ns')
        self.tree.configure(yscrollcommand=scrollbar.set)

        # --- Action Buttons ---
        self.button_frame = ctk.CTkFrame(self)
        self.button_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.add_btn = ctk.CTkButton(self.button_frame, text="Add New Trade", command=self.open_add_trade_form)
        self.add_btn.pack(side="left", padx=10, pady=5)

        self.edit_btn = ctk.CTkButton(self.button_frame, text="Edit Selected", command=self.edit_selected_trade)
        self.edit_btn.pack(side="left", padx=10, pady=5)

        self.delete_btn = ctk.CTkButton(self.button_frame, text="Delete Selected", command=self.delete_selected_trade,
                                        fg_color="#c0392b", hover_color="#e74c3c")
        self.delete_btn.pack(side="left", padx=10, pady=5)

    def populate_trade_table(self):
        """Fetches all trades from the DB and inserts them into the table."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        trades = self.db.get_all_trades(self.user_id)
        for trade in trades:
            # trade format: (trade_id, user_id, trade_date, trade_type, symbol, buy_price, sell_price, quantity, brokerage, other_charges, net_pl)
            trade_id = trade[0]
            display_data = (
                trade_id, trade[2], trade[3], trade[4],
                f"{trade[5]:.2f}", f"{trade[6]:.2f}", trade[7], f"₹{trade[10]:,.2f}"
            )
            self.tree.insert("", "end", values=display_data)

    # --- WIDGET CREATION for Trade Entry Form ---

    def create_trade_form_widgets(self):
        """Creates widgets for the trade entry/edit form."""
        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.pack(fill="both", expand=True, padx=20, pady=20)
        self.form_frame.grid_columnconfigure(1, weight=1)

        # --- Labels and Entries ---
        ctk.CTkLabel(self.form_frame, text="Date:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.date_entry = DateEntry(self.form_frame, date_pattern='y-mm-dd', background='#565b5e', foreground='white',
                                    borderwidth=2)
        self.date_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Trade Type:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.type_menu = ctk.CTkOptionMenu(self.form_frame, values=["Equity", "Options", "Futures", "Intraday"])
        self.type_menu.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Symbol:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.symbol_entry = ctk.CTkEntry(self.form_frame)
        self.symbol_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Buy Price:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.buy_price_entry = ctk.CTkEntry(self.form_frame)
        self.buy_price_entry.grid(row=3, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Sell Price:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.sell_price_entry = ctk.CTkEntry(self.form_frame)
        self.sell_price_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Quantity:").grid(row=5, column=0, padx=10, pady=10, sticky="w")
        self.quantity_entry = ctk.CTkEntry(self.form_frame)
        self.quantity_entry.grid(row=5, column=1, padx=10, pady=10, sticky="ew")

        # --- Save Button ---
        self.save_button = ctk.CTkButton(self.form_frame, text="Save Trade", command=self.save_trade)
        self.save_button.grid(row=6, column=0, columnspan=2, padx=10, pady=20)

    # --- DATA HANDLING ---

    def load_trade_data(self):
        """Loads data for an existing trade into the form for editing."""
        # This requires a new DB method: get_trade_by_id
        # For now, this is a placeholder. Editing is handled via the list view.
        self.title(f"Edit Trade ID: {self.trade_id}")
        # In a real scenario:
        # trade = self.db.get_trade_by_id(self.trade_id)
        # self.date_entry.set_date(...) etc.

    def save_trade(self):
        """Validates form data and saves the trade to the database."""
        try:
            trade_data = {
                'user_id': self.user_id,
                'trade_date': self.date_entry.get_date().strftime("%Y-%m-%d"),
                'trade_type': self.type_menu.get(),
                'symbol': self.symbol_entry.get(),
                'buy_price': float(self.buy_price_entry.get()),
                'sell_price': float(self.sell_price_entry.get()),
                'quantity': int(self.quantity_entry.get())
            }

            if not all([trade_data['symbol'], trade_data['buy_price'] > 0, trade_data['sell_price'] > 0,
                        trade_data['quantity'] > 0]):
                messagebox.showerror("Error", "Please fill all fields with valid data.", parent=self)
                return

        except (ValueError, TypeError):
            messagebox.showerror("Error", "Invalid input. Please check prices and quantity.", parent=self)
            return

        # Calculate P/L and charges
        calculations = calculate_trade(trade_data)
        trade_data.update(calculations)

        # Save to DB (Update or Add)
        if self.trade_id:
            # Update existing trade
            if self.db.update_trade(self.trade_id, trade_data):
                messagebox.showinfo("Success", "Trade updated successfully!", parent=self)
                self.on_close()
            else:
                messagebox.showerror("Error", "Failed to update trade.", parent=self)
        else:
            # Add new trade
            if self.db.add_trade(trade_data):
                messagebox.showinfo("Success", "Trade added successfully!", parent=self)
                self.on_close()
            else:
                messagebox.showerror("Error", "Failed to add trade.", parent=self)

    # --- Event Handlers for List View ---

    def open_add_trade_form(self):
        """Opens a new modal form for adding a trade."""
        # This is a bit recursive, but it works for this design.
        # A better design might have a separate form class.
        add_window = TradeWindow(self, self.db, self.user_id, callback=self.populate_trade_table)

    def edit_selected_trade(self):
        """Opens the add/edit form populated with the selected trade's data."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a trade to edit.", parent=self)
            return

        item_values = self.tree.item(selected_item)['values']
        trade_id = item_values[0]

        # This is a limitation of the current design. We're re-opening the window.
        messagebox.showinfo("Not Implemented",
                            "This would open an edit form for the selected trade. For now, please delete and re-add.",
                            parent=self)

    def delete_selected_trade(self):
        """Deletes the selected trade from the database."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a trade to delete.", parent=self)
            return

        item_values = self.tree.item(selected_item)['values']
        trade_id = item_values[0]

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete trade ID {trade_id}?", parent=self):
            if self.db.delete_trade(trade_id):
                messagebox.showinfo("Success", "Trade deleted successfully.", parent=self)
                self.populate_trade_table()  # Refresh the list
            else:
                messagebox.showerror("Error", "Failed to delete trade.", parent=self)
