import tkinter as tk
from ultralytics import YOLO
import os
import hashlib
import cv2
from tkinter import ttk, messagebox
from tkinter import *
from tkinter import filedialog

import os, shutil

from PIL import ImageTk, Image
from PIL import Image, ImageOps  # Install pillow instead of PIL

import webbrowser
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
root = tk.Tk()
root.title("Image in Tab Example")
root.title("Disease Detection and  Drug Recommendation")
width = root.winfo_screenwidth()
height = root.winfo_screenheight()
root.geometry(f"{width}x{height}+0+0")

# Create a notebook (tabbed menu)
style = ttk.Style()
style.configure("TNotebook.Tab", font=('Helvetica', 14), foreground="Red")

# Set the background color of tabs
style.configure("TNotebook", background="lightgray")  # Change the background color of the entire notebook
style.map("TNotebook.Tab", background=[("selected", "white")])

notebook = ttk.Notebook(root)
notebook.pack(padx=10, pady=10, fill='both', expand=True)



# Create tabs


# Create frames for each tab
tab1 = tk.Frame(notebook,bg='white')
tab2 = tk.Frame(notebook,bg='white')
tab3 = tk.Frame(notebook,bg='white')
tab2.configure(background='white')
# Add tabs to the notebook
notebook.add(tab2, text="    About Disease Prediction    ")
notebook.add(tab1, text="    Disease Detection    ")
notebook.add(tab3, text="   Contact us    ")

img1= PhotoImage(file='bg.png', master=tab1)
img_label1= Label(tab1,image=img1)
img_label1.place(x=0, y=0)


img2= PhotoImage(file='bg.png', master=tab2)
img_label2= Label(tab2,image=img2)
img_label2.place(x=0, y=0)

img3= PhotoImage(file='bg.png', master=tab3)
img_label3= Label(tab3,image=img3)
img_label3.place(x=0, y=0)






def send_email():
    sender_email = "ourprojectemails@gmail.com"  # Enter your email
    sender_password = "oxipcucyayarblht"      # Enter your email password

    #receiver_email = receiver_entry.get()
    receiver_email = "mruchitha506@gmail.com"
    #subject = subject_entry.get()
    subject = "Feedback of the project"
    message = message_text.get("1.0", "end")

    # Constructing the email
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))

    try:
        # Establishing a connection to the SMTP server
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        # Logging in to the email account
        server.login(sender_email, sender_password)
        # Sending the email
        server.send_message(msg)
        # Quitting the server
        server.quit()
        messagebox.showinfo("Success", "Feedback sent successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")






def Chatbot():
    os.system("python finalGUI.py")







label1 = tk.Label(tab1, text="Click Button To predict disease ", font=('arial', 15, 'bold'),bg='white' )
label1.pack(padx=20, pady=20)

label2 = tk.Label(tab2, text="About Disease Detection",font=('arial', 15, 'bold'),bg='white')
label2.pack(padx=20, pady=20)

#label8 = tk.Label(tab2, text="Desclimer: This will remove duplicate files form folder",font=('arial', 15, 'bold'),bg='white',foreground='red')
#label8.place(relx=0.20, rely=0.75)
multi_line_info = "Disease prediction is the process of using machine learning algorithms to predict\n" \
                  " a patient's likelihood of having a disease based on their symptoms. Machine learning\n"\
                                          " can help doctors: Research signs and symptoms, Identify illnesses early, \n"\
                                          "and Resolve health issues more quickly"

aboutlabel2 = tk.Label(tab2, text=multi_line_info,font=('arial', 12),bg='white',foreground='blue')
aboutlabel2.pack(padx=20, pady=20)

image_path = "1.jpg"
image1 = Image.open(image_path)
resized_image = image1.resize((300, 200))
photo1 = ImageTk.PhotoImage(resized_image)
label4 = tk.Label(tab2, image=photo1)
label4.place(relx=0.10, rely=0.30)
#nevslinkbutton = tk.Button(tab2, text=" File Checksum",bg='white', command=open_link)
#nevslinkbutton.place(relx=0.12, rely=0.65)

image_path = "bg.png"
image2 = Image.open(image_path)
resized_image = image2.resize((300, 200))
photo2 = ImageTk.PhotoImage(resized_image)
label5 = tk.Label(tab2, image=photo2)
label5.place(relx=0.40, rely=0.30)
#linkbutton = tk.Button(tab2, text=" Car Detection Algorthm", command=open_link_Neaves)
#linkbutton.place(relx=0.42, rely=0.65)


image_path = "bg.png"
image3 = Image.open(image_path)
resized_image = image3.resize((300, 200))
photo3 = ImageTk.PhotoImage(resized_image)
label6 = tk.Label(tab2, image=photo3)
label6.place(relx=0.70, rely=0.30)
#sklinkbutton = tk.Button(tab2, text="Car Detection working principle",bg='white', command=open_link_sk)
#sklinkbutton.place(relx=0.72, rely=0.65)





label3 = tk.Label(tab3, text="Project By",font=('arial', 15, 'bold'),bg='white')
label3.pack(padx=20, pady=20)
label4 = tk.Label(tab3, text="College Name", font=('arial', 12, 'bold'),bg='white')
label4.pack(padx=20, pady=20)
label5 = tk.Label(tab3, text="Computer Science and Engineering",font=('arial', 12, 'bold'),bg='white')
label5.pack(padx=20, pady=20)
message_label = tk.Label(tab3, text="Send your valuable Feedback:",bg='white')
message_label.pack(padx=20, pady=20)

message_text = tk.Text(tab3, width=30, height=10,bg='white')
message_text.pack(padx=20, pady=20)

send_button = tk.Button(tab3, text="Send", command=send_email)
send_button.pack(padx=20, pady=20)

# Pack the notebook
notebook.pack(expand=True, fill="both")


#ttk.Button(tab1, text="Browse",width=30, command=Chatbot).pack(pady=20)

classify_b = Button(tab1, text="Click for Chatbot",command=Chatbot, padx=10, pady=5)
classify_b.configure(background='Red', foreground='white', height=5,width=20, font=('arial', 25, 'bold'))
classify_b.place(relx=0.35, rely=0.30)










label = Label(tab1)
label = Label(tab1, background='white', font=('arial', 15, 'bold'))

label.pack(side=BOTTOM, expand=True)
frame = tk.Frame(tab1)
frame.pack(padx=10, pady=10)

root.mainloop()


