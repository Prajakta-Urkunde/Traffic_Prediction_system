#!/usr/bin/env python3
"""
Traffic Violation Prediction Machine Learning Model
Builds and evaluates ML models to predict traffic violation risk
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    roc_auc_score, roc_curve, precision_recall_curve
)
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

class TrafficViolationPredictor:
    """Machine Learning model for traffic violation prediction"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_columns = None
        self.target_column = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.best_model = None
        self.best_model_name = None
    
    def load_data(self, file_path):
        """Load the preprocessed dataset"""
        try:
            print(f"📁 Loading dataset from: {file_path}")
            df = pd.read_csv(file_path)
            print(f"✅ Dataset loaded successfully! Shape: {df.shape}")
            return df
        except FileNotFoundError:
            print(f"❌ Error: File not found at {file_path}")
            return None
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")
            return None
    
    def prepare_features_and_target(self, df, target_column='severity_encoded'):
        """Prepare features and target variables"""
        print("\n" + "="*60)
        print("🎯 PREPARING FEATURES AND TARGET")
        print("="*60)
        
        # Check if target column exists
        if target_column not in df.columns:
            print(f"❌ Target column '{target_column}' not found!")
            print(f"📋 Available columns: {list(df.columns)}")
            
            # Create a target based on fine amount as fallback
            if 'fine_amount' in df.columns:
                print(f"🔧 Creating target from fine_amount...")
                df['violation_risk'] = pd.cut(df['fine_amount'], 
                                           bins=[0, 100, 300, float('inf')], 
                                           labels=['Low', 'Medium', 'High'])
                df['violation_risk_encoded'] = LabelEncoder().fit_transform(df['violation_risk'])
                target_column = 'violation_risk_encoded'
                print(f"✅ Created target column: {target_column}")
            else:
                return None, None
        
        # Remove datetime and ID columns
        columns_to_drop = []
        for col in df.columns:
            if 'datetime' in col.lower() or 'id' in col.lower() or 'freq' in col.lower():
                columns_to_drop.append(col)
        
        if columns_to_drop:
            print(f"🗑️ Dropping columns: {columns_to_drop}")
            df = df.drop(columns=columns_to_drop)
        
        # Separate features and target
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Store for later use
        self.feature_columns = list(X.columns)
        self.target_column = target_column
        
        print(f"📊 Features: {X.shape[1]} columns")
        print(f"🎯 Target: {target_column}")
        print(f"📈 Target distribution:")
        print(y.value_counts().sort_index())
        
        return X, y
    
    def split_data(self, X, y, test_size=0.2, random_state=42):
        """Split data into training and testing sets"""
        print("\n" + "="*60)
        print("🔪 SPLITTING DATA")
        print("="*60)
        
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"📊 Training set: {self.X_train.shape[0]} samples")
        print(f"📊 Testing set: {self.X_test.shape[0]} samples")
        print(f"📊 Training features: {self.X_train.shape[1]}")
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def scale_features(self):
        """Scale numerical features"""
        print("\n" + "="*60)
        print("📏 SCALING FEATURES")
        print("="*60)
        
        scaler = StandardScaler()
        
        # Fit on training data and transform both sets
        self.X_train_scaled = scaler.fit_transform(self.X_train)
        self.X_test_scaled = scaler.transform(self.X_test)
        
        # Store scaler for later use
        self.scalers['standard'] = scaler
        
        print("✅ Features scaled using StandardScaler")
        return self.X_train_scaled, self.X_test_scaled
    
    def train_models(self):
        """Train multiple machine learning models"""
        print("\n" + "="*60)
        print("🤖 TRAINING MODELS")
        print("="*60)
        
        # Define models to train
        models = {
            'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
            'Decision Tree': DecisionTreeClassifier(random_state=42),
            'Random Forest': RandomForestClassifier(random_state=42, n_estimators=100),
            'Gradient Boosting': GradientBoostingClassifier(random_state=42)
        }
        
        # Train each model
        for name, model in models.items():
            print(f"\n🔧 Training {name}...")
            
            # Train on scaled data for most models
            if name == 'Decision Tree':
                # Decision Tree doesn't need scaling
                model.fit(self.X_train, self.y_train)
                train_score = model.score(self.X_train, self.y_train)
                test_score = model.score(self.X_test, self.y_test)
            else:
                # Use scaled data for other models
                model.fit(self.X_train_scaled, self.y_train)
                train_score = model.score(self.X_train_scaled, self.y_train)
                test_score = model.score(self.X_test_scaled, self.y_test)
            
            # Store model and scores
            self.models[name] = {
                'model': model,
                'train_score': train_score,
                'test_score': test_score
            }
            
            print(f"   📊 Training accuracy: {train_score:.4f}")
            print(f"   📊 Testing accuracy: {test_score:.4f}")
        
        # Find best model
        best_score = 0
        for name, model_info in self.models.items():
            if model_info['test_score'] > best_score:
                best_score = model_info['test_score']
                self.best_model = model_info['model']
                self.best_model_name = name
        
        print(f"\n🏆 Best model: {self.best_model_name} (Accuracy: {best_score:.4f})")
    
    def evaluate_models(self):
        """Evaluate all models with detailed metrics"""
        print("\n" + "="*60)
        print("📊 MODEL EVALUATION")
        print("="*60)
        
        evaluation_results = {}
        
        for name, model_info in self.models.items():
            print(f"\n🔍 Evaluating {name}:")
            
            model = model_info['model']
            
            # Make predictions
            if name == 'Decision Tree':
                y_pred = model.predict(self.X_test)
                y_pred_proba = model.predict_proba(self.X_test) if hasattr(model, 'predict_proba') else None
            else:
                y_pred = model.predict(self.X_test_scaled)
                y_pred_proba = model.predict_proba(self.X_test_scaled) if hasattr(model, 'predict_proba') else None
            
            # Calculate metrics
            accuracy = accuracy_score(self.y_test, y_pred)
            
            print(f"   📈 Accuracy: {accuracy:.4f}")
            print(f"   📋 Classification Report:")
            print(classification_report(self.y_test, y_pred, zero_division=0))
            
            # Confusion Matrix
            cm = confusion_matrix(self.y_test, y_pred)
            print(f"   🎯 Confusion Matrix:")
            print(cm)
            
            # ROC AUC for binary classification
            if len(np.unique(self.y_test)) == 2 and y_pred_proba is not None:
                roc_auc = roc_auc_score(self.y_test, y_pred_proba[:, 1])
                print(f"   📊 ROC AUC: {roc_auc:.4f}")
                evaluation_results[name] = {
                    'accuracy': accuracy,
                    'roc_auc': roc_auc,
                    'confusion_matrix': cm
                }
            else:
                evaluation_results[name] = {
                    'accuracy': accuracy,
                    'confusion_matrix': cm
                }
        
        return evaluation_results
    
    def cross_validate_models(self, cv=5):
        """Perform cross-validation on models"""
        print("\n" + "="*60)
        print("🔄 CROSS-VALIDATION")
        print("="*60)
        
        cv_results = {}
        
        for name, model_info in self.models.items():
            print(f"\n🔄 Cross-validating {name}...")
            
            model = model_info['model']
            
            # Use appropriate data
            X_data = self.X_train if name == 'Decision Tree' else self.X_train_scaled
            
            # Perform cross-validation
            cv_scores = cross_val_score(model, X_data, self.y_train, cv=cv, scoring='accuracy')
            
            cv_results[name] = {
                'mean_score': cv_scores.mean(),
                'std_score': cv_scores.std(),
                'scores': cv_scores
            }
            
            print(f"   📊 Mean CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        return cv_results
    
    def hyperparameter_tuning(self):
        """Perform hyperparameter tuning for the best model"""
        print("\n" + "="*60)
        print("⚙️ HYPERPARAMETER TUNING")
        print("="*60)
        
        if self.best_model_name == 'Random Forest':
            # Random Forest hyperparameters
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [None, 10, 20],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
            model = RandomForestClassifier(random_state=42)
            X_data = self.X_train_scaled
            
        elif self.best_model_name == 'Logistic Regression':
            # Logistic Regression hyperparameters
            param_grid = {
                'C': [0.1, 1, 10, 100],
                'penalty': ['l1', 'l2'],
                'solver': ['liblinear', 'saga']
            }
            model = LogisticRegression(random_state=42, max_iter=1000)
            X_data = self.X_train_scaled
            
        elif self.best_model_name == 'Decision Tree':
            # Decision Tree hyperparameters
            param_grid = {
                'max_depth': [None, 10, 20, 30],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4],
                'criterion': ['gini', 'entropy']
            }
            model = DecisionTreeClassifier(random_state=42)
            X_data = self.X_train
            
        else:
            print(f"⚠️ Hyperparameter tuning not implemented for {self.best_model_name}")
            return
        
        print(f"🔧 Tuning {self.best_model_name}...")
        
        # Perform Grid Search
        grid_search = GridSearchCV(
            model, param_grid, cv=5, scoring='accuracy', n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X_data, self.y_train)
        
        print(f"✅ Best parameters: {grid_search.best_params_}")
        print(f"📊 Best cross-validation score: {grid_search.best_score_:.4f}")
        
        # Update best model
        self.best_model = grid_search.best_estimator_
        
        # Evaluate tuned model
        if self.best_model_name == 'Decision Tree':
            y_pred = self.best_model.predict(self.X_test)
            tuned_score = accuracy_score(self.y_test, y_pred)
        else:
            y_pred = self.best_model.predict(self.X_test_scaled)
            tuned_score = accuracy_score(self.y_test, y_pred)
        
        print(f"🎯 Tuned model test accuracy: {tuned_score:.4f}")
        
        return grid_search.best_params_, grid_search.best_score_
    
    def feature_importance(self):
        """Display feature importance for tree-based models"""
        print("\n" + "="*60)
        print("🎯 FEATURE IMPORTANCE")
        print("="*60)
        
        if self.best_model_name in ['Random Forest', 'Decision Tree', 'Gradient Boosting']:
            # Get feature importance
            importances = self.best_model.feature_importances_
            
            # Create DataFrame for visualization
            feature_importance_df = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': importances
            }).sort_values('importance', ascending=False)
            
            print("📊 Top 10 Most Important Features:")
            print(feature_importance_df.head(10))
            
            # Plot feature importance
            plt.figure(figsize=(12, 8))
            sns.barplot(data=feature_importance_df.head(15), x='importance', y='feature')
            plt.title(f'Feature Importance - {self.best_model_name}')
            plt.xlabel('Importance')
            plt.tight_layout()
            plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
            plt.show()
            
            return feature_importance_df
        else:
            print(f"⚠️ Feature importance not available for {self.best_model_name}")
            return None
    
    def save_model(self, filename='traffic_model.pkl'):
        """Save the trained model"""
        try:
            model_data = {
                'model': self.best_model,
                'model_name': self.best_model_name,
                'feature_columns': self.feature_columns,
                'target_column': self.target_column,
                'scaler': self.scalers.get('standard'),
                'models': self.models
            }
            
            joblib.dump(model_data, filename)
            print(f"\n💾 Model saved to: {filename}")
            return True
        except Exception as e:
            print(f"\n❌ Error saving model: {e}")
            return False
    
    def load_model(self, filename='traffic_model.pkl'):
        """Load a saved model"""
        try:
            model_data = joblib.load(filename)
            self.best_model = model_data['model']
            self.best_model_name = model_data['model_name']
            self.feature_columns = model_data['feature_columns']
            self.target_column = model_data['target_column']
            self.scalers = {'standard': model_data['scaler']} if model_data['scaler'] else {}
            self.models = model_data['models']
            
            print(f"\n📁 Model loaded from: {filename}")
            print(f"🤖 Model type: {self.best_model_name}")
            return True
        except Exception as e:
            print(f"\n❌ Error loading model: {e}")
            return False
    
    def predict_violation_risk(self, new_data):
        """Make predictions on new data"""
        try:
            # Ensure new_data has the same columns as training data
            if isinstance(new_data, dict):
                new_data = pd.DataFrame([new_data])
            
            # Select only the features used during training
            X_new = new_data[self.feature_columns]
            
            # Scale if necessary
            if self.best_model_name != 'Decision Tree' and 'standard' in self.scalers:
                X_new_scaled = self.scalers['standard'].transform(X_new)
                predictions = self.best_model.predict(X_new_scaled)
                probabilities = self.best_model.predict_proba(X_new_scaled) if hasattr(self.best_model, 'predict_proba') else None
            else:
                predictions = self.best_model.predict(X_new)
                probabilities = self.best_model.predict_proba(X_new) if hasattr(self.best_model, 'predict_proba') else None
            
            print(f"\n🔮 Predictions:")
            print(f"📊 Risk Level: {predictions[0]}")
            
            if probabilities is not None:
                print(f"📈 Probabilities: {probabilities[0]}")
            
            return predictions, probabilities
        
        except Exception as e:
            print(f"\n❌ Error making prediction: {e}")
            return None, None

