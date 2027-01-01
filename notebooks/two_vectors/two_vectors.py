# %% [markdown]
# # Two vectors, one word
#
# The double entendre, made measurable. A contextual encoder gives the same
# word a different vector in every sentence. If the word carries two senses,
# its vectors should fall into two clouds. This notebook embeds one target word
# in many contexts per sense, projects them to 2D, and reports the cosine
# distance between the sense centroids.
#
# Free tier only: a small open-weights encoder (`bert-base-uncased`, 110M) runs
# on a Colab/Kaggle CPU in seconds. No API key.
#
# **How Otherwise is used (design input, optional at run time).** Otherwise
# ranks a pair by how far apart its two ends sit *and* how many mechanisms they
# share. Here, a word is a good entendre when its senses are far apart in
# context space (remoteness) while the sentences share a surface form (the
# bridge). Section 4 ranks candidate words that way. Section 5 adds
# Otherwise's static SWOW word vector as a baseline: one point per word, where
# the contextual model gives two.

# %%
# !pip -q install transformers torch scikit-learn matplotlib   # Colab/Kaggle
import numpy as np, torch, matplotlib
import matplotlib.pyplot as plt
from transformers import AutoTokenizer, AutoModel
from sklearn.decomposition import PCA

MODEL = "bert-base-uncased"
LAYERS = 4          # mean of the last N hidden layers
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL).eval()

# %% [markdown]
# ## 1. Contexts
# The target word is marked `[[like this]]` so inflections (`deferred`) are
# unambiguous. `A` and `B` are the two senses. Add your own words to `DATA`.

# %%
DATA = {
 "defer": {
  "A": ("postpone", [
   "The board voted to [[defer]] the decision until the spring meeting.",
   "She asked to [[defer]] her admission for one year.",
   "We had to [[defer]] the payment until the invoice was corrected.",
   "The senator moved to [[defer]] the bill to the next session.",
   "He chose to [[defer]] gratification and save the money.",
   "The hearing was [[deferred]] after the witness fell ill.",
   "They [[deferred]] the repairs until the budget allowed.",
   "Can we [[defer]] this conversation until tomorrow morning?",
   "The university let him [[defer]] his loans while he studied.",
   "Rather than rule today, the judge will [[defer]] judgment for a week."]),
  "B": ("yield to", [
   "I will [[defer]] to your judgment on matters of medicine.",
   "Junior staff rarely dared to [[defer]] anything but agreement to him.",
   "The committee will [[defer]] to the expert's opinion.",
   "She [[deferred]] to her elders and kept quiet at dinner.",
   "In matters of taste, I [[defer]] to my sister.",
   "The court will [[defer]] to the agency's reading of its own rule.",
   "He never [[deferred]] to authority, whoever held it.",
   "Out of respect, the young pianist [[deferred]] to the maestro.",
   "Readers [[defer]] to the writer's reading of the passage.",
   "A good guest will [[defer]] to the host's wishes."])},
 "echo": {
  "A": ("returned sound", [
   "Her shout set off an [[echo]] across the canyon.",
   "The [[echo]] came back three seconds after the clap.",
   "An [[echo]] rolled down the empty corridor.",
   "The cathedral [[echoed]] with the sound of the bell.",
   "Sonar measures the [[echo]] of each pulse off the seabed.",
   "Footsteps [[echoed]] in the stairwell.",
   "You can hear the [[echo]] of thunder between the valley walls.",
   "The cave produced a long, hollow [[echo]].",
   "A faint [[echo]] followed every word in the tiled room.",
   "The canyon walls [[echoed]] the rifle shot."]),
  "B": ("repetition of another", [
   "He was a mere [[echo]] of his mentor's opinions.",
   "Her speech [[echoed]] the talking points she was handed.",
   "The newspaper became an [[echo]] of the party line.",
   "Like the nymph, he could only [[echo]] the last words spoken to him.",
   "The critics [[echoed]] one another until the review meant nothing.",
   "The chorus of commentators simply [[echoed]] the press release.",
   "Her novel is an [[echo]] of every book she admired.",
   "The candidate [[echoed]] his opponent's slogan, word for word.",
   "Online, each post is an [[echo]] of the last.",
   "Narcissus wanted a voice, and got only an [[echo]] of his own."])},
 "bank": {     # control: a textbook homonym; should separate cleanly
  "A": ("river edge", [
   "We picnicked on the grassy [[bank]] of the river.",
   "The canoe drifted toward the muddy [[bank]].",
   "Reeds grew along the steep [[bank]] of the stream.",
   "Flood water rose over the [[bank]] at midnight.",
   "Fishermen lined the [[bank]] at dawn.",
   "The otter slid down the [[bank]] into the water.",
   "She sat on the [[bank]] and watched the current.",
   "Erosion had eaten away the [[bank]] of the creek.",
   "The path follows the north [[bank]] of the canal.",
   "Willows leaned over the [[bank]]."]),
  "B": ("money", [
   "She opened an account at the [[bank]] on Monday.",
   "The [[bank]] approved the loan last week.",
   "He deposited the check at the [[bank]] downtown.",
   "The [[bank]] raised its interest rates again.",
   "A robber held up the [[bank]] at noon.",
   "Every [[bank]] in the city closed for the holiday.",
   "She works as a teller at a local [[bank]].",
   "The [[bank]] froze the company's assets.",
   "He asked the [[bank]] for a mortgage.",
   "Savings at the [[bank]] earn almost nothing."])},
}

