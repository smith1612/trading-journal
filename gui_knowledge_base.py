import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import os
import shutil


class KnowledgeBaseWindow(ctk.CTkToplevel):
    """
    A Toplevel window for the knowledge base (notepad with image support).
    """

    def __init__(self, master, db_conn, user_id):
        super().__init__(master)
        self.db = db_conn
        self.user_id = user_id
        self.current_note_id = None
        self.current_image_path = None
        self.image_display_label = None  # To hold the image widget

        self.title("Knowledge Base")
        self.geometry("1000x700")
        self.grab_set()

        # Create a directory for storing images if it doesn't exist
        self.image_storage_dir = f"user_{self.user_id}_images"
        os.makedirs(self.image_storage_dir, exist_ok=True)

        # --- Main Layout ---
        self.grid_columnconfigure(0, weight=1, minsize=200)  # List of notes
        self.grid_columnconfigure(1, weight=4)  # Note content
        self.grid_rowconfigure(0, weight=1)

        # --- Left Pane (Note List) ---
        self.left_pane = ctk.CTkFrame(self, corner_radius=0)
        self.left_pane.grid(row=0, column=0, sticky="nsew")
        self.left_pane.grid_rowconfigure(1, weight=1)

        ctk.CTkButton(self.left_pane, text="New Note", command=self.new_note).grid(row=0, column=0, padx=10, pady=10,
                                                                                   sticky="ew")

        self.note_list_frame = ctk.CTkScrollableFrame(self.left_pane, label_text="Notes")
        self.note_list_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.note_buttons = {}  # Dictionary to store note buttons

        # --- Right Pane (Note Editor) ---
        self.right_pane = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.right_pane.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.right_pane.grid_rowconfigure(3, weight=1)  # Make image/text area expand
        self.right_pane.grid_columnconfigure(0, weight=1)

        # Title entry
        self.title_entry = ctk.CTkEntry(self.right_pane, placeholder_text="Note Title")
        self.title_entry.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        # Action buttons
        self.button_frame = ctk.CTkFrame(self.right_pane, fg_color="transparent")
        self.button_frame.grid(row=1, column=0, columnspan=2, sticky="ew")

        ctk.CTkButton(self.button_frame, text="Save Note", command=self.save_note).pack(side="left", padx=5, pady=5)
        ctk.CTkButton(self.button_frame, text="Upload Image", command=self.upload_image).pack(side="left", padx=5,
                                                                                              pady=5)
        ctk.CTkButton(self.button_frame, text="Delete Note", command=self.delete_note, fg_color="#c0392b",
                      hover_color="#e74c3c").pack(side="left", padx=5, pady=5)

        # Content Textbox
        self.content_textbox = ctk.CTkTextbox(self.right_pane, wrap="word")
        self.content_textbox.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

        # Image Display Frame
        self.image_frame = ctk.CTkFrame(self.right_pane)
        self.image_frame.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

        # --- Initial Population ---
        self.populate_note_list()
        self.new_note()  # Start with a blank note form

    def populate_note_list(self):
        """Fetches notes from DB and displays them in the left pane."""
        for widget in self.note_list_frame.winfo_children():
            widget.destroy()
        self.note_buttons.clear()

        notes = self.db.get_notes(self.user_id)
        for note_id, title in notes:
            btn = ctk.CTkButton(
                self.note_list_frame,
                text=title,
                fg_color="transparent",
                anchor="w",
                command=lambda n_id=note_id: self.load_note(n_id)
            )
            btn.pack(fill="x", pady=2)
            self.note_buttons[note_id] = btn

    def new_note(self):
        """Clears the form to create a new note."""
        self.current_note_id = None
        self.current_image_path = None
        self.title_entry.delete(0, 'end')
        self.content_textbox.delete("1.0", 'end')
        self.clear_image_display()
        self.title_entry.focus()

        # Deselect all buttons
        for btn in self.note_buttons.values():
            btn.configure(fg_color="transparent")

    def load_note(self, note_id):
        """Loads a selected note's content into the editor."""
        self.new_note()  # Clear form first
        self.current_note_id = note_id

        note_details = self.db.get_note_details(note_id)
        if note_details:
            title, content, image_path = note_details
            self.title_entry.insert(0, title)
            self.content_textbox.insert("1.0", content if content else "")
            self.current_image_path = image_path
            self.display_image(image_path)

            # Highlight selected button
            if note_id in self.note_buttons:
                self.note_buttons[note_id].configure(fg_color=("#3a7ebf", "#1f538d"))

    def save_note(self):
        """Saves the current note (new or existing) to the database."""
        title = self.title_entry.get()
        content = self.content_textbox.get("1.0", 'end-1c')  # Get all text minus trailing newline
        if not title:
            messagebox.showerror("Error", "Title cannot be empty.", parent=self)
            return

        if self.current_note_id:
            # Update existing note
            self.db.update_note(self.current_note_id, title, content, self.current_image_path)
        else:
            # Create new note
            self.current_note_id = self.db.add_note(self.user_id, title, content, self.current_image_path)

        self.populate_note_list()
        self.load_note(self.current_note_id)  # Reload to highlight it
        messagebox.showinfo("Success", "Note saved!", parent=self)

    def delete_note(self):
        """Deletes the currently loaded note."""
        if not self.current_note_id:
            messagebox.showwarning("Warning", "No note selected to delete.", parent=self)
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this note?", parent=self):
            self.db.delete_note(self.current_note_id)
            self.populate_note_list()
            self.new_note()

    def upload_image(self):
        """Opens a file dialog to select and copy an image."""
        filepath = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=(("PNG files", "*.png"), ("JPG files", "*.jpg;*.jpeg"), ("All files", "*.*")),
            parent=self
        )
        if not filepath:
            return

        # Copy the file to the user's image directory to ensure it's not lost
        filename = os.path.basename(filepath)
        destination_path = os.path.join(self.image_storage_dir, filename)
        shutil.copy(filepath, destination_path)

        self.current_image_path = destination_path
        self.display_image(self.current_image_path)

    def clear_image_display(self):
        """Removes the image from the display."""
        if self.image_display_label:
            self.image_display_label.destroy()
            self.image_display_label = None

    def display_image(self, image_path):
        """Displays an image in the image_frame."""
        self.clear_image_display()
        if image_path and os.path.exists(image_path):
            try:
                # Open image and resize it to fit the frame
                pil_image = Image.open(image_path)
                pil_image.thumbnail((400, 300))  # Resize while maintaining aspect ratio

                ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=pil_image.size)
                self.image_display_label = ctk.CTkLabel(self.image_frame, image=ctk_image, text="")
                self.image_display_label.pack(pady=10)
            except Exception as e:
                print(f"Error loading image: {e}")
                self.image_display_label = ctk.CTkLabel(self.image_frame, text="Error loading image")
                self.image_display_label.pack(pady=10)
