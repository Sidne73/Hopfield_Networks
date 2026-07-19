"""Interactive Streamlit front end for the four-qubit QHN simulation."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from qhn_simulator import MEMORIES, get_memory, simulate_fidelity


st.set_page_config(page_title="4-qubit quantum associative memory", layout="wide")

st.title("4-qubit thermal quantum associative memory")
st.markdown(
    r"""
Choose a pure stored state, including states with quantum coherence and
multipartite entanglement. Each memory is the unique ground state of
$H=-J\sum_{\mu=1}^{4}K_\mu$, where the commuting Pauli stabilizers $K_\mu$
identify that state. An engineered thermal bath retrieves the memory, while an
independent ambient bath causes computational-basis relaxation and dephasing.
"""
)

with st.sidebar:
    st.header("Simulation controls")
    labels_to_keys = {memory.label: key for key, memory in MEMORIES.items()}
    selected_label = st.selectbox("Stored pure state", tuple(labels_to_keys))
    memory_key = labels_to_keys[selected_label]
    beta = st.slider(
        "Engineered inverse temperature βc",
        min_value=0.0,
        max_value=6.0,
        value=2.0,
        step=0.1,
        help="Temperature of the engineered memory-retrieval bath.",
    )
    beta_ambient = st.slider(
        "Ambient inverse temperature βa",
        min_value=0.0,
        max_value=6.0,
        value=1.0,
        step=0.1,
        help=(
            "Controls ambient excitation versus relaxation. Pure dephasing "
            "itself is a zero-frequency process and has no temperature."
        ),
    )
    ambient_relaxation_rate = st.slider(
        "Ambient relaxation rate κ1/γ",
        min_value=0.0,
        max_value=0.5,
        value=0.05,
        step=0.01,
        help="Strength of local |1>→|0> and |0>→|1> processes.",
    )
    ambient_dephasing_rate = st.slider(
        "Ambient dephasing rate κφ/γ",
        min_value=0.0,
        max_value=0.5,
        value=0.05,
        step=0.01,
        help="Strength of independent computational-basis Z dephasing.",
    )
    initial_label = st.radio(
        "Random initial states",
        ("Haar-random pure", "Ginibre random density matrices"),
        help="Both choices are Hermitian, positive semidefinite, and trace one.",
    )
    seed = st.number_input("Random seed", min_value=0, value=7, step=1)

kind = "pure" if initial_label == "Haar-random pure" else "mixed"
memory = get_memory(memory_key)
result = simulate_fidelity(
    beta,
    memory_key=memory_key,
    beta_ambient=beta_ambient,
    ambient_relaxation_rate=ambient_relaxation_rate,
    ambient_dephasing_rate=ambient_dephasing_rate,
    initial_kind=kind,
    seed=int(seed),
)

st.markdown(f"**Selected memory:** ${memory.ket_label}$ — {memory.description}")

figure = go.Figure()
for trajectory in range(result.fidelities.shape[1]):
    figure.add_trace(
        go.Scatter(
            x=result.times,
            y=result.fidelities[:, trajectory],
            mode="lines",
            name=f"Initial state {trajectory + 1}",
            line={"width": 1.8},
            hovertemplate="t=%{x:.2f}<br>F=%{y:.5f}<extra>%{fullData.name}</extra>",
        )
    )
figure.add_hline(
    y=result.equilibrium_fidelity,
    line_dash="dash",
    line_width=2,
    annotation_text="Total steady state",
    annotation_position="top right",
)
figure.add_hline(
    y=result.control_gibbs_fidelity,
    line_dash="dot",
    line_width=1,
    annotation_text="Engineered bath alone",
    annotation_position="bottom right",
)
figure.update_layout(
    xaxis_title="Time (1/γ)",
    yaxis_title="Stored-state fidelity",
    yaxis={"range": [0.0, 1.0]},
    legend_title_text="Random initial state",
    hovermode="x unified",
    margin={"l": 20, "r": 20, "t": 20, "b": 20},
)
st.plotly_chart(figure, use_container_width=True)

col1, col2, col3 = st.columns(3)
col1.metric("Total steady-state fidelity", f"{result.equilibrium_fidelity:.4f}")
col2.metric("Engineered-bath Gibbs fidelity", f"{result.control_gibbs_fidelity:.4f}")
col3.metric("Mean fidelity at t=8/γ", f"{result.fidelities[-1].mean():.4f}")

with st.expander("Model and numerical details"):
    stabilizer_text = ", ".join(
        ("" if sign > 0 else "−") + label for sign, label in memory.stabilizers
    )
    st.markdown(
        rf"""
The four stabilizers for this memory are ${stabilizer_text}$. For every local
Pauli coupling $S\in\{{X_i,Y_i,Z_i\}}$ and energy change $\Delta$, the bath
uses

$$A_S(\Delta)=\sum_{{E_f-E_i=\Delta}}\Pi_{{E_f}}S\Pi_{{E_i}},\qquad
L_S(\Delta)=\sqrt{{\frac{{\gamma}}{{1+e^{{\beta\Delta}}}}}}A_S(\Delta).$$

The ratio of a transition rate to its reverse is $e^{{-\beta\Delta}}$, so the
engineered bath alone has stationary state
$\rho_c=e^{{-\beta_c H}}/Z_c$. The ambient bath adds
$L_{{i,-}}=\sqrt{{\kappa_1/(1+e^{{-\beta_a\omega}})}}\,\sigma_i^-$,
$L_{{i,+}}=\sqrt{{\kappa_1/(1+e^{{+\beta_a\omega}})}}\,\sigma_i^+$, and
$L_{{i,\phi}}=\sqrt{{\kappa_\phi}}Z_i$, with $\omega=1$. Because the two
baths generally prefer different states, their sum reaches a nonequilibrium
steady state rather than a Gibbs state at a single temperature. The program
propagates the complete $16\times16$ density matrix, including all coherences.
"""
    )
    st.write("Hamiltonian eigenenergies:", result.energies.round(4).tolist())
    st.markdown("See `SIMULATION_DETAILS.md` for a self-contained derivation.")
