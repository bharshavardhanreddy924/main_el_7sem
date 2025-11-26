"""
Enhanced ML + Explainable AI Service for LiveInsight+
FastAPI service with Random Forest predictions
Implements BOTH SHAP (global) and LIME (local agent decisions) for comprehensive XAI
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# ML and XAI libraries
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error
import shap
import lime
import lime.lime_tabular
import joblib

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="LiveInsight+ Enhanced ML & XAI Service",
    description="Inventory prediction with SHAP (global) and LIME (agent decisions)",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Output directories
os.makedirs('output', exist_ok=True)
os.makedirs('output/xai', exist_ok=True)
os.makedirs('output/xai/shap', exist_ok=True)
os.makedirs('output/xai/lime', exist_ok=True)
os.makedirs('models', exist_ok=True)


# Request/Response models
class PredictionRequest(BaseModel):
    product: str
    current_stock: int
    avg_daily_sales: float
    
class PredictionResponse(BaseModel):
    product: str
    predicted_days_to_depletion: float
    confidence: float
    recommendation: str
    urgency_level: str
    
class SHAPExplanationRequest(BaseModel):
    product: str
    
class LIMEExplanationRequest(BaseModel):
    product: str
    decision_type: str = "reorder"  # reorder, urgency, quantity
    
class ExplanationResponse(BaseModel):
    product: str
    explanation_type: str  # "SHAP" or "LIME"
    feature_contributions: Dict[str, float]
    base_value: float
    prediction_value: float
    explanation_text: str
    decision_rationale: Optional[str] = None


class EnhancedInventoryMLService:
    """
    Enhanced ML service with Random Forest and dual XAI
    
    Features:
    - Random Forest for robust predictions
    - SHAP for global feature importance and model understanding
    - LIME for instance-level agent decision explanations
    - Comprehensive metrics and performance tracking
    """
    
    def __init__(self):
        self.model = None
        self.shap_explainer = None
        self.lime_explainer = None
        self.feature_names = ['CurrentStock', 'AvgDailySales', 'StockPercentage']
        self.training_data = None  # Keep for LIME
        
        # Paths
        self.model_path = 'models/rf_inventory_model.pkl'
        self.shap_explainer_path = 'models/shap_explainer.pkl'
        self.lime_explainer_path = 'models/lime_explainer.pkl'
        
        # Training metadata
        self.metadata = {
            'trained_at': None,
            'n_samples': 0,
            'n_features': len(self.feature_names),
            'mae': 0.0,
            'rmse': 0.0,
            'r2': 0.0,
            'feature_importance': {},
            'model_type': 'RandomForestRegressor'
        }
        
    def prepare_training_data(self) -> Optional[pd.DataFrame]:
        """
        Load and prepare training data from processor output
        Simulates historical sales patterns over 5 days
        """
        try:
            df = pd.read_csv('output/product_inventory_usage.csv')
            
            if len(df) < 10:
                logger.warning(f"Insufficient data: {len(df)} products (need >= 10)")
                return None
            
            # Simulate realistic inventory scenario
            np.random.seed(42)
            df['TotalUnitsSold'] = pd.to_numeric(df['TotalUnitsSold'], errors='coerce')
            df = df[df['TotalUnitsSold'] > 0]
            
            # Starting stock = sold + random buffer (50-200 units)
            df['StartingStock'] = df['TotalUnitsSold'] + np.random.randint(50, 200, size=len(df))
            df['CurrentStock'] = df['StartingStock'] - df['TotalUnitsSold']
            
            # Average daily sales over 5-day window
            df['AvgDailySales'] = df['TotalUnitsSold'] / 5.0
            
            # Stock percentage
            df['StockPercentage'] = (df['CurrentStock'] / df['StartingStock']) * 100
            
            # Target: Days to depletion (physics-based calculation with noise)
            df['DaysToDepletion'] = df.apply(
                lambda row: row['CurrentStock'] / row['AvgDailySales'] 
                if row['AvgDailySales'] > 0 else 999,
                axis=1
            )
            
            # Add realistic noise (+/- 2 days variation)
            noise = np.random.normal(0, 2, len(df))
            df['DaysToDepletion'] = (df['DaysToDepletion'] + noise).clip(lower=0)
            
            # Clean outliers
            df = df[df['DaysToDepletion'] < 500]
            df = df[df['AvgDailySales'] > 0]
            
            logger.info(f"✅ Prepared {len(df)} training samples with {len(self.feature_names)} features")
            return df
            
        except FileNotFoundError:
            logger.warning("product_inventory_usage.csv not found - waiting for streaming data")
            return None
        except Exception as e:
            logger.error(f"Error preparing data: {e}", exc_info=True)
            return None
    
    def train_model(self) -> bool:
        """
        Train Random Forest model with SHAP and LIME explainers
        """
        try:
            df = self.prepare_training_data()
            if df is None:
                return False
            
            # Features and target
            X = df[self.feature_names]
            y = df['DaysToDepletion']
            
            # Train-test split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Train Random Forest with optimized hyperparameters
            logger.info("🧠 Training Random Forest Regressor...")
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                max_features='sqrt',
                random_state=42,
                n_jobs=-1,
                verbose=0
            )
            self.model.fit(X_train, y_train)
            
            # Evaluate performance
            y_pred_train = self.model.predict(X_train)
            y_pred_test = self.model.predict(X_test)
            
            mae_train = mean_absolute_error(y_train, y_pred_train)
            mae_test = mean_absolute_error(y_test, y_pred_test)
            rmse_test = np.sqrt(mean_squared_error(y_test, y_pred_test))
            r2_train = r2_score(y_train, y_pred_train)
            r2_test = r2_score(y_test, y_pred_test)
            
            logger.info("=" * 70)
            logger.info("📊 MODEL PERFORMANCE METRICS")
            logger.info(f"   Train MAE: {mae_train:.2f} days | R²: {r2_train:.4f}")
            logger.info(f"   Test MAE:  {mae_test:.2f} days | R²: {r2_test:.4f}")
            logger.info(f"   Test RMSE: {rmse_test:.2f} days")
            logger.info("=" * 70)
            
            # Feature importance from Random Forest
            feature_importance = dict(zip(
                self.feature_names,
                self.model.feature_importances_
            ))
            logger.info("🔍 Feature Importance:")
            for feat, imp in sorted(feature_importance.items(), key=lambda x: x[1], reverse=True):
                logger.info(f"   {feat}: {imp:.4f}")
            
            # Create SHAP explainer (for global understanding)
            logger.info("🔍 Creating SHAP TreeExplainer...")
            self.shap_explainer = shap.TreeExplainer(self.model)
            
            # Create LIME explainer (for agent-specific decisions)
            logger.info("🔍 Creating LIME TabularExplainer...")
            self.lime_explainer = lime.lime_tabular.LimeTabularExplainer(
                training_data=X_train.values,
                feature_names=self.feature_names,
                mode='regression',
                verbose=False
            )
            
            # Store training data for LIME
            self.training_data = X_train
            
            # Update metadata
            self.metadata = {
                'trained_at': datetime.now().isoformat(),
                'n_samples': len(df),
                'n_features': len(self.feature_names),
                'mae': float(mae_test),
                'rmse': float(rmse_test),
                'r2': float(r2_test),
                'feature_importance': {k: float(v) for k, v in feature_importance.items()},
                'model_type': 'RandomForestRegressor',
                'hyperparameters': {
                    'n_estimators': 100,
                    'max_depth': 10,
                    'min_samples_split': 5,
                    'min_samples_leaf': 2
                }
            }
            
            # Save model and explainers
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.shap_explainer, self.shap_explainer_path)
            joblib.dump(self.lime_explainer, self.lime_explainer_path)
            
            logger.info("✅ Model training complete - all artifacts saved")
            return True
            
        except Exception as e:
            logger.error(f"❌ Training failed: {e}", exc_info=True)
            return False
    
    def load_model(self) -> bool:
        """Load pre-trained model and explainers"""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.shap_explainer = joblib.load(self.shap_explainer_path)
                self.lime_explainer = joblib.load(self.lime_explainer_path)
                logger.info("✅ Loaded pre-trained Random Forest model with explainers")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def predict(self, current_stock: int, avg_daily_sales: float) -> Dict:
        """
        Predict days to depletion with confidence and urgency
        """
        if self.model is None:
            raise ValueError("Model not trained")
        
        # Calculate stock percentage
        stock_percentage = 100.0
        if avg_daily_sales > 0:
            # Estimate starting stock from current patterns
            days_passed = 5  # 5-day window
            estimated_starting = current_stock + (avg_daily_sales * days_passed)
            stock_percentage = (current_stock / estimated_starting) * 100 if estimated_starting > 0 else 100
        
        X = pd.DataFrame([[current_stock, avg_daily_sales, stock_percentage]], 
                        columns=self.feature_names)
        
        # Predict
        days_pred = self.model.predict(X)[0]
        
        # Confidence: inverse of prediction variance across trees
        predictions_per_tree = [tree.predict(X)[0] for tree in self.model.estimators_]
        std_dev = np.std(predictions_per_tree)
        confidence = 1.0 / (1.0 + std_dev)  # Normalize to 0-1
        
        # Urgency classification
        if days_pred < 3:
            urgency = "CRITICAL"
            recommendation = "🚨 CRITICAL: Immediate reorder required!"
        elif days_pred < 7:
            urgency = "HIGH"
            recommendation = "⚠️  HIGH: Reorder within 24 hours"
        elif days_pred < 14:
            urgency = "MEDIUM"
            recommendation = "📊 MEDIUM: Plan reorder this week"
        elif days_pred < 30:
            urgency = "LOW"
            recommendation = "✅ LOW: Monitor and plan ahead"
        else:
            urgency = "NORMAL"
            recommendation = "✅ NORMAL: Stock sufficient"
        
        return {
            'predicted_days': float(days_pred),
            'confidence': float(confidence),
            'recommendation': recommendation,
            'urgency_level': urgency,
            'features_used': {
                'current_stock': current_stock,
                'avg_daily_sales': avg_daily_sales,
                'stock_percentage': stock_percentage
            }
        }
    
    def explain_with_shap(self, current_stock: int, avg_daily_sales: float, 
                          stock_percentage: float) -> Dict:
        """
        Generate SHAP explanation (for global model understanding)
        """
        if self.shap_explainer is None:
            raise ValueError("SHAP explainer not available")
        
        X = pd.DataFrame([[current_stock, avg_daily_sales, stock_percentage]], 
                        columns=self.feature_names)
        
        # Compute SHAP values
        shap_values = self.shap_explainer.shap_values(X)[0]
        base_value = self.shap_explainer.expected_value
        prediction = self.model.predict(X)[0]
        
        # Feature contributions
        contributions = dict(zip(self.feature_names, shap_values))
        
        # Generate human-readable explanation
        explanations = []
        for feature, value in sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True):
            if abs(value) > 0.5:
                direction = "extends" if value > 0 else "reduces"
                explanations.append(
                    f"{feature.replace('_', ' ')} {direction} depletion time by {abs(value):.1f} days"
                )
        
        explanation_text = "; ".join(explanations) if explanations else \
                          "All features have minimal impact on prediction"
        
        return {
            'explanation_type': 'SHAP',
            'feature_contributions': {k: float(v) for k, v in contributions.items()},
            'base_value': float(base_value),
            'prediction_value': float(prediction),
            'explanation_text': explanation_text,
            'feature_importance': self.metadata.get('feature_importance', {})
        }
    
    def explain_with_lime(self, current_stock: int, avg_daily_sales: float, 
                          stock_percentage: float, decision_type: str = "reorder") -> Dict:
        """
        Generate LIME explanation (for agent-specific decisions)
        LIME is used for local interpretability of individual reorder decisions
        """
        if self.lime_explainer is None:
            raise ValueError("LIME explainer not available")
        
        X = np.array([[current_stock, avg_daily_sales, stock_percentage]])
        
        # Generate LIME explanation
        exp = self.lime_explainer.explain_instance(
            X[0],
            self.model.predict,
            num_features=len(self.feature_names),
            num_samples=1000  # Number of perturbed samples
        )
        
        # Extract feature contributions from LIME
        lime_contributions = dict(exp.as_list())
        
        # Convert LIME format to readable format
        contributions = {}
        for key, value in lime_contributions.items():
            # Parse LIME's range format (e.g., "10.00 < CurrentStock <= 20.00")
            for feat in self.feature_names:
                if feat in key:
                    contributions[feat] = float(value)
                    break
        
        # Get prediction
        prediction = self.model.predict(X)[0]
        
        # Generate decision-specific rationale
        decision_rationale = self._generate_decision_rationale(
            contributions, current_stock, avg_daily_sales, prediction, decision_type
        )
        
        # Human-readable explanation
        explanations = []
        for feature, impact in sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True):
            direction = "increases" if impact > 0 else "decreases"
            explanations.append(
                f"{feature.replace('_', ' ')} {direction} urgency (impact: {abs(impact):.2f})"
            )
        
        explanation_text = "; ".join(explanations)
        
        return {
            'explanation_type': 'LIME',
            'feature_contributions': contributions,
            'base_value': float(prediction - sum(contributions.values())),
            'prediction_value': float(prediction),
            'explanation_text': explanation_text,
            'decision_rationale': decision_rationale,
            'decision_type': decision_type
        }
    
    def _generate_decision_rationale(self, contributions: Dict, current_stock: int,
                                    avg_daily_sales: float, predicted_days: float,
                                    decision_type: str) -> str:
        """
        Generate human-readable rationale for agent decisions
        """
        if decision_type == "reorder":
            if predicted_days < 3:
                return (f"REORDER IMMEDIATELY: With only {current_stock} units in stock "
                       f"and daily sales of {avg_daily_sales:.1f} units, stockout predicted "
                       f"in {predicted_days:.1f} days. The low current stock level is the "
                       f"primary driver of this critical situation.")
            elif predicted_days < 7:
                return (f"URGENT REORDER NEEDED: Current stock of {current_stock} units will "
                       f"deplete in {predicted_days:.1f} days given {avg_daily_sales:.1f} daily "
                       f"sales. High sales velocity requires prompt action to prevent stockout.")
            elif predicted_days < 14:
                return (f"PLAN REORDER: Stock level of {current_stock} units provides "
                       f"{predicted_days:.1f} days of coverage. Schedule reorder to maintain "
                       f"optimal inventory levels.")
            else:
                return (f"MONITOR: {current_stock} units provides {predicted_days:.1f} days "
                       f"of coverage. Current stock is adequate given {avg_daily_sales:.1f} "
                       f"daily sales rate.")
        
        elif decision_type == "urgency":
            most_impactful = max(contributions.items(), key=lambda x: abs(x[1]))
            return (f"Urgency determined primarily by {most_impactful[0]} "
                   f"(impact: {most_impactful[1]:.2f}). {predicted_days:.1f} days to depletion.")
        
        elif decision_type == "quantity":
            safety_days = 7
            target_days = 30
            safety_stock = int(avg_daily_sales * safety_days)
            target_stock = int(avg_daily_sales * target_days)
            reorder_qty = max(0, target_stock - current_stock)
            
            return (f"RECOMMENDED ORDER: {reorder_qty} units. This ensures {target_days}-day "
                   f"supply plus {safety_days}-day safety stock. Based on {avg_daily_sales:.1f} "
                   f"daily sales velocity.")
        
        return "Decision based on multi-factor analysis of inventory dynamics."


# Initialize service
ml_service = EnhancedInventoryMLService()


@app.on_event("startup")
async def startup_event():
    """Initialize ML service on startup"""
    logger.info("🚀 Starting Enhanced ML + XAI Service...")
    logger.info("📊 Features: Random Forest + SHAP + LIME")
    
    if not ml_service.load_model():
        logger.info("No pre-trained model found - will train on first request")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "LiveInsight+ Enhanced ML & XAI Service",
        "version": "2.0.0",
        "features": ["RandomForest", "SHAP", "LIME"],
        "status": "operational",
        "model_ready": ml_service.model is not None,
        "xai_ready": {
            "shap": ml_service.shap_explainer is not None,
            "lime": ml_service.lime_explainer is not None
        }
    }


@app.post("/train")
async def train_model():
    """Train/retrain the Random Forest model with both explainers"""
    logger.info("📥 Received training request")
    
    success = ml_service.train_model()
    
    if success:
        return {
            "status": "success",
            "message": "Random Forest model trained successfully",
            "metadata": ml_service.metadata
        }
    else:
        raise HTTPException(status_code=500, detail="Training failed - check logs")


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """Predict days to depletion for a product"""
    if ml_service.model is None:
        logger.info("Model not ready - training now...")
        if not ml_service.train_model():
            raise HTTPException(status_code=503, detail="Model training failed")
    
    try:
        result = ml_service.predict(request.current_stock, request.avg_daily_sales)
        
        return PredictionResponse(
            product=request.product,
            predicted_days_to_depletion=result['predicted_days'],
            confidence=result['confidence'],
            recommendation=result['recommendation'],
            urgency_level=result['urgency_level']
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain/shap", response_model=ExplanationResponse)
async def explain_shap(request: SHAPExplanationRequest):
    """
    Generate SHAP explanation (for global model understanding)
    Used for: model validation, feature importance, debugging
    """
    if ml_service.shap_explainer is None:
        raise HTTPException(status_code=503, detail="SHAP explainer not available")
    
    try:
        # Load product data
        df = pd.read_csv('output/product_inventory_usage.csv')
        product_data = df[df['Product'] == request.product]
        
        if product_data.empty:
            raise HTTPException(status_code=404, detail=f"Product '{request.product}' not found")
        
        # Reconstruct features
        row = product_data.iloc[0]
        total_sold = float(row['TotalUnitsSold'])
        starting_stock = total_sold + np.random.randint(50, 200)
        current_stock = starting_stock - total_sold
        avg_daily_sales = total_sold / 5.0
        stock_percentage = (current_stock / starting_stock) * 100
        
        # Get SHAP explanation
        explanation = ml_service.explain_with_shap(
            current_stock, avg_daily_sales, stock_percentage
        )
        
        # Save explanation
        output_file = f'output/xai/shap/{request.product.replace(" ", "_")}_shap.json'
        with open(output_file, 'w') as f:
            json.dump(explanation, f, indent=2)
        
        return ExplanationResponse(
            product=request.product,
            explanation_type="SHAP",
            feature_contributions=explanation['feature_contributions'],
            base_value=explanation['base_value'],
            prediction_value=explanation['prediction_value'],
            explanation_text=explanation['explanation_text']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"SHAP explanation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain/lime", response_model=ExplanationResponse)
async def explain_lime(request: LIMEExplanationRequest):
    """
    Generate LIME explanation (for agent-specific decisions)
    Used for: reorder justification, human approval workflow, agent transparency
    """
    if ml_service.lime_explainer is None:
        raise HTTPException(status_code=503, detail="LIME explainer not available")
    
    try:
        # Load product data
        df = pd.read_csv('output/product_inventory_usage.csv')
        product_data = df[df['Product'] == request.product]
        
        if product_data.empty:
            raise HTTPException(status_code=404, detail=f"Product '{request.product}' not found")
        
        # Reconstruct features
        row = product_data.iloc[0]
        total_sold = float(row['TotalUnitsSold'])
        starting_stock = total_sold + np.random.randint(50, 200)
        current_stock = starting_stock - total_sold
        avg_daily_sales = total_sold / 5.0
        stock_percentage = (current_stock / starting_stock) * 100
        
        # Get LIME explanation
        explanation = ml_service.explain_with_lime(
            current_stock, avg_daily_sales, stock_percentage, request.decision_type
        )
        
        # Save explanation
        output_file = f'output/xai/lime/{request.product.replace(" ", "_")}_lime_{request.decision_type}.json'
        with open(output_file, 'w') as f:
            json.dump(explanation, f, indent=2)
        
        return ExplanationResponse(
            product=request.product,
            explanation_type="LIME",
            feature_contributions=explanation['feature_contributions'],
            base_value=explanation['base_value'],
            prediction_value=explanation['prediction_value'],
            explanation_text=explanation['explanation_text'],
            decision_rationale=explanation['decision_rationale']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"LIME explanation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/model/info")
async def model_info():
    """Get model information and performance metrics"""
    if ml_service.model is None:
        raise HTTPException(status_code=503, detail="Model not trained")
    
    return {
        "model_type": "RandomForestRegressor",
        "metadata": ml_service.metadata,
        "explainers": {
            "shap": ml_service.shap_explainer is not None,
            "lime": ml_service.lime_explainer is not None
        },
        "features": ml_service.feature_names
    }


@app.post("/batch-predict")
async def batch_predict():
    """Run predictions for all products in inventory"""
    if ml_service.model is None:
        logger.info("Model not ready - training now...")
        if not ml_service.train_model():
            raise HTTPException(status_code=503, detail="Model training failed")
    
    try:
        df = pd.read_csv('output/product_inventory_usage.csv')
        predictions = []
        
        for _, row in df.iterrows():
            product = row['Product']
            total_sold = float(row['TotalUnitsSold'])
            
            # Simulate current inventory
            np.random.seed(hash(product) % (2**32))
            starting_stock = total_sold + np.random.randint(50, 200)
            current_stock = starting_stock - total_sold
            avg_daily_sales = total_sold / 5.0
            
            if avg_daily_sales <= 0:
                continue
            
            result = ml_service.predict(current_stock, avg_daily_sales)
            
            predictions.append({
                'Product': product,
                'CurrentStock': current_stock,
                'AvgDailySales': avg_daily_sales,
                'PredictedDaysToDepletion': result['predicted_days'],
                'Confidence': result['confidence'],
                'Recommendation': result['recommendation'],
                'UrgencyLevel': result['urgency_level'],
                'Timestamp': datetime.now().isoformat()
            })
        
        # Save to CSV
        pred_df = pd.DataFrame(predictions)
        pred_df.to_csv('output/predictions.csv', index=False)
        
        logger.info(f"✅ Batch predictions complete: {len(predictions)} products")
        
        return {
            "status": "success",
            "products_predicted": len(predictions),
            "output_file": "output/predictions.csv"
        }
        
    except Exception as e:
        logger.error(f"Batch prediction error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """Run ML service"""
    logger.info("🚀 Starting Enhanced ML + XAI Service on port 8000")
    logger.info("📊 Algorithms: Random Forest + SHAP + LIME")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")


if __name__ == "__main__":
    main()
