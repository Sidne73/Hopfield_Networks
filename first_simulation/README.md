# Four-qubit thermal quantum Hopfield network

This project simulates a four-qubit quantum associative-memory Hamiltonian with
a selectable pure stored state. Available choices include the original
sigma-z pattern and coherent, entangled cat, GHZ, and cluster states.

```text
xi = (+1, +1, -1, -1)  <->  |0011>
```

An engineered energy-resolved Lindblad bath at inverse temperature beta_c is
built from local X, Y, and Z couplings. An independent ambient bath adds
computational-basis thermal relaxation at beta_a and pure Z dephasing. Eight
random initial density matrices are evolved in full, including their
coherences, and their stored-state fidelities are plotted separately.

## Run the interactive simulation

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Use **Engineered inverse temperature beta_c** and **Ambient inverse temperature
beta_a** to set the two bath temperatures. The ambient relaxation and
computational-basis dephasing rates have independent controls. Pure dephasing
has no intrinsic temperature; beta_a controls the ambient excitation versus
relaxation ratio. The same random seed is retained while controls change,
making the trajectories directly comparable.

## Documentation

See [SIMULATION_DETAILS.md](SIMULATION_DETAILS.md) for a self-contained account
of Hopfield memories, stabilizer Hamiltonians, the two Lindblad dissipators,
random density-matrix generation, the nonequilibrium steady-state derivation,
exact numerical comparisons, and example plots.

## Command-line smoke run and tests

```powershell
python qhn_simulator.py
python generate_figures.py
pytest -q
```
