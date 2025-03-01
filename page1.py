import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk  # Import PIL for handling images

class Page1(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.configure(bg="#f5f5f5")  # Light background for a modern look

        # Title section
        title_frame = tk.Frame(self, bg="#4CAF50")  # Green header background
        title_frame.pack(fill="x")
        title = tk.Label(title_frame, text="Disease Detection and Drug Recommendation",
                         font=("Arial", 28, "bold"), bg="#4CAF50", fg="white", pady=10)
        title.pack()

        # Content area
        content_frame = tk.Frame(self, bg="white", padx=20, pady=20)
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Description section
        description = tk.Label(content_frame,
                               text=("Disease prediction is the process of using machine learning algorithms "
                                     "to predict a patient's likelihood of having a disease based on their symptoms. "
                                     "Machine learning can help doctors: Research signs and symptoms, "
                                     "identify illnesses early, and resolve health issues more quickly."),
                               font=("Arial", 14), bg="white", fg="#333", wraplength=600, justify="left")
        description.grid(row=0, column=0, columnspan=2, pady=10, sticky="w")

        # Displaying an image
        try:
            # Open and resize the image
            image = Image.open("1.jpg")  # Replace with your image path
            image = image.resize((300, 180), Image.LANCZOS)
            image_tk = ImageTk.PhotoImage(image)

            # Image display
            image_label = tk.Label(content_frame, image=image_tk, bg="white")
            image_label.image = image_tk  # Keep a reference to avoid garbage collection
            image_label.grid(row=1, column=0, pady=20, padx=10, sticky="w")
        except Exception as e:
            error_label = tk.Label(content_frame, text="Image could not be loaded.", font=("Arial", 12),
                                   bg="white", fg="red")
            error_label.grid(row=1, column=0, pady=20, sticky="w")
            print(f"Error loading image: {e}")

        # Additional information
        more_info = tk.Label(content_frame, text="Explore more by navigating through the sidebar!",
                             font=("Arial", 12), bg="white", fg="#4CAF50")
        more_info.grid(row=2, column=0, columnspan=2, pady=20, sticky="w")

        # Sidebar or navigation
        sidebar = tk.Frame(self, bg="#333", width=200)
        sidebar.pack(side="left", fill="y")

        # Sidebar buttons
        ttk.Style().configure("TButton", font=("Arial", 12))
        buttons = ["Home", "Disease Detection", "Drug Recommendation", "Contact"]
        for btn in buttons:
            button = ttk.Button(sidebar, text=btn)
            button.pack(fill="x", padx=10, pady=5)

# Main Application
class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Modern Disease Detection App")
        self.geometry("800x600")
        self.resizable(False, False)

        # Add the Page1 frame
        page = Page1(self)
        page.pack(fill="both", expand=True)

# Run the application
if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
