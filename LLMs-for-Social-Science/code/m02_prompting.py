"""
Module 2 — From Models to Tools: prompting as a measurement instrument.
الوحدة 2 — التلقين كأداة قياس.

Provider-agnostic utilities. Every function that needs a model takes
`llm: Callable[[str], str]` so you can plug in Anthropic, OpenAI, vLLM, Ollama…

Example (Anthropic SDK):
    import anthropic
    client = anthropic.Anthropic()
    def llm(prompt: str) -> str:
        msg = client.messages.create(
            model="<pinned-model-version>", max_tokens=200, temperature=0,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text

Run directly for a demo with a mock model:  python code/m02_prompting.py
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from statistics import mean
from typing import Callable, Sequence

LLM = Callable[[str], str]


# ---------------------------------------------------------------------------
# Anatomy of a classification prompt
# ---------------------------------------------------------------------------

@dataclass
class ClassificationPrompt:
    """A fully specified classification prompt. Each field is an experimental design choice.

    role         : frames the task and domain
    task         : what exactly is measured (e.g. the AUTHOR's stance, not reported stance)
    labels       : label -> operational definition (your codebook)
    examples     : few-shot (text, label) pairs that anchor YOUR operationalisation
    edge_rules   : how to treat sarcasm, mixed signals, quotes, ambiguity
    chain_of_thought : ask for brief reasoning before the label (use selectively)
    """
    task: str
    labels: dict[str, str]
    role: str = "You are an expert annotator for social science research."
    examples: list[tuple[str, str]] = field(default_factory=list)
    edge_rules: list[str] = field(default_factory=list)
    chain_of_thought: bool = False

    def render(self, text: str, label_order: Sequence[str] | None = None) -> str:
        order = list(label_order) if label_order else list(self.labels)
        lines = [self.role, "", f"Task: {self.task}", "", "Categories:"]
        lines += [f"- {lab}: {self.labels[lab]}" for lab in order]
        if self.edge_rules:
            lines += ["", "Rules for difficult cases:"] + [f"- {r}" for r in self.edge_rules]
        if self.examples:
            lines += ["", "Examples:"]
            for ex_text, ex_label in self.examples:
                lines.append(f'Text: "{ex_text}"\nAnswer: {{"label": "{ex_label}"}}')
        schema = '{"reasoning": "<one or two sentences>", "label": "<category>"}' if self.chain_of_thought \
            else '{"label": "<category>"}'
        lines += ["", f"Respond ONLY with JSON: {schema}",
                  f"Allowed labels: {', '.join(order)}", "", f'Text: "{text}"', "Answer:"]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Structured outputs
# ---------------------------------------------------------------------------

class ParseError(ValueError):
    pass


def parse_label(raw: str, allowed: Sequence[str]) -> dict:
    """Parse and validate a JSON label response. Raises ParseError instead of guessing.

    Silent mis-parsing corrupts datasets at scale; failing loudly lets you log & retry.
    (Prefer the provider's guaranteed JSON/tool-use mode in production.)
    """
    match = re.search(r"\{.*\}", raw, flags=re.S)
    if not match:
        raise ParseError(f"No JSON object in response: {raw[:80]!r}")
    try:
        obj = json.loads(match.group(0))
    except json.JSONDecodeError as e:
        raise ParseError(str(e)) from e
    label = str(obj.get("label", "")).strip().lower()
    allowed_l = [a.lower() for a in allowed]
    if label not in allowed_l:
        raise ParseError(f"Label {label!r} not in {allowed}")
    obj["label"] = allowed[allowed_l.index(label)]
    return obj


def classify(llm: LLM, prompt: ClassificationPrompt, text: str, label_order: Sequence[str] | None = None,
             retries: int = 1) -> dict:
    last_err = None
    for _ in range(retries + 1):
        raw = llm(prompt.render(text, label_order))
        try:
            return parse_label(raw, list(prompt.labels))
        except ParseError as e:
            last_err = e
    return {"label": None, "error": str(last_err)}


# ---------------------------------------------------------------------------
# Prompt sensitivity experiment (Sclar et al., 2024)
# ---------------------------------------------------------------------------

def accuracy(pred: Sequence, gold: Sequence) -> float:
    return mean(p == g for p, g in zip(pred, gold))


def prompt_sensitivity_experiment(
    llm: LLM, variants: dict[str, ClassificationPrompt], texts: Sequence[str], gold: Sequence[str]
) -> dict:
    """Run semantically-equivalent prompt variants and report the RANGE, not the best one.

    Returns per-variant accuracy, the range, and the items whose label flips across variants.
    """
    preds = {name: [classify(llm, p, t)["label"] for t in texts] for name, p in variants.items()}
    accs = {name: accuracy(ps, gold) for name, ps in preds.items()}
    unstable = [i for i in range(len(texts)) if len({preds[n][i] for n in preds}) > 1]
    return {
        "accuracy_by_variant": accs,
        "min": min(accs.values()), "max": max(accs.values()),
        "range": max(accs.values()) - min(accs.values()),
        "unstable_items": unstable,
        "predictions": preds,
    }


def positional_bias_check(llm: LLM, prompt: ClassificationPrompt, texts: Sequence[str]) -> dict:
    """Rotate label order; if labels change with order, positional bias is present (Module 3)."""
    labels = list(prompt.labels)
    forward = [classify(llm, prompt, t, labels)["label"] for t in texts]
    reverse = [classify(llm, prompt, t, labels[::-1])["label"] for t in texts]
    flips = [i for i, (a, b) in enumerate(zip(forward, reverse)) if a != b]
    return {"flip_rate": len(flips) / max(len(texts), 1), "flipped_items": flips}


def selective_cot(llm: LLM, fast: ClassificationPrompt, cot: ClassificationPrompt, texts: Sequence[str],
                  is_uncertain: Callable[[str, dict], bool]) -> list[dict]:
    """Cost-aware reasoning: classify everything cheaply, re-run only uncertain items with CoT."""
    out = []
    for t in texts:
        r = classify(llm, fast, t)
        if r["label"] is None or is_uncertain(t, r):
            r = classify(llm, cot, t) | {"escalated": True}
        out.append(r)
    return out


# ---------------------------------------------------------------------------
# Demo with a mock model
# ---------------------------------------------------------------------------

def _mock_llm(prompt: str) -> str:
    """A deliberately imperfect keyword 'model' that misses sarcasm unless asked to reason."""
    text = prompt.rsplit('Text: "', 1)[-1].split('"')[0].lower()
    sarcastic = "🙄" in text or "really changed the world" in text
    positive = any(w in text for w in ["love", "great", "proud", "rocks", "changed the world"])
    if "reasoning" in prompt and sarcastic:
        return '{"reasoning": "Eye-roll and ironic phrasing signal sarcasm.", "label": "oppose"}'
    # positional bias: when unsure, pick the first listed label
    first = re.search(r"Allowed labels: (\w+)", prompt).group(1)
    if positive:
        return '{"label": "support"}'
    if any(w in text for w in ["hate", "waste", "pointless"]):
        return '{"label": "oppose"}'
    return f'{{"label": "{first}"}}'


def _demo() -> None:
    labels = {"support": "The author expresses approval of the Women's March.",
              "oppose": "The author expresses disapproval, including via sarcasm."}
    base = ClassificationPrompt(task="Classify the AUTHOR's stance toward the Women's March.", labels=labels,
                                edge_rules=["Sarcasm expresses the opposite of the literal words.",
                                            "Classify the author's stance, not stances they report."])
    variants = {
        "v1_base": base,
        "v2_fewshot": ClassificationPrompt(**{**base.__dict__, "examples": [("So proud to march today!", "support")]}),
        "v3_cot": ClassificationPrompt(**{**base.__dict__, "chain_of_thought": True}),
    }
    texts = ["I love this march!", "Wow, this march really changed the world 🙄", "Such a waste of a Saturday",
             "Marching downtown", "Proud of everyone who showed up"]
    gold = ["support", "oppose", "oppose", "support", "support"]
    res = prompt_sensitivity_experiment(_mock_llm, variants, texts, gold)
    print("=" * 70, "\nModule 2 demo — prompt sensitivity\n" + "=" * 70)
    for k, v in res["accuracy_by_variant"].items():
        print(f"  {k:12s} accuracy = {v:.2f}")
    print(f"  Report the RANGE: {res['min']:.2f}–{res['max']:.2f}; unstable items: {res['unstable_items']}")
    print("  Positional bias check:", positional_bias_check(_mock_llm, base, texts))
    print("\nRendered prompt (v3_cot):\n" + "-" * 40)
    print(variants["v3_cot"].render(texts[1]))


if __name__ == "__main__":
    _demo()
