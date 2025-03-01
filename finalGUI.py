import re
from tkinter import simpledialog, messagebox
import tkinter as tk
import pandas as pd
import pyttsx3
import os
import sys

from PIL.ImageTk import PhotoImage
from sklearn import preprocessing
from sklearn.tree import DecisionTreeClassifier, _tree
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.model_selection import cross_val_score
from sklearn.svm import SVC
import csv
import mysql.connector
import warnings
from PIL import ImageTk, Image

warnings.filterwarnings("ignore", category=DeprecationWarning)


def getInfo():
    print("-------------Disease and Drug Recommandation-------------")
    update_background(f"-----------------Disease and Drug Recommandation--------------------\n")
    print("\nYour Name? \t\t\t\t", end="->")

    name = simpledialog.askstring("Input", "What is your name?", parent=root)
    update_background(f"Name: {name}\n")
    update_background("Enter symptoms like: \n"
                      "itching,skin_rash,nodal_skin_eruptions,continuous_sneezing,shivering,chills,joint_pain,"
                      "stomach_pain,acidity,ulcers_on_tongue,muscle_wasting,vomiting,burning_micturition,spotting_ urination,"
                      "fatigue,weight_gain,anxiety,cold_hands_and_feets,mood_swings,weight_loss,restlessness,lethargy,patches_in_throat,"
                      "irregular_sugar_level,cough,high_fever,sunken_eyes,breathlessness,sweating,dehydration,indigestion,headache,"
                      "yellowish_skin,dark_urine,nausea,loss_of_appetite,pain_behind_the_eyes,back_pain,constipation,"
                      "abdominal_pain,diarrhoea,mild_fever,yellow_urine,yellowing_of_eyes,swelling_of_stomach")
    # print("Hello, ",name)


def center_window(root, width=800, height=700):
    # Get the screen width and height
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    # Calculate the position for the window to be centered
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2

    # Set the geometry of the window
    root.geometry(f"{width}x{height}+{x}+{y}")


# Create the main window
root = tk.Tk()
root.title("Details Collector")
root.geometry('800x600')
img = PhotoImage(file='bg.png', master=root)
img_label = tk.Label(root, image=img)
img_label.place(x=0, y=0)
# Create a frame to hold the text box and scrollbar
center_window(root, 800, 700)
frame = tk.Frame(root)
frame.pack(pady=10, padx=10)


def ask_details():
    # Ask for the user's name
    name = simpledialog.askstring("Input", "What is your name?")

    if name:
        # Insert the name in the background of the text box
        update_background(f"Name: {name}\n")
        tree_to_code(clf, cols)


# Create a Text widget with a Scrollbar
scrollbar = tk.Scrollbar(frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# Create a Text widget for displaying the entered details


# Create a button to start the input sequence
# button = tk.Button(root, text="Start Again", command=startAgain)
# button.pack(pady=10)

# Create a quit button to close the app
quit_button = tk.Button(root, text="Quit", command=root.quit)
quit_button.pack(pady=5)
text_box = tk.Text(frame, height=30, width=100, yscrollcommand=scrollbar.set, bg="white", fg="black")
text_box.pack(side=tk.LEFT, fill=tk.BOTH)
scrollbar.config(command=text_box.yview)


def update_background(content):
    text_box.config(state=tk.NORMAL)  # Enable editing to insert text
    text_box.insert(tk.END, content)  # Insert the text at the end
    text_box.config(state=tk.DISABLED)  # Disable editing again to lock the content
    text_box.see(tk.END)  # Scroll to the end of the text to show the latest entry


# Initially set the Text widget to be read-only (to simulate a background effect)
text_box.config(state=tk.DISABLED)
# Create a Text widget with a Scrollbar


# Initially set the Text widget to be read-only (to simulate a background effect)


# Create a button to start the input sequence


training = pd.read_csv('Data/Training.csv')
testing = pd.read_csv('Data/Testing.csv')
cols = training.columns
cols = cols[:-1]
x = training[cols]
y = training['prognosis']
y1 = y

reduced_data = training.groupby(training['prognosis']).max()

# mapping strings to numbers
le = preprocessing.LabelEncoder()
le.fit(y)
y = le.transform(y)

x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.33, random_state=42)
testx = testing[cols]
testy = testing['prognosis']
testy = le.transform(testy)

clf1 = DecisionTreeClassifier()
clf = clf1.fit(x_train, y_train)
# print(clf.score(x_train,y_train))
# print ("cross result========")
scores = cross_val_score(clf, x_test, y_test, cv=3)
# print (scores)
print(scores.mean())

model = SVC()
model.fit(x_train, y_train)
print("for svm: ")
print(model.score(x_test, y_test))

importances = clf.feature_importances_
indices = np.argsort(importances)[::-1]
features = cols


