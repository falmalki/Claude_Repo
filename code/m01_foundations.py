"""
Module 1 — Foundations: embeddings, attention, language modeling, cost.
الوحدة 1 — الأسس: التضمينات، الانتباه، نمذجة اللغة، والتكلفة.

Pure-NumPy teaching implementations of the core equations from Module 1.
Run directly for a demo:  python code/m01_foundations.py
"""
from __future__ import annotations

from collections import Counter
from typing import Iterable, Sequence

import numpy as np


# ---------------------------------------------------------------------------
# 1. Representing meaning
# ---------------------------------------------------------------------------

def bag_of_words(docs: Sequence[str]) -> tuple[np.ndarray, list[str]]:
    """Build a document-term count matrix (BoW). Returns (matrix, vocabulary)."""
    tokenized = [d.lower().split() for d in docs]
    vocab = sorted({w for doc in tokenized for w in doc})
    index = {w: i for i, w in enumerate(vocab)}
    m = np.zeros((len(docs), len(vocab)), dtype=float)
    for r, doc in enumerate(tokenized):
        for w, c in Counter(doc).items():
            m[r, index[w]] = c
    return m, vocab


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """cos(a, b) = a·b / (||a|| ||b||). Measures angle, ignores length."""
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / denom) if denom else 0.0


def analogy(emb: dict[str, np.ndarray], a: str, b: str, c: str, topn: int = 1) -> list[str]:
    """Solve a : b :: c : ?  via  v_b - v_a + v_c  (e.g. man:king :: woman:queen)."""
    target = emb[b] - emb[a] + emb[c]
    scores = {w: cosine_similarity(target, v) for w, v in emb.items() if w not in {a, b, c}}
    return sorted(scores, key=scores.get, reverse=True)[:topn]


def semantic_axis(emb: dict[str, np.ndarray], pairs: Iterable[tuple[str, str]]) -> np.ndarray:
    """Define an interpretable direction (e.g. gender) as the mean of anchor-pair differences."""
    diffs = [emb[pos] - emb[neg] for pos, neg in pairs]
    axis = np.mean(diffs, axis=0)
    return axis / np.linalg.norm(axis)


def semantic_projection(emb: dict[str, np.ndarray], words: Iterable[str], axis: np.ndarray) -> dict[str, float]:
    """Project words onto a semantic axis (Grand et al., 2022; Kozlowski et al., 2019).

    NOTE: the result reflects associations in the *training corpus*, not ground truth.
    """
    return {w: float(emb[w] @ axis / np.linalg.norm(emb[w])) for w in words}


# ---------------------------------------------------------------------------
# 2. Tokenization
# ---------------------------------------------------------------------------

def bpe_train(corpus: Sequence[str], num_merges: int) -> list[tuple[str, str]]:
    """Minimal Byte-Pair Encoding trainer (Sennrich et al., 2016).

    Start from characters; repeatedly merge the most frequent adjacent pair.
    Returns the ordered list of merges.
    """
    words = Counter(tuple(w) + ("</w>",) for line in corpus for w in line.split())
    merges: list[tuple[str, str]] = []
    for _ in range(num_merges):
        pairs: Counter = Counter()
        for word, freq in words.items():
            for x, y in zip(word, word[1:]):
                pairs[(x, y)] += freq
        if not pairs:
            break
        best = max(pairs, key=pairs.get)
        merges.append(best)
        new_words: Counter = Counter()
        for word, freq in words.items():
            out, i = [], 0
            while i < len(word):
                if i < len(word) - 1 and (word[i], word[i + 1]) == best:
                    out.append(word[i] + word[i + 1])
                    i += 2
                else:
                    out.append(word[i])
                    i += 1
            new_words[tuple(out)] += freq
        words = new_words
    return merges


def bpe_encode(word: str, merges: Sequence[tuple[str, str]]) -> list[str]:
    """Apply learned merges, in order, to a single word."""
    symbols = list(word) + ["</w>"]
    for a, b in merges:
        i, out = 0, []
        while i < len(symbols):
            if i < len(symbols) - 1 and symbols[i] == a and symbols[i + 1] == b:
                out.append(a + b)
                i += 2
            else:
                out.append(symbols[i])
                i += 1
        symbols = out
    return symbols