# %% [markdown]
# ## 2. Embed the marked word
# Mean-pool the sub-word tokens covering the marked span, averaged over the
# last `LAYERS` hidden layers.

# %%
import re
def embed(marked: str):
    m = re.search(r"\[\[(.+?)\]\]", marked)
    text = marked.replace("[[", "").replace("]]", "")
    s, e = m.start(), m.end() - 4            # span in the unmarked text
    enc = tok(text, return_offsets_mapping=True, return_tensors="pt")
    offs = enc.pop("offset_mapping")[0].tolist()
    with torch.no_grad():
        hs = model(**enc, output_hidden_states=True).hidden_states
    h = torch.stack(hs[-LAYERS:]).mean(0)[0]
    idx = [i for i, (a, b) in enumerate(offs) if b > a and a >= s and b <= e]
    assert idx, f"span not found in: {marked}"
    return h[idx].mean(0).numpy()

def cos(a, b): return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

def embed_word(word):
    V, lab = [], []
    for sense, (_, sents) in DATA[word].items():
        for s in sents:
            V.append(embed(s)); lab.append(sense)
    return np.array(V), np.array(lab)

# %% [markdown]
# ## 3. Graph
# Monochrome. Senses are told apart by shape and fill, not hue. The line joins
# the two sense centroids; its label is their cosine distance (1 - cosine).

# %%
plt.rcParams.update({"figure.facecolor": "black", "axes.facecolor": "black",
    "savefig.facecolor": "black", "text.color": "white", "axes.edgecolor": "#444",
    "font.family": "serif"})

def stats(V, lab):
    cA, cB = V[lab == "A"].mean(0), V[lab == "B"].mean(0)
    between = 1 - cos(cA, cB)
    def within(X):
        n = len(X); d = [1 - cos(X[i], X[j]) for i in range(n) for j in range(i + 1, n)]
        return float(np.mean(d))
    w = (within(V[lab == "A"]) + within(V[lab == "B"])) / 2
    cross = float(np.mean([1 - cos(x, y) for x in V[lab == "A"] for y in V[lab == "B"]]))
    # leave-one-out nearest-centroid: does a held-out sentence land with its own sense?
    hit = 0
    for i in range(len(V)):
        m = np.arange(len(V)) != i
        ca, cb = V[m & (lab == "A")].mean(0), V[m & (lab == "B")].mean(0)
        hit += ("A" if cos(V[i], ca) > cos(V[i], cb) else "B") == lab[i]
    return dict(centroid_dist=between, within=w, cross=cross, ratio=cross / w,
                loo=hit / len(V), cA=cA, cB=cB)