def readn(nstr):
    engine = pyttsx3.init()

    engine.setProperty('voice', "english+f5")
    engine.setProperty('rate', 130)

    engine.say(nstr)
    engine.runAndWait()
    engine.stop()


severityDictionary = dict()
description_list = dict()
precautionDictionary = dict()

symptoms_dict = {}

for index, symptom in enumerate(x):
    symptoms_dict[symptom] = index


def calc_condition(exp, days):
    sum = 0
    try:
        for item in exp:
            sum = sum + severityDictionary[item]
        if ((sum * days) / (len(exp) + 1) > 13):
            messagebox.showinfo("info", "You should take the consultation from doctor. ")
        else:
            messagebox.showinfo("info", "It might not be that bad but you should take precautions.")
    except:
        messagebox.showinfo("info", "You should take the consultation from doctor.")


def getDescription():
    global description_list
    with open('MasterData/symptom_Description.csv') as csv_file:
        csv_reader = csv.reader(csv_file, delimiter=',')
        line_count = 0
        for row in csv_reader:
            try:
                _description = {row[0]: row[1]}
                description_list.update(_description)
            except:
                pass


def getSeverityDict():
    global severityDictionary
    with open('MasterData/symptom_severity.csv') as csv_file:

        csv_reader = csv.reader(csv_file, delimiter=',')
        line_count = 0
        try:
            for row in csv_reader:
                _diction = {row[0]: int(row[1])}
                severityDictionary.update(_diction)
        except:
            pass


def getprecautionDict():
    global precautionDictionary
    with open('MasterData/symptom_precaution.csv') as csv_file:
        csv_reader = csv.reader(csv_file, delimiter=',')
        line_count = 0
        for row in csv_reader:
            _prec = {row[0]: [row[1], row[2], row[3], row[4]]}
            precautionDictionary.update(_prec)


def check_pattern(dis_list, inp):
    pred_list = []
    inp = inp.replace(' ', '_')
    patt = f"{inp}"
    regexp = re.compile(patt)
    pred_list = [item for item in dis_list if regexp.search(item)]
    if (len(pred_list) > 0):
        return 1, pred_list
    else:
        return 0, []


def sec_predict(symptoms_exp):
    df = pd.read_csv('Data/Training.csv')
    X = df.iloc[:, :-1]
    y = df['prognosis']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=20)
    rf_clf = DecisionTreeClassifier()
    rf_clf.fit(X_train, y_train)

    symptoms_dict = {symptom: index for index, symptom in enumerate(X)}
    input_vector = np.zeros(len(symptoms_dict))
    for item in symptoms_exp:
        input_vector[[symptoms_dict[item]]] = 1

    return rf_clf.predict([input_vector])


def print_disease(node):
    node = node[0]
    val = node.nonzero()
    disease = le.inverse_transform(val[0])
    return list(map(lambda x: x.strip(), list(disease)))


