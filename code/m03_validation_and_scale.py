"""
Module 3 — Deploying for Research: validation metrics, cost & scale infrastructure.
الوحدة 3 — مقاييس التحقق، تقدير التكلفة، والبنية للعمل على نطاق واسع.

"The LLM is another coder" — evaluate it like a human research assistant.
Run directly for a demo:  python code/m03_validation_and_scale.py
"""
from __future__ import annotations

import asyncio
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Awaitable, Callable, Hashable, Iterable, Sequence


# ---------------------------------------------------------------------------
# 1. Agreement & classification metrics
# ---------------------------------------------------------------------------

def confusion_matrix(gold: Sequence, pred: Sequence, labels: Sequence | None = None) -> tuple[list[list[int]], list]:
    """Rows = gold (actual), columns = predicted."""
    labels = list(labels) if labels else sorted(set(gold) | set(pred), key=str)
    idx = {lab: i for i, lab in enumerate(labels)}
    m = [[0] * len(labels) for _ in labels]
    for g, p in zip(gold, pred):
        m[idx[g]][idx[p]] += 1
    return m, labels


def accuracy(gold: Sequence, pred: Sequence) -> float:
    return sum(g == p for g, p in zip(gold, pred)) / len(gold)


def cohens_kappa(coder_a: Sequence, coder_b: Sequence) -> float:
    """κ = (p_o − p_e) / (1 − p_e). Corrects raw agreement for chance (from the marginals)."""
    n = len(coder_a)
    p_o = sum(a == b for a, b in zip(coder_a, coder_b)) / n
    ca, cb = Counter(coder_a), Counter(coder_b)
    p_e = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n**2
    return 1.0 if p_e == 1 else (p_o - p_e) / (1 - p_e)


def interpret_kappa(k: float) -> str:
    """Landis & Koch (1977) conventional labels — guidelines, not hard rules."""
    if k > 0.80:
        return "almost perfect"
    if k > 0.60:
        return "substantial"
    if k > 0.40:
        return "moderate"
    if k > 0.20:
        return "fair"
    return "slight/poor"


def per_class_prf(gold: Sequence, pred: Sequence) -> dict[Hashable, dict[str, float]]:
    """Precision, recall, F1 and support for every class — reveals WHERE the model fails."""
    out = {}
    for c in sorted(set(gold) | set(pred), key=str):
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        fp = sum(g != c and p == c for g, p in zip(gold, pred))
        fn = sum(g == c and p != c for g, p in zip(gold, pred))
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[c] = {"precision": prec, "recall": rec, "f1": f1, "support": tp + fn}
    return out


def macro_f1(gold: Sequence, pred: Sequence) -> float:
    """Unweighted mean of per-class F1: rare classes count as much as common ones."""
    prf = per_class_prf(gold, pred)
    present = [v["f1"] for c, v in prf.items() if v["support"] > 0]
    return sum(present) / len(present)


def micro_f1(gold: Sequence, pred: Sequence) -> float:
    """Pooled TP/FP/FN; equals accuracy for single-label multi-class tasks."""
    return accuracy(gold, pred)


def krippendorff_alpha_nominal(units: Sequence[Sequence[Hashable | None]]) -> float:
    """Krippendorff's α (nominal) = 1 − D_o / D_e.

    `units` is a list of units (texts); each unit is the list of labels given by each coder,
    with None for missing codes. Handles any number of coders and missing data.
        units = [["pos", "pos", None], ["neg", "pos", "neg"], ...]
    """
    coincidence: dict[tuple, float] = defaultdict(float)
    for unit in units:
        vals = [v for v in unit if v is not None]
        m = len(vals)
        if m < 2:
            continue  # unpairable unit
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                if i != j:
                    coincidence[(a, b)] += 1 / (m - 1)
    n_c: dict[Hashable, float] = defaultdict(float)
    for (a, _), w in coincidence.items():
        n_c[a] += w
    n = sum(n_c.values())
    if n == 0:
        raise ValueError("No pairable values.")
    d_o = sum(w for (a, b), w in coincidence.items() if a != b) / n
    d_e = sum(n_c[a] * n_c[b] for a in n_c for b in n_c if a != b) / (n * (n - 1))
    return 1.0 if d_e == 0 else 1 - d_o / d_e


def kappa_sample_size(expected_kappa: float = 0.70, n_categories: int = 2, half_width: float = 0.10,
                      z: float = 1.96) -> int:
    """Approximate gold-standard size for a κ estimate within ±half_width (95% CI).

    Uses the large-sample SE(κ) ≈ sqrt(p_o(1−p_o) / (n (1−p_e)²)) with uniform marginals
    (p_e = 1/k). Binary, κ=0.70, ±0.10 -> ~200 texts. A planning heuristic, not an exact power analysis.
    """
    p_e = 1 / n_categories
    p_o = expected_kappa * (1 - p_e) + p_e
    n = (z**2) * p_o * (1 - p_o) / ((1 - p_e) ** 2 * half_width**2)
    return math.ceil(n)