def plot_word(ax, word, V, lab, st):
    pca = PCA(2).fit(V); P = pca.transform(V)
    cA, cB = pca.transform([st["cA"]])[0], pca.transform([st["cB"]])[0]
    a, b = P[lab == "A"], P[lab == "B"]
    ax.scatter(*a.T, s=46, c="white", edgecolors="white", marker="o", label=DATA[word]["A"][0])
    ax.scatter(*b.T, s=52, facecolors="none", edgecolors="#bbb", linewidths=1.3, marker="^", label=DATA[word]["B"][0])
    ax.plot(*zip(cA, cB), color="#888", lw=1, ls=(0, (4, 4)))
    ax.scatter(*cA, s=240, c="white", marker="X", edgecolors="black", zorder=5)
    ax.scatter(*cB, s=240, c="black", marker="X", edgecolors="white", linewidths=1.5, zorder=5)
    mid = (cA + cB) / 2
    ax.annotate(f"d = {st['centroid_dist']:.3f}", mid, color="white", fontsize=11,
                xytext=(0, 10), textcoords="offset points", ha="center")
    ax.set_title(f"{word}   (cross / within = {st['ratio']:.2f}, held-out {st['loo']:.0%})", fontsize=13, pad=10)
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(frameon=False, loc="lower right", fontsize=9, labelcolor="#ccc")
    for sp in ax.spines.values(): sp.set_visible(False)

RESULTS = {}
fig, axes = plt.subplots(1, len(DATA), figsize=(6 * len(DATA), 5.4))
for ax, w in zip(np.atleast_1d(axes), DATA):
    V, lab = embed_word(w); st = stats(V, lab); RESULTS[w] = (V, lab, st)
    plot_word(ax, w, V, lab, st)
fig.suptitle("One word, two vectors", fontsize=16, y=1.0)
fig.tight_layout()
fig.savefig("two_vectors.png", dpi=200, bbox_inches="tight")
plt.show()

# %% [markdown]
# ## 4. Rank words by entendre strength (Otherwise-style)
# Otherwise scores a pair by remoteness and shared structure. Here:
# **remoteness** = centroid distance between the senses; **bridge** = the
# shared surface form (constant by construction); **coherence** = how tight
# each sense cloud is. `ratio` = mean cross-sense pair distance / mean
# within-sense pair distance. A ratio near 1 means the model does not tell the
# senses apart. `held-out` = leave-one-out nearest-centroid accuracy (chance 50%).

# %%
print(f"{'word':8s} {'centroid d':>10s} {'within d':>9s} {'cross d':>8s} {'ratio':>6s} {'held-out':>8s}")
for w, (_, _, st) in sorted(RESULTS.items(), key=lambda kv: -kv[1][2]["ratio"]):
    print(f"{w:8s} {st['centroid_dist']:10.3f} {st['within']:9.3f} {st['cross']:8.3f} {st['ratio']:6.2f} {st['loo']:8.0%}")

# %% [markdown]
# ## 5. Baseline: one static vector per word (optional)
# Otherwise ships SWOW word-association vectors: one point per word. Set
# `SWOW_TSV` to a local copy of `otherwise/data/swow/word-vectors.tsv` (not
# redistributed here; CC BY-NC-ND source). The static vector is a single
# point; compare its cosine to each sense's cue word.

# %%
SWOW_TSV = None   # e.g. "/content/otherwise/data/swow/word-vectors.tsv"
CUES = {"defer": ("postpone", "yield"), "echo": ("sound", "repeat"), "bank": ("river", "money")}

def load_swow(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or "\t" not in line: continue
        w, v = line.rstrip("\n").split("\t"); d[w] = np.array([float(x) for x in v.split(",")])
    return d

if SWOW_TSV:
    sw = load_swow(SWOW_TSV)
    for w, (ca, cb) in CUES.items():
        if all(x in sw for x in (w, ca, cb)):
            print(f"{w:6s} static: cos({w},{ca})={cos(sw[w], sw[ca]):.3f}  cos({w},{cb})={cos(sw[w], sw[cb]):.3f}"
                  f"  | cue-to-cue {cos(sw[ca], sw[cb]):.3f}")
