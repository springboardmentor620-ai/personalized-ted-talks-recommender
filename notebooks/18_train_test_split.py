
import numpy as np
import pandas as pd
from scipy.sparse import load_npz, lil_matrix, csr_matrix

# Load user-item interaction matrix
matrix = load_npz("data/processed/user_item_matrix.npz")

print("Original Matrix Shape:", matrix.shape)
print("Total Interactions:", matrix.nnz)

# Convert to CSR format
matrix = matrix.tocsr()

# Create empty training and testing matrices
train_matrix = lil_matrix(matrix.shape, dtype=np.int8)
test_matrix = lil_matrix(matrix.shape, dtype=np.int8)

rng = np.random.default_rng(42)

# Split interactions user by user
for user_index in range(matrix.shape[0]):

    start = matrix.indptr[user_index]
    end = matrix.indptr[user_index + 1]

    talk_indices = matrix.indices[start:end]

    # Shuffle the user's favourite talks
    talk_indices = rng.permutation(talk_indices)

    # Keep at least one interaction in training
    if len(talk_indices) >= 2:
        test_count = max(1, int(len(talk_indices) * 0.2))
        test_count = min(test_count, len(talk_indices) - 1)

        test_talks = talk_indices[:test_count]
        train_talks = talk_indices[test_count:]
    else:
        train_talks = talk_indices
        test_talks = []

    train_matrix[user_index, train_talks] = 1
    test_matrix[user_index, test_talks] = 1

# Convert to CSR
train_matrix = train_matrix.tocsr()
test_matrix = test_matrix.tocsr()

print("\nTRAINING MATRIX")
print("Shape:", train_matrix.shape)
print("Interactions:", train_matrix.nnz)

print("\nTESTING MATRIX")
print("Shape:", test_matrix.shape)
print("Interactions:", test_matrix.nnz)

print("\nTotal after split:",
      train_matrix.nnz + test_matrix.nnz)

# Save matrices
from scipy.sparse import save_npz

save_npz("data/processed/train_matrix.npz", train_matrix)
save_npz("data/processed/test_matrix.npz", test_matrix)

print("\nTraining and testing matrices saved successfully!")
