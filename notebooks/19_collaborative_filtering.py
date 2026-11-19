
import numpy as np
import joblib
import os

from scipy.sparse import load_npz
from sklearn.decomposition import TruncatedSVD

# 1. Load training and testing matrices
train_matrix = load_npz(
    "data/processed/train_matrix.npz"
)

test_matrix = load_npz(
    "data/processed/test_matrix.npz"
)

print("Training Matrix:", train_matrix.shape)
print("Testing Matrix:", test_matrix.shape)

# 2. Initialize Truncated SVD
svd_model = TruncatedSVD(
    n_components=50,
    n_iter=10,
    random_state=42
)

# 3. Train the model using training interactions
user_factors = svd_model.fit_transform(train_matrix)

# 4. Extract item factors
item_factors = svd_model.components_.T

# 5. Generate predicted preference scores
predicted_scores = user_factors @ item_factors.T

print("\nCOLLABORATIVE FILTERING RESULTS")

print("User Factors Shape:", user_factors.shape)
print("Item Factors Shape:", item_factors.shape)
print("Predicted Scores Shape:", predicted_scores.shape)

print(
    "Explained Variance Ratio:",
    round(svd_model.explained_variance_ratio_.sum(), 4)
)

# 6. Save trained model
os.makedirs("models", exist_ok=True)

joblib.dump(
    svd_model,
    "models/collaborative_svd_model.pkl"
)

np.save(
    "models/user_factors.npy",
    user_factors
)

np.save(
    "models/item_factors.npy",
    item_factors
)

print("\nCollaborative filtering model saved successfully!")
