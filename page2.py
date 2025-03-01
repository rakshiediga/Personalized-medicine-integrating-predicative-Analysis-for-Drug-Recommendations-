import tkinter as tk
import os
from tkinter import messagebox
from PIL import Image, ImageTk


class Page2(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.configure(bg="#f5f5f5")  # Modern light background color

        # Header Section
        header = tk.Frame(self, bg="#4CAF50", height=100)
        header.pack(fill="x")
        title = tk.Label(header, text="Disease Detection and Drug Recommendation",
                         font=("Arial", 24, "bold"), bg="#4CAF50", fg="white")
        title.place(relx=0.5, rely=0.5, anchor="center")

        # Content Section
        content = tk.Frame(self, bg="white", padx=20, pady=20)
        content.pack(fill="both", expand=True, padx=30, pady=20)

        # Description Label
        description = tk.Label(content, text=("This article aims to implement a robust machine-learning model that can "
                                              "efficiently predict the disease of a human, based on the symptoms that he/she "
                                              "possesses. Let us look into how we can approach this method by providing the "
                                              "symptoms we feel during the disease."),
                               font=("Arial", 14), bg="white", fg="#333", wraplength=600, justify="left")
        description.pack(pady=20)

        # Image Section
        try:
            img = Image.open("bg.png")  # Replace with your image path
            img = img.resize((400, 250), Image.LANCZOS)
            img_tk = ImageTk.PhotoImage(img)
            image_label = tk.Label(content, image=img_tk, bg="white")
            image_label.image = img_tk
            image_label.pack(pady=20)
        except Exception as e:
            error_label = tk.Label(content, text="Image could not be loaded.", font=("Arial", 12), bg="white", fg="red")
            error_label.pack(pady=10)
            print(f"Error loading image: {e}")

        # Predict Button
        def classify():
            os.system("python finalGUI.py")  # Ensure the path to the Python script is correct

        classify_button = tk.Button(content, text="Predict Your Disease", command=classify,
                                     padx=20, pady=10, font=("Helvetica", 14, "bold"),
                                     bg="#4CAF50", fg="white", relief="flat")
        classify_button.pack(pady=20)

        # Footer Section
        footer = tk.Frame(self, bg="#333", height=50)
        footer.pack(fill="x")
        footer_label = tk.Label(footer, text="© 2024 Disease Detection App. All rights reserved.",
                                font=("Arial", 10), bg="#333", fg="white")
        footer_label.place(relx=0.5, rely=0.5, anchor="center")


# Main Application
class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Disease Detection App")
        self.geometry("800x600")
        self.resizable(False, False)

        # Add the Page2 frame
        page = Page2(self)
        page.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