def classification_report(gold: Sequence, pred: Sequence, human_ceiling: float | None = None) -> str:
    k = cohens_kappa(gold, pred)
    lines = [f"Accuracy      : {accuracy(gold, pred):.3f}   (can mislead under class imbalance)",
             f"Cohen's kappa : {k:.3f}   ({interpret_kappa(k)})",
             f"Macro-F1      : {macro_f1(gold, pred):.3f}"]
    if human_ceiling is not None:
        lines.append(f"Human–human κ : {human_ceiling:.3f}   (the realistic ceiling)")
    lines.append("Per-class:")
    for c, v in per_class_prf(gold, pred).items():
        lines.append(f"  {str(c):10s} P={v['precision']:.2f} R={v['recall']:.2f} F1={v['f1']:.2f} n={v['support']}")
    return "\n".join(lines)


def metrics_by_stratum(gold: Sequence, pred: Sequence, strata: Sequence) -> dict:
    """Validate each stratum separately — aggregate metrics can mask distribution shift."""
    groups: dict = defaultdict(lambda: ([], []))
    for g, p, s in zip(gold, pred, strata):
        groups[s][0].append(g)
        groups[s][1].append(p)
    return {s: {"n": len(g), "accuracy": accuracy(g, p), "kappa": cohens_kappa(g, p)} for s, (g, p) in groups.items()}


def sycophancy_signal(gold: Sequence, pred: Sequence, positive: Hashable, negative: Hashable) -> float:
    """Recall(positive) − Recall(negative). A large positive gap suggests sycophancy bias."""
    prf = per_class_prf(gold, pred)
    return prf.get(positive, {}).get("recall", 0) - prf.get(negative, {}).get("recall", 0)


# ---------------------------------------------------------------------------
# 2. Routing uncertain cases to humans
# ---------------------------------------------------------------------------

def confidence_routing(items: Sequence[dict], threshold: float = 0.7) -> tuple[list[dict], list[dict]]:
    """Split predictions into (auto-accept, human-review) by top-class probability.

    Each item: {"id": ..., "label": ..., "confidence": float}
    (softmax prob for encoders; exp(logprob) of the label token for decoders).
    """
    auto = [x for x in items if x["confidence"] >= threshold]
    review = [x for x in items if x["confidence"] < threshold]
    return auto, review


def ensemble_vote(predictions: Sequence[Sequence[Hashable]]) -> list[dict]:
    """Majority vote across models/runs; disagreement flags the item for review."""
    out = []
    for labels in zip(*predictions):
        counts = Counter(labels)
        label, votes = counts.most_common(1)[0]
        out.append({"label": label, "agreement": votes / len(labels), "flag": len(counts) > 1})
    return out


# ---------------------------------------------------------------------------
# 3. Data splitting & sampling
# ---------------------------------------------------------------------------

def train_val_test_split(items: Sequence, val: float = 0.15, test: float = 0.15, seed: int = 42):
    """Non-overlapping split. Touch the TEST set only once, at the very end."""
    items = list(items)
    random.Random(seed).shuffle(items)
    n_test, n_val = int(len(items) * test), int(len(items) * val)
    return items[n_test + n_val:], items[n_test:n_test + n_val], items[:n_test]


def stratified_sample(items: Sequence[dict], key: str, per_stratum: int, seed: int = 42) -> list[dict]:
    """Equal-size random sample from each stratum (source, period, party, ...)."""
    rng = random.Random(seed)
    groups: dict = defaultdict(list)
    for it in items:
        groups[it[key]].append(it)
    out = []
    for g in groups.values():
        out += rng.sample(g, min(per_stratum, len(g)))
    return out


# ---------------------------------------------------------------------------
# 4. Cost & fine-tuning planning
# ---------------------------------------------------------------------------

@dataclass
class Pricing:
    name: str
    input_per_m: float   # USD per 1M input tokens
    output_per_m: float  # USD per 1M output tokens


def estimate_cost(n_texts: int, avg_text_tokens: int, prompt_overhead: int, output_tokens: int, price: Pricing,
                  batch_discount: bool = False, cached_prefix_share: float = 0.0, cache_discount: float = 0.9,
                  contingency: float = 0.25) -> dict:
    """cost = (in_tokens × p_in + out_tokens × p_out) / 1e6, with optional batch (−50%) and prompt caching.

    cached_prefix_share: fraction of input tokens that are a shared, cacheable prefix.
    contingency: add 20–30% for retries, prompt iteration and validation runs.
    Prices change often — always check the provider's current pricing page.
    """
    tin = n_texts * (avg_text_tokens + prompt_overhead)
    tout = n_texts * output_tokens
    in_cost = tin * price.input_per_m / 1e6
    in_cost *= (1 - cached_prefix_share * cache_discount)
    cost = in_cost + tout * price.output_per_m / 1e6
    if batch_discount:
        cost *= 0.5
    return {"model": price.name, "input_tokens": tin, "output_tokens": tout,
            "cost_usd": round(cost, 4), "with_contingency_usd": round(cost * (1 + contingency), 4)}


