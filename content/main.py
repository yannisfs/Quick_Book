import customtkinter as ctk
import threading
import os
from tkinter import filedialog, messagebox
import dotenv # Import dotenv to programmatically update .env file

# Import your existing classes
from gemini_client import GeminiAPIClient
from quick_book_creator import Quick_Book_Creator
from pdf_creator import PDFGenerator
from term_tree_gen import TermTreeVisualizer

class QuickBookGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Quick Book & Term Tree Generator")
        self.geometry("800x600")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar Frame ---
        self.sidebar_frame = ctk.CTkFrame(self, width=180, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="QuickBook AI", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=20)

        # Burger Menu Button for Settings
        self.settings_button = ctk.CTkButton(self.sidebar_frame, text="☰ Settings",
                                             command=self.open_settings_window,
                                             font=ctk.CTkFont(size=14))
        self.settings_button.grid(row=1, column=0, padx=20, pady=10, sticky="ew")


        # Theme selection
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance Mode:")
        self.appearance_mode_label.grid(row=5, column=0, padx=20, pady=(10, 0), sticky="s")
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["System", "Light", "Dark"],
                                                               command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=6, column=0, padx=20, pady=(10, 20), sticky="s")

        # --- Main Content Frame ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=0)
        self.main_frame.grid(row=0, column=1, rowspan=4, sticky="nsew", padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(7, weight=1)

        # Input fields
        self.topic_label = ctk.CTkLabel(self.main_frame, text="Main Topic:")
        self.topic_label.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="w")
        self.topic_entry = ctk.CTkEntry(self.main_frame, placeholder_text="e.g., Artificial Intelligence")
        self.topic_entry.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")

        self.depth_label = ctk.CTkLabel(self.main_frame, text="Pillar Generation Depth:")
        self.depth_label.grid(row=2, column=0, padx=10, pady=(10, 0), sticky="w")
        self.depth_slider = ctk.CTkSlider(self.main_frame, from_=1, to=3, number_of_steps=2, command=self.update_depth_label)
        self.depth_slider.set(2)
        self.depth_slider.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.depth_value_label = ctk.CTkLabel(self.main_frame, text=f"Depth: {int(self.depth_slider.get())}")
        self.depth_value_label.grid(row=4, column=0, padx=10, pady=(0, 10), sticky="w")

        self.max_topics_label = ctk.CTkLabel(self.main_frame, text="Max Topics for Book:")
        self.max_topics_label.grid(row=5, column=0, padx=10, pady=(10, 0), sticky="w")
        self.max_topics_entry = ctk.CTkEntry(self.main_frame, placeholder_text="e.g., 10 (min 1)")
        self.max_topics_entry.grid(row=6, column=0, padx=10, pady=(0, 10), sticky="ew")
        self.max_topics_entry.insert(0, "10")

        # Buttons
        self.button_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.button_frame.grid(row=7, column=0, padx=10, pady=10, sticky="ew")
        self.button_frame.grid_columnconfigure((0, 1), weight=1)

        self.generate_pdf_button = ctk.CTkButton(self.button_frame, text="Generate PDF", command=self.generate_pdf_action)
        self.generate_pdf_button.grid(row=0, column=0, padx=(0, 5), pady=5, sticky="ew")

        self.generate_tree_button = ctk.CTkButton(self.button_frame, text="Generate Term Tree", command=self.generate_tree_action)
        self.generate_tree_button.grid(row=0, column=1, padx=(5, 0), pady=5, sticky="ew")

        # Status output
        self.status_label = ctk.CTkLabel(self.main_frame, text="Status: Ready", wraplength=700, justify="left", fg_color="transparent")
        self.status_label.grid(row=8, column=0, padx=10, pady=(10, 0), sticky="nsew")
        
        # Initialize backend clients - these will be re-initialized after API key changes
        self.gemini_client = None
        self.qb_creator = None
        self.pdf_gen = None
        self.term_visualizer = None
        self._initialize_backend_clients() # Initial client setup

    def _initialize_backend_clients(self):
        # Re-initialize all clients that depend on the API key
        self.gemini_client = GeminiAPIClient()
        self.qb_creator = Quick_Book_Creator()
        self.pdf_gen = PDFGenerator(self.gemini_client)
        self.term_visualizer = TermTreeVisualizer() # This class creates its own qb_creator internally

        self.check_api_status()

    def check_api_status(self):
        if not self.gemini_client.is_ready():
            self.update_status(f"Error: API client not ready. {self.gemini_client.get_error_message()}", "red")
            self.generate_pdf_button.configure(state="disabled")
            self.generate_tree_button.configure(state="disabled")
        else:
            self.update_status("Status: Gemini API client ready.", "green")
            self.generate_pdf_button.configure(state="normal")
            self.generate_tree_button.configure(state="normal")


    def open_settings_window(self):
        if hasattr(self, "settings_window") and self.settings_window.winfo_exists():
            self.settings_window.focus() # If window already open, bring to front
        else:
            self.settings_window = ctk.CTkToplevel(self)
            self.settings_window.title("Settings")
            self.settings_window.geometry("400x180")
            self.settings_window.transient(self) # Make it modal to the main window
            self.settings_window.grab_set() # Grab all events until this window is closed

            self.settings_window.grid_columnconfigure(0, weight=1)
            self.settings_window.grid_columnconfigure(1, weight=1)

            # API Key Input
            self.api_key_label = ctk.CTkLabel(self.settings_window, text="Gemini API Key:")
            self.api_key_label.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="w")
            
            self.api_key_entry = ctk.CTkEntry(self.settings_window, placeholder_text="Enter your Gemini API Key")
            self.api_key_entry.grid(row=1, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")
            
            # Load current key if available
            current_api_key = os.getenv("GEMINI_API_KEY")
            if current_api_key:
                self.api_key_entry.insert(0, current_api_key)

            # Buttons for Save/Cancel
            self.save_api_key_button = ctk.CTkButton(self.settings_window, text="Save",
                                                      command=self._save_api_key_settings)
            self.save_api_key_button.grid(row=2, column=0, padx=(20, 10), pady=20, sticky="ew")

            self.cancel_api_key_button = ctk.CTkButton(self.settings_window, text="Cancel",
                                                        command=self.settings_window.destroy)
            self.cancel_api_key_button.grid(row=2, column=1, padx=(10, 20), pady=20, sticky="ew")
            
            # Ensure proper closing behavior
            self.settings_window.protocol("WM_DELETE_WINDOW", self.settings_window.destroy)
            self.master.wait_window(self.settings_window) # Wait for the window to close before continuing

    def _save_api_key_settings(self):
        new_key = self.api_key_entry.get().strip()
        
        # Determine the path to the .env file
        # Assumes .env is in the same directory as main.py
        dotenv_path = dotenv.find_dotenv()
        if not dotenv_path: # If .env not found, create one
            dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
            print(f"Creating new .env file at: {dotenv_path}")

        # Update the .env file
        dotenv.set_key(dotenv_path, "GEMINI_API_KEY", new_key)
        
        # Reload environment variables to reflect the change immediately in os.environ
        dotenv.load_dotenv(override=True)
        
        # Re-initialize all clients to use the new API key
        self._initialize_backend_clients() 
        
        self.update_status("Status: API Key saved and reloaded.", "green")
        self.settings_window.destroy() # Close settings window

    def update_depth_label(self, value):
        self.depth_value_label.configure(text=f"Depth: {int(value)}")

    def update_status(self, message, color="white"):
        self.status_label.configure(text=message, text_color=color)
        self.update_idletasks()

    def _set_buttons_state(self, state):
        self.generate_pdf_button.configure(state=state)
        self.generate_tree_button.configure(state=state)
        self.topic_entry.configure(state=state)
        self.depth_slider.configure(state=state)
        self.max_topics_entry.configure(state=state)

    def generate_pdf_action(self):
        main_topic = self.topic_entry.get().strip()
        depth = int(self.depth_slider.get())
        
        try:
            max_topics = int(self.max_topics_entry.get().strip())
            if max_topics < 1:
                raise ValueError("Minimum 1 topic required.")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid 'Max Topics for Book': {e}. Please enter a positive integer.")
            return

        if not main_topic:
            messagebox.showerror("Input Error", "Please enter a main topic.")
            return
        
        # Re-check API status just before starting a long operation
        if not self.gemini_client.is_ready():
            messagebox.showerror("API Not Ready", self.gemini_client.get_error_message() + "\nPlease configure your API key in Settings.")
            self.update_status("Status: Operation cancelled. API not ready.", "red")
            return


        self._set_buttons_state("disabled")
        self.update_status("Status: Generating PDF... This may take a while.", "blue")
        
        threading.Thread(target=self._generate_pdf_task, args=(main_topic, depth, max_topics)).start()

    def _generate_pdf_task(self, main_topic, depth, max_topics):
        try:
            pillars_graph = self.qb_creator.pillar_queue(main_topic, depth, max_topics_for_book=max_topics)
            
            topics_for_pdf = pillars_graph 

            if not topics_for_pdf:
                self.update_status("Status: No relevant topics generated for PDF. Using fallback.", "orange")
                topics_for_pdf = [main_topic]
            
            output_filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"{main_topic.replace(' ', '_')}_Book.pdf"
            )
            if not output_filename:
                self.update_status("Status: PDF generation cancelled by user.", "red")
                return

            result_message = self.pdf_gen.create_multi_page_pdf_from_topics(topics_for_pdf, output_filename)
            
            if "Successfully" in result_message:
                self.update_status(f"Status: {result_message}", "green")
            else:
                self.update_status(f"Status: PDF generation failed. {result_message}", "red")

        except Exception as e:
            self.update_status(f"Status: An unexpected error occurred during PDF generation: {type(e).__name__}: {e}", "red")
        finally:
            self._set_buttons_state("normal")

    def generate_tree_action(self):
        main_topic = self.topic_entry.get().strip()
        depth = int(self.depth_slider.get())

        if not main_topic:
            messagebox.showerror("Input Error", "Please enter a main topic.")
            return
            
        # Re-check API status just before starting a long operation
        if not self.gemini_client.is_ready():
            messagebox.showerror("API Not Ready", self.gemini_client.get_error_message() + "\nPlease configure your API key in Settings.")
            self.update_status("Status: Operation cancelled. API not ready.", "red")
            return

        self._set_buttons_state("disabled")
        self.update_status("Status: Generating Term Tree... This may take a while.", "blue")
        
        threading.Thread(target=self._generate_tree_task, args=(main_topic, depth)).start()

    def _generate_tree_task(self, main_topic, depth):
        try:
            output_filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png")],
                initialfile=f"{main_topic.replace(' ', '_')}_Term_Tree.png"
            )
            if not output_filename:
                self.update_status("Status: Term tree generation cancelled by user.", "red")
                return

            self.term_visualizer.generate_and_visualize_tree(main_topic, depth, output_filename)
            self.update_status(f"Status: Term tree visualization saved to {output_filename}", "green")

        except Exception as e:
            self.update_status(f"Status: An unexpected error occurred during tree generation: {type(e).__name__}: {e}", "red")
        finally:
            self._set_buttons_state("normal")

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

if __name__ == "__main__":
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    app = QuickBookGUI()
    app.mainloop()