def tokens_per_word_ratio(texts: Sequence[str], tokenize) -> float:
    """Tokenization 'fertility': tokens per whitespace word.

    Use it to compare languages (e.g. English vs Arabic) with your real tokenizer:
        ratio = tokens_per_word_ratio(texts, lambda t: tokenizer.encode(t))
    Higher ratio -> higher cost, faster context exhaustion, lower effective resolution.
    """
    n_tokens = sum(len(tokenize(t)) for t in texts)
    n_words = sum(len(t.split()) for t in texts)
    return n_tokens / max(n_words, 1)


# ---------------------------------------------------------------------------
# 3. The Transformer
# ---------------------------------------------------------------------------

def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x = x - np.max(x, axis=axis, keepdims=True)  # numerical stability
    e = np.exp(x)
    return e / e.sum(axis=axis, keepdims=True)


def causal_mask(n: int) -> np.ndarray:
    """Lower-triangular mask: 0 where attention is allowed, -inf for future positions."""
    m = np.zeros((n, n))
    m[np.triu_indices(n, k=1)] = -np.inf
    return m


def scaled_dot_product_attention(
    Q: np.ndarray, K: np.ndarray, V: np.ndarray, causal: bool = False
) -> tuple[np.ndarray, np.ndarray]:
    """Attention(Q,K,V) = softmax(QK^T / sqrt(d_k)) V.

    Returns (output, attention_weights). With causal=True this is decoder-style
    (GPT/Llama/Claude); with causal=False it is encoder-style (BERT/DeBERTa).
    """
    d_k = Q.shape[-1]
    scores = Q @ K.T / np.sqrt(d_k)
    if causal:
        scores = scores + causal_mask(scores.shape[0])
    weights = softmax(scores, axis=-1)
    return weights @ V, weights


def multi_head_attention(
    X: np.ndarray, W_q: list, W_k: list, W_v: list, W_o: np.ndarray, causal: bool = False
) -> np.ndarray:
    """MultiHead(X) = Concat(head_1..head_H) W_O, each head with its own projections."""
    heads = [scaled_dot_product_attention(X @ q, X @ k, X @ v, causal)[0] for q, k, v in zip(W_q, W_k, W_v)]
    return np.concatenate(heads, axis=-1) @ W_o


