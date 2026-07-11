# Quantum and Classical Hopfield Networks

This repository implements, simulates, and mathematically documents discrete Hopfield Networks. It compares the classical **Hebbian Learning Rule** (one-shot outer-product correlation learning) with the iterative **Delta Learning Rule** (error-correction optimization) on a highly correlated subset of the MNIST dataset.

---

## 📁 Repository Structure

```
quantum_hopfield_networks/
├── .gitignore
├── README.md
└── classical_hopfield_networks/
    ├── train_hopfield.py      # Main python script to run training & evaluations
    ├── model/
    │   ├── model.tex          # LaTeX document containing mathematical exposition
    │   └── model.pdf          # Compiled mathematical document (git-ignored)
    └── plots/                 # Saved visualization artifacts (git-ignored)
        ├── learning_curve.png # Retrieval accuracy comparison plot
        └── mnist_reconstruction.png # Multi-digit reconstruction grid
```

---

## 🧠 Hopfield Network Theory

A Hopfield Network is a recurrent neural network with symmetric weights ($W_{ij} = W_{ji}$) and no self-connections ($W_{ii} = 0$). Neurons take bipolar values $S_i \in \{-1, 1\}$, and the network dynamics evolve synchronously to minimize an Energy function:
$$E = -\frac{1}{2} \sum_{i,j} W_{ij} S_i S_j$$

### 1. Hebbian Learning (One-Shot)
The weights are configured directly from $M$ prototype vectors $\mathbf{\xi}^{\mu}$:
$$W_{ij} = \frac{1}{N} \sum_{\mu=1}^M \xi_i^{\mu} \xi_j^{\mu} \quad (i \neq j)$$
- **Pros**: Fast, single-pass calculation.
- **Cons**: Severe capacity limits ($\approx 0.138 N$) due to crosstalk. It fails to retrieve highly overlapping, correlated patterns (such as MNIST digits).
- **Epochs**: Since repeating training patterns just scales the weight matrix $\mathbf{W}$ by a constant factor, it has no effect on the activation signs ($\text{sgn}$). Hence, accuracy remains flat across multiple presentations.

### 2. Delta Learning Rule (Iterative Error-Correction)
To decouple correlated patterns, the weights are adjusted iteratively over multiple training epochs. For each pattern, we evaluate the prediction error $\mathbf{e}^{\mu} = \mathbf{\xi}^{\mu} - \mathbf{W}\mathbf{\xi}^{\mu}$:
$$\mathbf{W} \leftarrow \mathbf{W} + \frac{\eta}{N} \left( \mathbf{e}^{\mu} (\mathbf{\xi}^{\mu})^T + \mathbf{\xi}^{\mu} (\mathbf{e}^{\mu})^T \right) \quad (W_{ii} = 0)$$
- **Pros**: Resolves crosstalk, allowing storage of highly correlated patterns.
- **Cons**: Iterative process, requires tuning of epochs and learning rate ($\eta$).

---

## 📊 Results

When storing all 10 MNIST digits (correlated patterns):
- **Hebbian Learning** exhibits a flat retrieval accuracy of **$0.7714$** because the overlapping representations confuse the network.
- **Delta Learning** starts at Hebbian accuracy in epoch 1 and rises to **$> 0.94$** within 30 epochs as the error-correction updates establish deep, separate basins of attraction.

### Retrieval Accuracy Curve
![Comparative Learning Curve](classical_hopfield_networks/plots/learning_curve.png)

### Digit Reconstructions
![Reconstruction Grid](classical_hopfield_networks/plots/mnist_reconstruction.png)

---

## 🚀 Getting Started

### Prerequisites
Make sure you have a Python environment with `numpy`, `matplotlib`, and `scikit-learn` installed. If you are using Anaconda, these packages are pre-installed.

### Running the Python Script
Navigate to the script directory and execute it using Python:
```bash
cd classical_hopfield_networks
python train_hopfield.py
```
The script will:
1. Download a subset of the MNIST dataset.
2. Evaluate the Hebbian baseline.
3. Train the network using Delta learning for 30 epochs.
4. Save the results in `classical_hopfield_networks/plots/`.

### Compiling the LaTeX Exposition
To compile the mathematical exposition:
```bash
cd classical_hopfield_networks/model
pdflatex model.tex
```
*(Run `pdflatex` twice to update table of contents and internal references).*
