from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from data_analyser import DataAnalyser
from imblearn.over_sampling import SMOTE
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import export_graphviz
import graphviz

import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd

# Select relevant features and target
features = [
    "fx",
    "fm",
    "rsk",
    "rskf",
    "sdk",
    "shk_tag",
    "nm",
    "vpm",
    "pm",
    "tmk",
    "upm",
    "txk",
    "tnk",
    "tgk",
]
target = "glatteis"


class DataAnalyserWithModeling(DataAnalyser):
    def prepare_data_for_modeling(self):
        """Prepares data for modeling by merging datasets and selecting features."""
        merged_data = pd.merge(
            self.dusseldorf_weather, self.dusseldorf_icy, on="mess_datum", how="inner"
        )

        merged_data = merged_data[features + [target]].dropna()

        X = merged_data[features]
        y = merged_data[target]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.3, random_state=42
        )
        return X_train, X_test, y_train, y_test

    def train_decision_tree(self, X_train, X_test, y_train, y_test):
        """Trains and evaluates a decision tree classifier."""
        model = DecisionTreeClassifier(random_state=42, max_depth=5)
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)

        print("Accuracy:", accuracy_score(y_test, y_pred))
        print("Classification Report:\n", classification_report(y_test, y_pred))

        conf_matrix = confusion_matrix(y_test, y_pred)
        sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues")
        plt.title("Confusion Matrix")
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.show()

        self.export_decision_tree_to_file(
            model, X_train.columns, "decision_tree")
        self.print_feature_importances(model, X_train.columns)
        self.model = model

    def train_decision_tree_with_smote(self, X_train, X_test, y_train, y_test):
        """Trains a decision tree classifier with SMOTE applied for class balancing."""
        smote = SMOTE(random_state=42)
        X_train_balanced, y_train_balanced = smote.fit_resample(
            X_train, y_train)

        model = DecisionTreeClassifier(
            random_state=42, max_depth=15, class_weight="balanced"
        )
        model.fit(X_train_balanced, y_train_balanced)

        y_pred = model.predict(X_test)

        print("Accuracy:", accuracy_score(y_test, y_pred))
        print("Classification Report:\n", classification_report(y_test, y_pred))

        conf_matrix = confusion_matrix(y_test, y_pred)
        sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues")
        plt.title("Confusion Matrix with SMOTE and Balanced Class Weight")
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.show()

        self.export_decision_tree_to_file(
            model, X_train.columns, "decision_tree_smote")
        self.print_feature_importances(model, X_train.columns)
        self.model = model

    def train_random_forest_with_smote(self, X_train, X_test, y_train, y_test):
        """Trains a Random Forest classifier with SMOTE applied for class balancing."""
        smote = SMOTE(random_state=42)
        X_train_balanced, y_train_balanced = smote.fit_resample(
            X_train, y_train)

        model = RandomForestClassifier(
            random_state=42, max_depth=13, class_weight="balanced", n_estimators=100
        )
        model.fit(X_train_balanced, y_train_balanced)

        y_pred = model.predict(X_test)

        print("Accuracy:", accuracy_score(y_test, y_pred))
        print("Classification Report:\n", classification_report(y_test, y_pred))

        conf_matrix = confusion_matrix(y_test, y_pred)
        sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues")
        plt.title("Confusion Matrix with Random Forest")
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.show()

        # self.export_decision_tree_to_file(
        #     model.estimators_[0], X_train.columns, "random_forest_tree"
        # )
        # self.print_feature_importances(model, X_train.columns)
        self.model = model

    def evaluate_on_tönisvorst(self):
        """Evaluates the trained model on the Tönisvorst test set and calculates probabilities."""
        # Load Tönisvorst datasets
        tönisvorst_weather = pd.read_csv(
            "./preparated/aligned_csv_files/tönisvorst_weather.csv")
        tönisvorst_icy = pd.read_csv(
            "./preparated/aligned_csv_files/tönisvorst_icy.csv")

        # Convert date column to datetime format
        tönisvorst_weather["mess_datum"] = pd.to_datetime(
            tönisvorst_weather["mess_datum"], format="%Y-%m-%d")
        tönisvorst_icy["mess_datum"] = pd.to_datetime(
            tönisvorst_icy["mess_datum"], format="%Y-%m-%d")

        # Merge datasets on 'mess_datum'
        tönisvorst_merged = pd.merge(
            tönisvorst_weather, tönisvorst_icy, on="mess_datum", how="inner")

        # Select relevant features and target
        X_tönisvorst = tönisvorst_merged[features]
        y_tönisvorst = tönisvorst_merged["glatteis"]

        # Fill missing values
        X_tönisvorst["tmk"] = X_tönisvorst["tmk"].fillna(
            X_tönisvorst["tmk"].mean())
        X_tönisvorst["tgk"] = X_tönisvorst["tgk"].fillna(
            X_tönisvorst["tgk"].mean())
        X_tönisvorst["upm"] = X_tönisvorst["upm"].fillna(
            X_tönisvorst["upm"].median())

        if X_tönisvorst.empty:
            print(
                "Error: No valid rows in Tönisvorst dataset after feature selection and missing data handling.")
            return

        # Get probabilities of icy days
        probs = self.model.predict_proba(X_tönisvorst)[:, 1]
        tönisvorst_merged["icy_probability"] = probs

        # Save to a CSV file
        output_path = "./tönisvorst_with_icy_probabilities.csv"
        tönisvorst_merged.to_csv(output_path, index=False)
        print(f"Saved results with icy probabilities to {output_path}")

        # Sort by risk and display
        high_risk_days = tönisvorst_merged[tönisvorst_merged["icy_probability"] > 0.5]
        print(
            f"High-Risk Days:\n{high_risk_days[['mess_datum', 'icy_probability']]}")

        # Evaluate performance
        # Convert probabilities to binary predictions
        y_pred_tönisvorst = (probs > 0.5).astype(int)
        print("Accuracy on Tönisvorst Test Set:",
              accuracy_score(y_tönisvorst, y_pred_tönisvorst))
        print("Classification Report on Tönisvorst Test Set:\n",
              classification_report(y_tönisvorst, y_pred_tönisvorst))

        # Plot confusion matrix
        conf_matrix = confusion_matrix(y_tönisvorst, y_pred_tönisvorst)
        sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues")
        plt.title("Confusion Matrix for Tönisvorst Test Set")
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.show()

    def export_decision_tree_to_file(self, model, feature_names, tree_type):
        """Exports the decision tree to a DOT file and renders it as a PDF."""
        dot_data = export_graphviz(
            model,
            out_file=None,
            feature_names=feature_names,
            class_names=["Not Icy", "Icy"],
            filled=True,
            rounded=True,
            special_characters=True,
        )

        graph = graphviz.Source(dot_data)
        graph.render(tree_type, format="pdf", cleanup=True)

        print(f"Decision tree exported to '{tree_type}.pdf'")

    def print_feature_importances(self, model, feature_names):
        """Prints the feature importances from a trained Random Forest model."""
        print("Feature Importances:")
        importances = model.feature_importances_
        for feature, importance in zip(feature_names, importances):
            print(f"{feature}: {importance:.2f}")