def tree_to_code(tree, feature_names):
    tree_ = tree.tree_
    feature_name = [
        feature_names[i] if i != _tree.TREE_UNDEFINED else "undefined!"
        for i in tree_.feature
    ]

    chk_dis = ",".join(feature_names).split(",")
    symptoms_present = []

    while True:

        print("\nEnter the symptom you are experiencing  \t\t", end="->")
        update_background("Enter the symptom you are experiencing \n")
        disease_input = simpledialog.askstring("Input", f"Enter the symptom you are experiencing ")
        conf, cnf_dis = check_pattern(chk_dis, disease_input)
        if conf == 1:
            print("searches related to input: ")
            update_background(f"searches related to input:  \n")
            for num, it in enumerate(cnf_dis):
                print(num, ")", it)
                # update_background(num,")",it  +"\n")
                update_background(f"Number: {num}\n")
            if num != 0:
                # print(f"Select the one you meant (0 - {num}):  ", end="")
                conf_inp = 0
            else:
                conf_inp = 0

            disease_input = cnf_dis[conf_inp]
            break
            # print("Did you mean: ",cnf_dis,"?(yes/no) :",end="")
            # conf_inp = input("")
            # if(conf_inp=="yes"):
            #     break
        else:
            print("Enter valid symptom.")
            messagebox.showinfo("info", "Enter valid symptom.")

    while True:
        try:
            num_days = int(simpledialog.askstring("Input", "Okay. From how many days ? : "))
            break
        except:
            # print("Enter valid input.")
            messagebox.showinfo("info", "Enter valid input.")

    def recurse(node, depth):
        indent = "  " * depth
        if tree_.feature[node] != _tree.TREE_UNDEFINED:
            name = feature_name[node]
            threshold = tree_.threshold[node]

            if name == disease_input:
                val = 1
            else:
                val = 0
            if val <= threshold:
                recurse(tree_.children_left[node], depth + 1)
            else:
                symptoms_present.append(name)
                recurse(tree_.children_right[node], depth + 1)
        else:
            present_disease = print_disease(tree_.value[node])
            # print( "You may have " +  present_disease )
            red_cols = reduced_data.columns
            symptoms_given = red_cols[reduced_data.loc[present_disease].values[0].nonzero()]
            # dis_list=list(symptoms_present)
            # if len(dis_list)!=0:
            #     print("symptoms present  " + str(list(symptoms_present)))
            # print("symptoms given "  +  str(list(symptoms_given)) )
            # print("Are you experiencing any ")

            symptoms_exp = []
            for syms in list(symptoms_given):
                if disease_input == syms:
                    inp = "yes"
                else:
                    inp = ""
                    print(syms, "? : ", end='')
                    update_background(syms + "\n")
                    while True:
                        # inp=simpledialog.askstring("Input", "Are you experiencing any "+syms+"\n")
                        response = messagebox.askyesno("Confirmation", "Are you experiencing any " + syms + "\n")

                        if response:
                            inp = "yes"
                        else:
                            inp = "no"
                        # inp=input(messagebox.askyesno("Confirmation", "Are you experiencing any "+syms+"\n"))
                        if (inp == "yes" or inp == "no"):
                            break
                        else:
                            print("provide proper answers i.e. (yes/no) : ", end="")
                            update_background(f"Input", f"provide proper answers i.e. (yes/no) : ")
                    if (inp == "yes"):
                        symptoms_exp.append(syms)

            second_prediction = sec_predict(symptoms_exp)
            # print(second_prediction)
            calc_condition(symptoms_exp, num_days)
            if (present_disease[0] == second_prediction[0]):
                print("You may have ", present_disease[0])

                print(description_list[present_disease[0]])
                if present_disease[0] == "Heart attack":
                    messagebox.showinfo("prediction", "You may have Heart Related problems")
                    update_background(f"You may have: Heart Related problems" + "\n")
                    update_background(f"Description: " + description_list[present_disease[0]] + "\n")
                else:
                    messagebox.showinfo("prediction", "You may have " + present_disease[0])
                    update_background(f"You may have: " + present_disease[0] + "\n")
                    update_background(f"Description: " + description_list[present_disease[0]] + "\n")
                if present_disease[0]:
                    conn = mysql.connector.connect(
                        host="localhost",
                        user="root",
                        password="root",
                        database="diseaser_drug",
                        port=3308,
                        charset='utf8'
                    )

                    cursor = conn.cursor()
                    dise = present_disease[0]

                    # SQL query to retrieve data from the table
                    query = f"SELECT medication FROM drug where disease='{dise}' ORDER BY RAND() LIMIT 1"

                    try:
                        # Execute the query
                        cursor.execute(query)

                        # Fetch all rows from the executed query
                        records = cursor.fetchall()

                        # Loop through each record and display the data
                        for row in records:
                            drug = row
                            print(f"Recommanded Drug for this Disease is: {drug}")
                            messagebox.showinfo("Drug Recommendation", f"Recommanded Drug for this Disease is: {drug}")

                            # Convert the binary photo to an image


                    except mysql.connector.Error as error:
                        print(f"Failed to retrieve data: {error}")
                        messagebox.showinfo("info", "No such data exist")

                    finally:
                        # Close the database connection
                        cursor.close()
                        conn.close()

                # readn(f"You may have {present_disease[0]}")
                # readn(f"{description_list[present_disease[0]]}")

            else:
                if present_disease[0] == "Heart attack" or second_prediction[0] == "Heart attack":
                    print("You may have  Heart Related problems")
                    # print(description_list[present_disease[0]])
                    # print(description_list[second_prediction[0]])
                    update_background(f"You may have Heart Related problems" + "\n")
                    update_background(f"Description: " + description_list[present_disease[0]] + "\n")
                else:
                    print("You may have ", present_disease[0], "or ", second_prediction[0])
                    print(description_list[present_disease[0]])
                    print(description_list[second_prediction[0]])
                    update_background(f"You may have: " + present_disease[0] + "\n")
                    update_background(f"Description: " + description_list[present_disease[0]] + "\n")

            # print(description_list[present_disease[0]])
            precution_list = precautionDictionary[present_disease[0]]
            print("Take following measures : ")
            for i, j in enumerate(precution_list):
                print(i + 1, ")", j)
                #update_background(i+1,")",j + "\n")

             #confidence_level = (1.0*len(symptoms_present))/len(symptoms_given)
             #print("confidence level is " + str(confidence_level))

    recurse(0, 1)


getSeverityDict()
getDescription()
getprecautionDict()
getInfo()
tree_to_code(clf,cols)
#print("----------------------------------------------------------------------------------------"

root.mainloop()

