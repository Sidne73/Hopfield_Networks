import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_openml

# ==========================================
# 1. LOAD AND PREPROCESS MNIST SUBSET
# ==========================================
print("Fetching MNIST dataset (this may take a moment)...")
# Fetching a small slice or using parser='auto' for speed
mnist = fetch_openml('mnist_784', version=1, as_frame=False, parser='auto')
X, y = mnist.data, mnist.target.astype(int)

# Pick first occurrence of digits 0 through 9 to have a challenging set
selected_digits = list(range(10))
patterns = []

for digit in selected_digits:
    idx = np.where(y == digit)[0][0]  # Take the first occurrence
    patterns.append(X[idx])

patterns = np.array(patterns)

# Hopfield networks require bipolar/binary patterns (-1 and 1)
# MNIST pixels range 0-255; threshold at the midpoint
patterns = np.where(patterns > 127, 1, -1)


# ==========================================
# 2. HOPFIELD NETWORK CLASS
# ==========================================
class HopfieldNetwork:
    def __init__(self, num_neurons):
        self.num_neurons = num_neurons
        # Initialize weights to zeros
        self.W = np.zeros((num_neurons, num_neurons))

    def train_hebbian(self, data):
        """
        Trains the network using the classical Hebbian learning rule.
        """
        self.W = np.zeros((self.num_neurons, self.num_neurons))
        num_patterns = data.shape[0]
        for p in data:
            self.W += np.outer(p, p)
        np.fill_diagonal(self.W, 0)
        self.W /= num_patterns

    def train_delta(self, data, lr=0.1, epochs=30, test_corrupted_patterns=None):
        """
        Trains the network using the Delta (error-correction) learning rule
        and tracks reconstruction accuracy after each epoch.
        """
        self.W = np.zeros((self.num_neurons, self.num_neurons))
        N = self.num_neurons
        history = []
        
        for epoch in range(epochs):
            # One training epoch: update weights for each pattern
            for p in data:
                h = np.dot(self.W, p)
                e = p - h
                # Symmetric update to maintain W_ij = W_ji
                dW = (lr / N) * (np.outer(e, p) + np.outer(p, e))
                self.W += dW
                np.fill_diagonal(self.W, 0)
            
            # Evaluate reconstruction accuracy on the test patterns if provided
            if test_corrupted_patterns is not None:
                accuracies = []
                for orig, corr in zip(data, test_corrupted_patterns):
                    recovered = self.predict(corr, steps=5)
                    acc = np.dot(recovered, orig) / N
                    accuracies.append(acc)
                avg_acc = np.mean(accuracies)
                history.append(avg_acc)
                print(f"Epoch {epoch+1:02d}/{epochs} | Average Reconstruction Accuracy: {avg_acc:.4f}")
            else:
                history.append(0.0)
                
        return history

    def predict(self, initial_state, steps=5):
        """
        Runs synchronous updates to converge the network to a stored memory.
        """
        state = initial_state.copy()
        for _ in range(steps):
            raw_input = np.dot(self.W, state)
            state = np.sign(raw_input)
            state[state == 0] = 1 
        return state


# ==========================================
# 3. SETUP EXPERIMENT & EVALUATE HEBBIAN AND DELTA
# ==========================================
n_neurons = patterns.shape[1]

# Generate noisy test patterns (40% noise) with a fixed seed for consistency
np.random.seed(42)
corrupted_patterns = []
for p in patterns:
    noise_mask = np.random.choice([1, -1], size=p.shape, p=[0.6, 0.4])
    corrupted_patterns.append(p * noise_mask)
corrupted_patterns = np.array(corrupted_patterns)

# A. Train & Evaluate Hebbian (Baseline)
print("Evaluating Hebbian learning baseline...")
hebbian_net = HopfieldNetwork(num_neurons=n_neurons)
hebbian_net.train_hebbian(patterns)
hebbian_accuracies = []
for orig, corr in zip(patterns, corrupted_patterns):
    recovered = hebbian_net.predict(corr, steps=5)
    acc = np.dot(recovered, orig) / n_neurons
    hebbian_accuracies.append(acc)
avg_hebbian_accuracy = np.mean(hebbian_accuracies)
print(f"Hebbian Average Retrieval Accuracy: {avg_hebbian_accuracy:.4f}")

# B. Train & Evaluate Delta Learning over Epochs
epochs = 30
lr = 0.2
print(f"Training Hopfield Network using Delta rule for {epochs} epochs...")
delta_net = HopfieldNetwork(num_neurons=n_neurons)
delta_accuracy_history = delta_net.train_delta(patterns, lr=lr, epochs=epochs, test_corrupted_patterns=corrupted_patterns)


# ==========================================
# 4. RECOVERY TEST VISUALIZATION FOR MULTIPLE DIGITS
# ==========================================
# We will show digit 0, 1, 2 (rows) and original, corrupted, reconstructed (columns)
digits_to_plot = [0, 1, 2]
fig, axes = plt.subplots(len(digits_to_plot), 3, figsize=(9, 9))

for row_idx, digit in enumerate(digits_to_plot):
    orig = patterns[digit]
    corr = corrupted_patterns[digit]
    
    # Delta reconstructed
    rec_delta = delta_net.predict(corr, steps=10)
    
    # Row content
    axes[row_idx, 0].imshow(orig.reshape(28, 28), cmap='gray')
    axes[row_idx, 0].axis('off')
    if row_idx == 0:
        axes[row_idx, 0].set_title("Original Stored")
        
    axes[row_idx, 1].imshow(corr.reshape(28, 28), cmap='gray')
    axes[row_idx, 1].axis('off')
    if row_idx == 0:
        axes[row_idx, 1].set_title("Corrupted (40% Noise)")
        
    axes[row_idx, 2].imshow(rec_delta.reshape(28, 28), cmap='gray')
    axes[row_idx, 2].axis('off')
    if row_idx == 0:
        axes[row_idx, 2].set_title("Delta Reconstructed")

plt.tight_layout()

script_dir = os.path.dirname(os.path.abspath(__file__))
plots_dir = os.path.join(script_dir, "plots")
os.makedirs(plots_dir, exist_ok=True)

reconstruction_plot_path = os.path.join(plots_dir, "mnist_reconstruction.png")
plt.savefig(reconstruction_plot_path, dpi=150)
plt.close()
print(f"Reconstruction grid saved to {reconstruction_plot_path}")


# ==========================================
# 5. COMPARATIVE ACCURACY VS EPOCHS PLOT
# ==========================================
plt.figure(figsize=(7, 5))
# Plot Delta history
plt.plot(range(1, epochs + 1), delta_accuracy_history, marker='o', color='purple', linewidth=2, label='Delta Learning Rule')
# Plot Hebbian baseline as a flat horizontal line
plt.axhline(y=avg_hebbian_accuracy, color='gray', linestyle='--', linewidth=2, label=f'Hebbian Baseline ({avg_hebbian_accuracy:.4f})')

plt.title("Comparative Hopfield Network Accuracy vs. Training Epochs")
plt.xlabel("Training Epochs")
plt.ylabel("Normalized Dot Product (Accuracy)")
plt.legend(loc='lower right')
plt.grid(True, linestyle='--', alpha=0.6)
plt.ylim(0.4, 1.05)

learning_curve_path = os.path.join(plots_dir, "learning_curve.png")
plt.savefig(learning_curve_path, dpi=150)
plt.close()
print(f"Learning curve plot saved to {learning_curve_path}")
