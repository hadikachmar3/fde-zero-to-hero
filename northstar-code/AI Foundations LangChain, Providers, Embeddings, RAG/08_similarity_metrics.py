# Setup: one small calculation, then three separate graphs.
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from logger import Logger
from matplotlib.patches import Arc


def cosine_similarity(u, v):
    # For nonzero vectors: 1 = same direction, 0 = perpendicular, -1 = opposite.
    return np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))


# Dark graphs for the VS Code Interactive Window.
BACKGROUND, TEXT, MUTED, GRID = "#191919", "#efefef", "#b3b3b3", "#383838"
BLUE, TEAL, ORANGE, GRAY = "#53a7ff", "#39c9a5", "#ffab66", "#78879a"
plt.rcParams.update(
    {
        "figure.facecolor": BACKGROUND,
        "axes.facecolor": BACKGROUND,
        "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED,
        "axes.titlepad": 18,
        "grid.color": GRID,
        "text.color": TEXT,
        "xtick.color": MUTED,
        "ytick.color": TEXT,
        "font.size": 12,
        "figure.dpi": 130,
    }
)

# Hand-picked numbers to explain geometry. These are NOT our text embeddings.
a = np.array([1, 1])  # reference vector: always blue
b = np.array([3, 3])  # same direction as a, three times as long
c = np.array([1, -1])  # 90 degrees away from a
pairs = [(b, "b", TEAL), (c, "c", ORANGE)]


def draw_pair(ax, other, name, color):
    # Only drawing: every panel uses the same coordinates and reference arrow.
    # Draw the longer arrow wider so a stays visible on top of b.
    for vector, label, arrow_color, width, offset in (
        (other, name, color, 0.025, (10, 0)),
        (a, "a", BLUE, 0.013, (-80, 12)),
    ):
        ax.quiver(
            0, 0, vector[0], vector[1], angles="xy", scale_units="xy",
            scale=1, color=arrow_color, width=width, zorder=3,
        )
        ax.annotate(
            f"{label} = ({vector[0]}, {vector[1]})", vector, xytext=offset,
            textcoords="offset points", color=arrow_color, fontweight="bold",
        )
    ax.set(xlim=(-0.6, 4.4), ylim=(-1.6, 3.8), xlabel="x", ylabel="y")
    ax.set_aspect("equal")
    ax.set_xticks([0, 1, 2, 3])
    ax.set_yticks([-1, 0, 1, 2, 3])
    ax.set_axisbelow(True)
    ax.grid(alpha=0.6)
    ax.axhline(0, color=GRID)
    ax.axvline(0, color=GRID)
    ax.spines[["top", "right"]].set_visible(False)


# 1. Cosine similarity: compare directions. Higher = closer.
Logger.section("1. TOY VECTORS: COSINE SIMILARITY")
fig, axes = plt.subplots(1, 2, figsize=(12, 6.8))
fig.subplots_adjust(left=0.07, right=0.97, top=0.76, bottom=0.29, wspace=0.28)
fig.suptitle("1. Toy vectors: cosine similarity", fontsize=19, fontweight="bold")
fig.text(
    0.5, 0.87, "Hand-picked 2D numbers, with different lengths\n"
    "similarity = dot(a, v) / (length(a) × length(v))", ha="center", linespacing=1.5,
)

for ax, (vector, name, color), angle in zip(axes, pairs, [0, 90]):
    draw_pair(ax, vector, name, color)
    score = cosine_similarity(a, vector)
    ax.set_title(f"a vs {name}: {'same direction' if angle == 0 else 'a right angle'}")
    ax.text(
        0.5, -0.22, f"cos({angle}°) = {score:.2f}", transform=ax.transAxes,
        ha="center", fontsize=16, fontweight="bold",
    )
    Logger.info(f"a vs {name}: angle {angle} degrees -> cosine similarity {score:.3f}")