def sinusoidal_positional_encoding(n_positions: int, d_model: int) -> np.ndarray:
    """Original Transformer positional encoding (Vaswani et al., 2017)."""
    pos = np.arange(n_positions)[:, None]
    i = np.arange(d_model)[None, :]
    angle = pos / np.power(10000, (2 * (i // 2)) / d_model)
    return np.where(i % 2 == 0, np.sin(angle), np.cos(angle))


def feed_forward(x: np.ndarray, W1: np.ndarray, b1: np.ndarray, W2: np.ndarray, b2: np.ndarray) -> np.ndarray:
    """FFN(x) = W2 GELU(W1 x + b1) + b2, applied per position."""
    h = x @ W1 + b1
    gelu = 0.5 * h * (1 + np.tanh(np.sqrt(2 / np.pi) * (h + 0.044715 * h**3)))
    return gelu @ W2 + b2


def layer_norm(x: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    return (x - x.mean(-1, keepdims=True)) / np.sqrt(x.var(-1, keepdims=True) + eps)


# ---------------------------------------------------------------------------
# 4. Language modeling
# ---------------------------------------------------------------------------

def softmax_with_temperature(logits: np.ndarray, temperature: float) -> np.ndarray:
    """P(w) = exp(z_w/T) / sum exp(z/T). T->0 greedy, T=1 unchanged, T>1 flatter."""
    if temperature <= 0:
        out = np.zeros_like(logits, dtype=float)
        out[np.argmax(logits)] = 1.0
        return out
    return softmax(logits / temperature)


def top_k_top_p_filter(probs: np.ndarray, k: int | None = None, p: float | None = None) -> np.ndarray:
    """Top-k and nucleus (top-p) filtering, then renormalise."""
    probs = probs.copy()
    order = np.argsort(probs)[::-1]
    keep = np.ones_like(probs, dtype=bool)
    if k is not None:
        keep[order[k:]] = False
    if p is not None:
        cum = np.cumsum(probs[order])
        cutoff = np.searchsorted(cum, p) + 1  # smallest set with cumulative prob >= p
        keep[order[cutoff:]] = False
    probs[~keep] = 0
    return probs / probs.sum()


def cross_entropy_loss(token_probs: Sequence[float]) -> float:
    """L = -(1/T) Σ log P(x_t | x_<t) — given the probability assigned to each true token."""
    return float(-np.mean(np.log(np.asarray(token_probs))))


def perplexity(token_probs: Sequence[float]) -> float:
    """PPL = exp(L). PPL=k ≈ choosing uniformly among k options at each step."""
    return float(np.exp(cross_entropy_loss(token_probs)))


# ---------------------------------------------------------------------------
# 5–6. Scaling, context, memory & cost
# ---------------------------------------------------------------------------

def power_law_loss(x: np.ndarray, coefficient: float, alpha: float) -> np.ndarray:
    """L(X) = coefficient * X^(-alpha) — a straight line on log-log axes (Kaplan et al., 2020)."""
    return coefficient * np.power(x, -alpha)


def kv_cache_bytes(n_layers: int, d_model: int, n_tokens: int, bytes_per_value: int = 2, gqa_group: int = 1) -> int:
    """Memory_KV = 2 × n_layers × d_model × n_tokens × precision (÷ GQA group size)."""
    return int(2 * n_layers * d_model * n_tokens * bytes_per_value / gqa_group)


def attention_flops(n_layers: int, d_model: int, n_tokens: int) -> int:
    """Attention-only FLOPs ≈ 2 × n² × d per layer (QK^T and weights×V): quadratic in length."""
    return int(2 * n_tokens**2 * d_model * n_layers)


def model_weight_bytes(n_params: float, bytes_per_param: float = 2.0) -> float:
    """FP16 = 2 bytes/param; 8-bit = 1; 4-bit ≈ 0.5–0.55."""
    return n_params * bytes_per_param


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    rng = np.random.default_rng(0)
    print("=" * 70)
    print("Module 1 demo — Foundations")
    print("=" * 70)

    # Toy embeddings with a built-in 'gender' and 'royalty' direction.
    g, r = rng.normal(size=8), rng.normal(size=8)
    base = {w: rng.normal(scale=0.3, size=8) for w in ["person", "nurse", "engineer", "teacher"]}
    emb = {
        "man": base["person"] + g, "woman": base["person"] - g,
        "king": base["person"] + g + r, "queen": base["person"] - g + r,
        "he": g * 0.9, "she": -g * 0.9,
        "nurse": base["nurse"] - 0.6 * g, "engineer": base["engineer"] + 0.6 * g, "teacher": base["teacher"] - 0.1 * g,
    }
    print("\n[1] Analogy man:king :: woman:?  ->", analogy(emb, "man", "king", "woman"))
    axis = semantic_axis(emb, [("man", "woman"), ("he", "she")])
    proj = semantic_projection(emb, ["nurse", "teacher", "engineer"], axis)
    print("[1] Projection on gender axis (+ = 'male' pole):", {k: round(v, 2) for k, v in proj.items()})

    merges = bpe_train(["low lower lowest newer newest wider widest"] * 5, num_merges=10)
    print("\n[2] BPE merges:", merges[:6], "...")
    print("[2] encode('lowest'):", bpe_encode("lowest", merges))

    X = rng.normal(size=(6, 4))
    _, w = scaled_dot_product_attention(X, X, X, causal=True)
    print("\n[3] Causal attention weights (upper triangle must be 0):")
    print(np.round(w, 2))

    logits = np.array([2.0, 1.0, 0.5, -1.0])
    for T in (0, 0.5, 1.0, 2.0):
        print(f"[4] T={T}: {np.round(softmax_with_temperature(logits, T), 3)}")
    print("[4] Perplexity of a model assigning 0.05 to every true token:", round(perplexity([0.05] * 10), 1))

    gb = kv_cache_bytes(80, 8192, 8192) / 1e9
    gb_gqa = kv_cache_bytes(80, 8192, 8192, gqa_group=8) / 1e9
    print(f"\n[6] Llama-3-70B KV cache @8,192 tokens FP16: {gb:.1f} GB (with GQA×8: {gb_gqa:.1f} GB)")
    print(f"[6] Doubling length 4k->8k multiplies attention FLOPs by "
          f"{attention_flops(1, 1, 8192) / attention_flops(1, 1, 4096):.0f}×")


if __name__ == "__main__":
    _demo()
