import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare data from the large_motor_dataset.csv file."""
    try:
        # Load the dataset
        df = pd.read_csv("large_motor_dataset.csv")
        print(f"Dataset loaded successfully: {len(df)} records")
        print(f"Columns: {list(df.columns)}")
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Check data quality
        print(f"\nData Quality Check:")
        print(f"Missing values: {df.isnull().sum().sum()}")
        print(f"Failure rate: {(df['failure'].sum() / len(df)) * 100:.2f}%")
        print(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        # Display basic statistics
        print(f"\nFeature Statistics:")
        print(df.describe())
        
        return df
        
    except FileNotFoundError:
        print("Error: large_motor_dataset.csv not found!")
        return None
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None

def train_model(df):
    """Train the machine learning model on the dataset."""
    if df is None:
        print("No data available for training")
        return None
    
    # Prepare features and target (changed 'vibration' → 'Humidity')
    features = ['temp', 'Humidity', 'current', 'voltage', 'runtime']
    X = df[features]
    y = df['failure']
    
    print(f"\nTraining Model:")
    print(f"Features used: {features}")
    print(f"Total samples: {len(X)}")
    print(f"Failure samples: {y.sum()}")
    print(f"Non-failure samples: {len(y) - y.sum()}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = RandomForestClassifier(
        n_estimators=100, 
        random_state=42,
        class_weight='balanced'  # Handle imbalanced classes
    )
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    train_score = model.score(X_train_scaled, y_train)
    test_score = model.score(X_test_scaled, y_test)
    
    print(f"\nModel Performance:")
    print(f"Training accuracy: {train_score:.3f}")
    print(f"Testing accuracy: {test_score:.3f}")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': features,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\nFeature Importance:")
    print(feature_importance)
    
    # Save model and scaler
    model_data = {
        'model': model,
        'scaler': scaler,
        'features': features,
        'feature_importance': feature_importance
    }
    
    with open("model.pkl", "wb") as f:
        pickle.dump(model_data, f)
    
    print(f"\nModel saved as 'model.pkl'")
    
    return model_data

def analyze_failure_patterns(df):
    """Analyze patterns in failure data."""
    print(f"\nFailure Pattern Analysis:")
    
    # Failure distribution over time
    failures = df[df['failure'] == 1]
    print(f"Total failures: {len(failures)}")
    
    if len(failures) > 0:
        print(f"Failure timestamps:")
        for idx, row in failures.head(10).iterrows():
            print(f"  {row['timestamp']}: temp={row['temp']:.1f}°C, Humidity={row['Humidity']:.2f}%, current={row['current']:.2f}A")
    
    # Analyze conditions before failures
    print(f"\nConditions before failures:")
    failure_conditions = df[df['failure'] == 1][['temp', 'Humidity', 'current', 'voltage', 'runtime']]
    print(failure_conditions.describe())
    
    # Compare with normal conditions
    print(f"\nNormal conditions (no failure):")
    normal_conditions = df[df['failure'] == 0][['temp', 'Humidity', 'current', 'voltage', 'runtime']]
    print(normal_conditions.describe())

if __name__ == "__main__":
    print("=== CNC Motor Predictive Maintenance Model Training ===")
    
    # Load and prepare data
    df = load_and_prepare_data()
    
    if df is not None:
        # Analyze failure patterns
        analyze_failure_patterns(df)
        
        # Train model
        model_data = train_model(df)
        
        if model_data:
            print(f"\n=== Training Complete ===")
            print(f"Model is ready for use in the dashboard!")
        else:
            print(f"\n=== Training Failed ===")
    else:
        print(f"\n=== Cannot proceed without data ===")