def main():
    """Main function to run the ML pipeline"""
    print("🚦 Traffic Violation Prediction ML Pipeline")
    print("="*60)
    
    # Initialize predictor
    predictor = TrafficViolationPredictor()
    
    # Load preprocessed data
    data_file = "traffic_violations_processed.csv"
    if not os.path.exists(data_file):
        print(f"❌ Error: Preprocessed data file '{data_file}' not found!")
        print("💡 Please run the preprocessing script first to generate the processed dataset.")
        return
    
    df = predictor.load_data(data_file)
    if df is None:
        return
    
    # Prepare features and target
    X, y = predictor.prepare_features_and_target(df)
    if X is None:
        return
    
    # Split data
    predictor.split_data(X, y)
    
    # Scale features
    predictor.scale_features()
    
    # Train models
    predictor.train_models()
    
    # Evaluate models
    evaluation_results = predictor.evaluate_models()
    
    # Cross-validation
    cv_results = predictor.cross_validate_models()
    
    # Hyperparameter tuning
    predictor.hyperparameter_tuning()
    
    # Feature importance
    predictor.feature_importance()
    
    # Save model
    predictor.save_model()
    
    print("\n🎉 ML Pipeline completed successfully!")
    print(f"🏆 Best model: {predictor.best_model_name}")
    print(f"💾 Model saved as: traffic_model.pkl")
    print("🚀 Model is ready for predictions!")

if __name__ == "__main__":
    main()