def lora_trainable_params(d_model: int, n_layers: int, rank: int, n_target_modules: int = 4) -> int:
    """LoRA adds B (d×r) and A (r×d) per target projection: 2·d·r·modules·layers."""
    return 2 * d_model * rank * n_target_modules * n_layers


def lora_vram_estimate_gb(total_params_b: float, trainable_params: int, qlora: bool = True) -> float:
    """Rough planning estimate (batch 1, seq 512, gradient checkpointing). Verify with a short run."""
    base = total_params_b * (0.55 if qlora else 2.0)
    adapters = trainable_params * 10 / 1e9  # fp16 weights + AdamW states
    activations = min(total_params_b * (0.7 if qlora else 1.0), 20 if qlora else 30)
    return round(base + adapters + activations, 1)


# ---------------------------------------------------------------------------
# 5. Async batching with checkpointing
# ---------------------------------------------------------------------------

async def run_with_checkpoints(
    items: Iterable[dict],
    classify_async: Callable[[dict], Awaitable[dict]],
    checkpoint_path: str | Path,
    max_concurrency: int = 20,
    max_retries: int = 3,
) -> list[dict]:
    """Classify items concurrently (semaphore-limited), appending each result to a JSONL checkpoint.

    Re-running the function resumes: ids already in the checkpoint are skipped.
    Each item must have an "id". `classify_async(item)` returns a dict (e.g. {"label": ...}).
    """
    path = Path(checkpoint_path)
    done: dict = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                done[rec["id"]] = rec
    todo = [it for it in items if it["id"] not in done]
    sem = asyncio.Semaphore(max_concurrency)
    lock = asyncio.Lock()

    async def worker(item: dict) -> None:
        async with sem:
            for attempt in range(max_retries):
                try:
                    result = await classify_async(item)
                    rec = {"id": item["id"], **result}
                    break
                except Exception as e:  # network errors, rate limits, parse errors...
                    if attempt == max_retries - 1:
                        rec = {"id": item["id"], "label": None, "error": repr(e)}
                    else:
                        await asyncio.sleep(2**attempt * 0.1)
            async with lock:
                with path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                done[item["id"]] = rec

    await asyncio.gather(*(worker(it) for it in todo))
    return list(done.values())


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    print("=" * 70, "\nModule 3 demo — validation & scale\n" + "=" * 70)
    # The accuracy trap: 80% majority class, model predicts everything as majority.
    gold = ["support"] * 80 + ["oppose"] * 20
    lazy = ["support"] * 100
    print("\n[Accuracy trap] model that always says 'support':")
    print(classification_report(gold, lazy))

    rng = random.Random(1)
    good = [g if rng.random() < 0.88 else ("oppose" if g == "support" else "support") for g in gold]
    print("\n[Reasonable model]")
    print(classification_report(gold, good, human_ceiling=0.72))

    units = [[g, p, (g if rng.random() < 0.9 else None)] for g, p in zip(gold, good)]
    print(f"\nKrippendorff's α (3 coders, missing data): {krippendorff_alpha_nominal(units):.3f}")
    print(f"Gold-standard size for κ=0.70 ±0.10 (binary): {kappa_sample_size()} texts")
    print(f"Gold-standard size for κ=0.70 ±0.05 (3 classes): {kappa_sample_size(0.7, 3, 0.05)} texts")

    p = lora_trainable_params(d_model=2560, n_layers=36, rank=16)
    print(f"\nLoRA r=16 on a 4B model (d=2560, 36 layers): {p / 1e6:.1f}M trainable params "
          f"≈ {lora_vram_estimate_gb(4, p)} GB VRAM with QLoRA")

    budget = Pricing("budget-model (illustrative)", 0.20, 1.25)
    frontier = Pricing("frontier-model (illustrative)", 3.00, 15.00)
    for pr in (budget, frontier):
        print("Cost 100k tweets:", estimate_cost(100_000, 50, 100, 10, pr, batch_discount=True))

    async def fake_classify(item):
        await asyncio.sleep(0.001)
        return {"label": "support" if "love" in item["text"] else "oppose"}

    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        ck = Path(tmp) / "results.jsonl"
        items = [{"id": i, "text": rng.choice(["I love it", "meh"])} for i in range(200)]
        res = asyncio.run(run_with_checkpoints(items, fake_classify, ck, max_concurrency=25))
        print(f"\nAsync pipeline processed {len(res)} items; checkpoint lines: {len(ck.read_text().splitlines())}")


if __name__ == "__main__":
    _demo()
