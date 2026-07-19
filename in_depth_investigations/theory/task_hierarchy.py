"""Generate the conceptual task hierarchy used as the manuscript overview."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch


HERE = Path(__file__).resolve().parent


def rounded_box(axis, xy, width, height, text, edge, face, fontsize=11):
    patch = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.025,rounding_size=0.04",
        linewidth=1.7,
        edgecolor=edge,
        facecolor=face,
    )
    axis.add_patch(patch)
    axis.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
    )


def arrow(axis, start, end, color="#4D4D4D", style="-|>"):
    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle=style,
            mutation_scale=14,
            linewidth=1.5,
            color=color,
            connectionstyle="arc3,rad=0.0",
        )
    )


def main():
    colors = {
        "blue": "#0072B2",
        "orange": "#D55E00",
        "green": "#009E73",
        "purple": "#7B61A8",
        "light_blue": "#E5F2FA",
        "light_orange": "#FBECE5",
        "light_green": "#E5F5F0",
        "light_purple": "#F0ECF6",
        "grey": "#666666",
    }

    figure, axes = plt.subplots(1, 3, figsize=(14.5, 4.2), constrained_layout=True)

    # Task 1: classical labels.
    axis = axes[0]
    axis.set_title("1. Associative-label recall", fontweight="bold", pad=12)
    for center, color, label in [
        ((0.20, 0.68), colors["blue"], "corrupted cues A"),
        ((0.20, 0.28), colors["orange"], "corrupted cues B"),
    ]:
        for dx, dy in [(-0.06, 0.01), (0.02, 0.06), (0.06, -0.04), (-0.01, -0.06)]:
            axis.add_patch(Circle((center[0] + dx, center[1] + dy), 0.022, color=color, alpha=0.65))
        axis.text(center[0], center[1] + 0.14, label, ha="center", fontsize=10)
    rounded_box(axis, (0.64, 0.59), 0.24, 0.18, "label A", colors["blue"], colors["light_blue"])
    rounded_box(axis, (0.64, 0.19), 0.24, 0.18, "label B", colors["orange"], colors["light_orange"])
    arrow(axis, (0.31, 0.68), (0.63, 0.68), colors["blue"])
    arrow(axis, (0.31, 0.28), (0.63, 0.28), colors["orange"])
    axis.text(0.50, 0.48, "basin contraction", ha="center", fontsize=10, color=colors["grey"])
    axis.text(0.50, 0.05, "tested: improved", ha="center", color=colors["green"], fontweight="bold")

    # Task 2: retain selected nonclassical patterns.
    axis = axes[1]
    axis.set_title("2. Selected quantum-pattern retention", fontweight="bold", pad=12)
    rounded_box(axis, (0.08, 0.60), 0.30, 0.19, r"$|C_A\rangle$", colors["blue"], colors["light_blue"], 13)
    rounded_box(axis, (0.08, 0.22), 0.30, 0.19, r"$|C_B\rangle$", colors["orange"], colors["light_orange"], 13)
    rounded_box(axis, (0.60, 0.42), 0.31, 0.19, "same parity\ncontroller", colors["green"], colors["light_green"])
    arrow(axis, (0.39, 0.69), (0.60, 0.55), colors["blue"])
    arrow(axis, (0.39, 0.31), (0.60, 0.47), colors["orange"])
    axis.text(0.50, 0.05, "tested: populations improved", ha="center", color=colors["green"], fontweight="bold")

    # Task 3: identity channel over the span, including a reference.
    axis = axes[2]
    axis.set_title(r"3. Identity-channel storage on $\mathcal{M}$", fontweight="bold", pad=12)
    rounded_box(axis, (0.06, 0.40), 0.20, 0.20, "reference\nR", colors["purple"], colors["light_purple"])
    rounded_box(
        axis,
        (0.40, 0.33),
        0.45,
        0.34,
        r"memory span $\mathcal{M}$" + "\n" + r"diagonals + $|C_A\rangle\langle C_B|$",
        colors["blue"],
        colors["light_blue"],
    )
    arrow(axis, (0.26, 0.50), (0.40, 0.50), colors["purple"], style="<->")
    axis.text(0.33, 0.61, "entanglement", ha="center", fontsize=9, color=colors["grey"])
    axis.text(0.50, 0.15, "parity feedback", ha="center", fontsize=10)
    axis.text(0.50, 0.05, "tested: coherence not protected", ha="center", color=colors["orange"], fontweight="bold")

    for index, axis in enumerate(axes):
        axis.set_xlim(0, 1)
        axis.set_ylim(0, 1)
        axis.axis("off")
        if index < 2:
            arrow(axis, (0.95, 0.50), (1.03, 0.50), colors["grey"])

    figure.suptitle(
        "Three nested claims require progressively stronger evidence",
        fontsize=15,
        fontweight="bold",
    )
    figure.savefig(HERE / "task-hierarchy.png", dpi=220, bbox_inches="tight")
    plt.close(figure)


if __name__ == "__main__":
    main()
