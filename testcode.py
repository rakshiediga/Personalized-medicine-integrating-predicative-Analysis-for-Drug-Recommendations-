import tkinter as tk
from tkinter import simpledialog


# Custom SimpleDialog to increase input box width
class CustomDialog(simpledialog.SimpleDialog):
    def __init__(self, parent, title, prompt):
        self.prompt = prompt
        super().__init__(parent, title=title)

    def body(self, master):
        tk.Label(master, text=self.prompt).grid(row=0, column=0, padx=5, pady=5)

        # Widening the entry box by specifying a larger width
        self.entry = tk.Entry(master, width=40)  # Set width as needed
        self.entry.grid(row=1, column=0, padx=5, pady=5)
        return self.entry


# Function to show the dialog and get input
def get_name():
    # Create a temporary root window
    root = tk.Tk()
    root.withdraw()  # Hide the root window

    # Center the temporary window on the screen
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    window_width, window_height = 300, 150  # Adjust size as needed
    x = (screen_width // 2) - (window_width // 2)
    y = (screen_height // 2) - (window_height // 2)
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")

    # Display the dialog with a wider input box
    root.attributes('-topmost', True)
    dialog = CustomDialog(root, title="Input", prompt="What is your name?")
    root.wait_window(dialog)

    return dialog.entry.get()


# Call the function to get the name
user_name = get_name()
if user_name:
    print(f"Hello, {user_name}!")
else:
    print("No input provided.")