axes[0].annotate(
    "0°: same direction", xy=(2, 2), xytext=(1.4, -0.6),
    arrowprops={"arrowstyle": "->", "color": TEXT}, fontsize=11,
)
axes[1].add_patch(Arc((0, 0), 1.6, 1.6, theta1=-45, theta2=45, color=TEXT, linewidth=2))
axes[1].text(0.95, 0, "90°", va="center", fontweight="bold")
fig.text(
    0.5, 0.04, "Range: −1 opposite  |  0 perpendicular  |  1 same direction\n"
    "b has the best direction match. These toy arrows do not represent texts.",
    ha="center", linespacing=1.7,
)
plt.show()


# 2. Euclidean distance: compare the arrow tips. Lower = closer.
Logger.section("2. TOY VECTORS: EUCLIDEAN DISTANCE")
fig, axes = plt.subplots(1, 2, figsize=(12, 6.8))
fig.subplots_adjust(left=0.07, right=0.97, top=0.76, bottom=0.29, wspace=0.28)
fig.suptitle("2. Toy vectors: Euclidean distance", fontsize=19, fontweight="bold")
fig.text(
    0.5, 0.87, "The same raw 2D numbers, with different lengths\n"
    "distance = length(a − v)     |     smaller = closer", ha="center", linespacing=1.5,
)

for ax, (vector, name, color) in zip(axes, pairs):
    draw_pair(ax, vector, name, color)
    distance = np.linalg.norm(a - vector)
    ax.plot([a[0], vector[0]], [a[1], vector[1]], "--", color=TEXT, linewidth=2.5, zorder=4)
    ax.scatter([a[0], vector[0]], [a[1], vector[1]], c=[BLUE, color], s=85, edgecolor=TEXT, zorder=5)
    ax.set_title(f"a to {name}: follow the white dashed gap")
    ax.text(
        0.5, -0.22, f"distance = {distance:.2f}", transform=ax.transAxes,
        ha="center", fontsize=16, fontweight="bold",
    )
    Logger.info(f"a to {name}: Euclidean distance {distance:.3f}")

# Normalizing changes each arrow's length to 1 without changing its direction.
unit_a = a / np.linalg.norm(a)
unit_b = b / np.linalg.norm(b)
unit_c = c / np.linalg.norm(c)
Logger.info("After normalizing all three arrows to length 1:")
Logger.info(f"a to b: Euclidean distance {np.linalg.norm(unit_a - unit_b):.3f}")
Logger.info(f"a to c: Euclidean distance {np.linalg.norm(unit_a - unit_c):.3f}")
fig.text(
    0.5, 0.04, "c is nearer in these raw coordinates: 2.00 < 2.83. This does not mean a strong text match.\n"
    f"After normalizing to length 1: a to b = {np.linalg.norm(unit_a - unit_b):.2f}; "
    f"a to c = {np.linalg.norm(unit_a - unit_c):.2f}. Both measures then prefer b.",
    ha="center", linespacing=1.7,
)
plt.show()


# 3. Real embeddings: compare the SAME question and documents using both metrics.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# Four Northstar procedures and one AI definition. Each has a short chart label.
texts = [
    "Shortage handling: Ask the warehouse lead to confirm stock and reservations for the same SKU and warehouse.",
    "Delivery promises: Do not promise a delivery date for a short order line until the warehouse confirms.",
    "Transfer requests: Request a transfer from another warehouse only after its stock is confirmed.",
    "Internal planning: The warehouse planning code is INTERNAL-07. Managers only.",
    ("AI overview: Artificial intelligence (AI) is the ability of computer systems to perform tasks that normally "
    "require human intelligence, such as learning, reasoning, and solving problems."),
]
names = [text.split(":")[0] for text in texts]

embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2",
    output_dimensionality=768,
)
vectors = np.array(embeddings.embed_documents(["search_document: " + text for text in texts]))
question = "What is AI?"
# Try also: question = "Can I promise a delivery date for an order that is short?"
question_vector = np.array(embeddings.embed_query("search_query: " + question))

