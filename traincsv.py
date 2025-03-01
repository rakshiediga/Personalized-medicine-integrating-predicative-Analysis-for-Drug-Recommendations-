# Step 1: Import necessary libraries
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import confusion_matrix, accuracy_score, ConfusionMatrixDisplay
import matplotlib.pyplot as plt
import joblib

# Step 2: Load and preprocess the data
# Example: Load healthcare data from a CSV file
data = pd.read_csv('Training.csv')

# Separating features and target (assuming 'target' column has labels)
X = data.drop('prognosis', axis=1)
y = data['prognosis']

# Step 3: Scale the features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Step 4: Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.3, random_state=42)

# Step 5: Train the SVM model
svm_model = SVC(kernel='linear', C=1.0)  # Linear kernel
svm_model.fit(X_train, y_train)

# Step 6: Make predictions on the test set
y_pred = svm_model.predict(X_test)

# Step 7: Evaluate the model using a confusion matrix
accuracy = accuracy_score(y_test, y_pred)
conf_matrix = confusion_matrix(y_test, y_pred)

print(f"Accuracy: {accuracy}")
print(f"Confusion Matrix:\n{conf_matrix}")

# Step 8: Visualize the confusion matrix
ConfusionMatrixDisplay(confusion_matrix=conf_matrix).plot(cmap='Blues')
plt.title('Confusion Matrix')
plt.show()

# Step 9: Save the trained model
joblib.dump(svm_model, 'healthcare_svm_model_with_confusion_matrix.pkl')