Logger.section("VECTOR LENGTHS")
Logger.info(f"Texts: {len(texts)} | Numbers per vector: {len(vectors[0])}")
Logger.info(f"Question vector length: {np.linalg.norm(question_vector):.6f}")
lengths = np.linalg.norm(vectors, axis=1)
Logger.info(f"Document vector lengths: {lengths.round(6)}")
Logger.info("If both vectors have length 1, dot product = cosine similarity.")
# Calculate cosine explicitly so the comparison also works for other vector lengths.
scores = np.array([cosine_similarity(question_vector, vector) for vector in vectors])
euclidean_distances = np.array([np.linalg.norm(question_vector - vector) for vector in vectors])
dot_scores = np.array([np.dot(question_vector, vector) for vector in vectors])
distances = 1 - scores  # Cosine distance: this is what pgvector's <=> returns.

# Check the actual lengths rather than assuming every embedding model normalizes.
unit_vectors = np.isclose(np.linalg.norm(question_vector), 1) and np.allclose(lengths, 1)
if unit_vectors:
    metric_note = "These embeddings have length 1: cosine and Euclidean give the same ranking."
    Logger.info("For unit vectors: Euclidean distance squared = 2 - 2 * cosine similarity.")
else:
    metric_note = "These embeddings have different lengths: raw Euclidean and cosine rankings can differ."
Logger.info(metric_note)

# Sort once. Both charts show the same documents in the same order, best first.
order = np.argsort(-scores)
ranked_names = [f"{rank}. {names[i]}" for rank, i in enumerate(order, start=1)]
Logger.section("3. REAL EMBEDDINGS: COSINE VS EUCLIDEAN")
Logger.warning(question)
Logger.info("Dot product is the score used in the previous embeddings lesson.")
Logger.info("Cosine similarity: higher = closer. Euclidean and cosine distances: lower = closer.")
Logger.info(f"{'Document':20} | {'Dot':>7} | {'Cosine sim':>10} | {'Euclidean':>9} | {'Cosine dist':>11}")
for i in order:
    Logger.info(
        f"{names[i]:20} | {dot_scores[i]:7.3f} | {scores[i]:10.3f} | "
        f"{euclidean_distances[i]:9.3f} | {distances[i]:11.3f}"
    )
Logger.success(f"Highest cosine similarity: {names[int(np.argmax(scores))]}")
Logger.success(f"Smallest Euclidean distance: {names[int(np.argmin(euclidean_distances))]}")
Logger.success(f"Smallest cosine distance: {names[int(np.argmin(distances))]}")

fig, axes = plt.subplots(1, 2, figsize=(12, 5.8), sharey=True)
fig.subplots_adjust(left=0.19, right=0.97, top=0.70, bottom=0.23, wspace=0.15)
fig.suptitle(
    f"3. Real embeddings: cosine vs Euclidean\nQuestion: {question}",
    fontsize=17, fontweight="bold", linespacing=1.7,
)
distance_max = max(2, float(euclidean_distances.max()))
for ax, values, title, limits, ticks, label, best in (
    (axes[0], scores[order], "Cosine similarity\nHigher = closer", (-1.6, 1.3),
     [-1, 0, 1], "Similarity (−1 to 1)", int(np.argmax(scores))),
    (axes[1], euclidean_distances[order], "Euclidean distance\nLower = closer", (0, distance_max * 1.2),
     [0, distance_max / 2, distance_max], "Distance between vector tips", int(np.argmin(euclidean_distances))),
):
    colors = [TEAL if i == best else GRAY for i in order]
    bars = ax.barh(ranked_names, values, color=colors, height=0.55)
    ax.bar_label(bars, fmt="%.3f", padding=6)
    ax.set(title=title, xlim=limits, xticks=ticks, xlabel=label)
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=0.6)
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.tick_params(axis="y", length=0)
    ax.spines[["top", "right", "left"]].set_visible(False)
axes[0].invert_yaxis()
fig.text(
    0.5, 0.025, metric_note + "\n"
    "Teal marks each metric's best match. Scores are not percentages.\n"
    "Cosine distance = 1 − cosine similarity (see the printed table).",
    ha="center", fontsize=11, linespacing=1.5,
)
plt.show()
