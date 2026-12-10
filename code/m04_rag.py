"""
Module 4 — Extraction, Summarization & RAG.
الوحدة 4 — الاستخراج، التلخيص، والتوليد المعزز بالاسترجاع.

A complete, dependency-light RAG pipeline: chunk -> embed -> index -> retrieve -> generate,
plus retrieval metrics, faithfulness checks and a provenance check.

The default embedder is TF-IDF in NumPy so everything runs offline. For real work swap in a
sentence-transformer (the course notebook uses all-MiniLM-L6-v2) and FAISS:

    from sentence_transformers import SentenceTransformer
    st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    embed = lambda texts: st.encode(list(texts), normalize_embeddings=True)

Run directly for a demo:  python code/m04_rag.py
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Sequence

import numpy as np

LLM = Callable[[str], str]
Embedder = Callable[[Sequence[str]], np.ndarray]

_WORD = re.compile(r"\w+", flags=re.UNICODE)


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in _WORD.findall(text)]


# ---------------------------------------------------------------------------
# Step 1: chunking
# ---------------------------------------------------------------------------

@dataclass
class Chunk:
    id: str
    text: str
    metadata: dict = field(default_factory=dict)


def chunk_document(text: str, doc_id: str, size: int = 150, overlap: int = 50, metadata: dict | None = None) -> list[Chunk]:
    """Word-window chunking with overlap.

    Small chunks (100–200 words): precise but lose context/qualifications.
    Large chunks (500–1000): keep context but dilute relevance.
    Overlap (50–100) keeps boundary-spanning claims intact in at least one chunk.
    Metadata (title, author, year, party...) enables filtered retrieval.
    """
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    words = text.split()
    chunks, start, i = [], 0, 0
    while start < len(words):
        piece = " ".join(words[start:start + size])
        chunks.append(Chunk(f"{doc_id}#{i}", piece, {**(metadata or {}), "doc_id": doc_id, "start_word": start}))
        if start + size >= len(words):
            break
        start += size - overlap
        i += 1
    return chunks


def contextualize_chunks(chunks: Sequence[Chunk], doc_summary: str) -> list[Chunk]:
    """'Contextual retrieval' (Anthropic, 2024): prepend a short document summary before embedding."""
    return [Chunk(c.id, f"[Document context: {doc_summary}]\n{c.text}", c.metadata) for c in chunks]


# ---------------------------------------------------------------------------
# Step 2: embedding & indexing
# ---------------------------------------------------------------------------

class TfidfEmbedder:
    """Offline stand-in for a sentence-transformer. Fit on the corpus, then call on any texts."""

    def __init__(self) -> None:
        self.vocab: dict[str, int] = {}
        self.idf: np.ndarray | None = None

    def fit(self, texts: Sequence[str]) -> "TfidfEmbedder":
        df: Counter = Counter()
        for t in texts:
            df.update(set(_tokens(t)))
        self.vocab = {w: i for i, w in enumerate(sorted(df))}
        n = len(texts)
        self.idf = np.array([math.log((1 + n) / (1 + df[w])) + 1 for w in sorted(df)])
        return self

    def __call__(self, texts: Sequence[str]) -> np.ndarray:
        m = np.zeros((len(texts), len(self.vocab)))
        for r, t in enumerate(texts):
            for w, c in Counter(_tokens(t)).items():
                if w in self.vocab:
                    m[r, self.vocab[w]] = c
        m *= self.idf
        norms = np.linalg.norm(m, axis=1, keepdims=True)
        return m / np.where(norms == 0, 1, norms)


class VectorIndex:
    """Exact cosine nearest-neighbour index (what FAISS IndexFlatIP does on normalised vectors)."""

    def __init__(self, embed: Embedder) -> None:
        self.embed = embed
        self.chunks: list[Chunk] = []
        self.matrix: np.ndarray | None = None

    def add(self, chunks: Sequence[Chunk]) -> None:
        self.chunks.extend(chunks)
        self.matrix = self.embed([c.text for c in self.chunks])

    def search(self, query: str, k: int = 5, where: Callable[[dict], bool] | None = None) -> list[tuple[Chunk, float]]:
        """Step 3: retrieve top-k chunks; `where` filters on metadata (e.g. lambda m: m['year'] >= 2020)."""
        q = self.embed([query])[0]
        scores = self.matrix @ q
        order = np.argsort(scores)[::-1]
        out = []
        for i in order:
            if where and not where(self.chunks[i].metadata):
                continue
            out.append((self.chunks[i], float(scores[i])))
            if len(out) == k:
                break
        return out


# ---------------------------------------------------------------------------
# Step 4: grounded generation
# ---------------------------------------------------------------------------

def build_rag_prompt(question: str, retrieved: Sequence[tuple[Chunk, float]]) -> str:
    """Enforce the two constraints: (1) use ONLY the passages, (2) cite the passage for every claim."""
    passages = "\n\n".join(f"[{i + 1}] (source: {c.id})\n{c.text}" for i, (c, _) in enumerate(retrieved))
    return (
        "Answer the research question using ONLY the passages below.\n"
        "Rules:\n"
        "- Every sentence must end with the passage number(s) it relies on, e.g. [2].\n"
        "- If the passages do not contain the answer, say exactly: "
        "\"The provided passages do not contain enough information.\"\n"
        "- Do not use outside knowledge. Preserve qualifications (scope, conditions, uncertainty).\n\n"
        f"Passages:\n{passages}\n\nQuestion: {question}\nAnswer:"
    )


def rag_answer(llm: LLM, index: VectorIndex, question: str, k: int = 5) -> dict:
    retrieved = index.search(question, k)
    answer = llm(build_rag_prompt(question, retrieved))
    return {"question": question, "answer": answer, "retrieved": retrieved}


# ---------------------------------------------------------------------------
# Retrieval metrics
# ---------------------------------------------------------------------------

def precision_at_k(retrieved_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    top = list(retrieved_ids)[:k]
    return sum(r in relevant_ids for r in top) / k


def recall_at_k(retrieved_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    if not relevant_ids:
        return 0.0
    return len(set(list(retrieved_ids)[:k]) & relevant_ids) / len(relevant_ids)


def reciprocal_rank(retrieved_ids: Sequence[str], relevant_ids: set[str]) -> float:
    for rank, r in enumerate(retrieved_ids, start=1):
        if r in relevant_ids:
            return 1 / rank
    return 0.0


def mean_reciprocal_rank(runs: Sequence[tuple[Sequence[str], set[str]]]) -> float:
    return sum(reciprocal_rank(r, rel) for r, rel in runs) / len(runs)


# ---------------------------------------------------------------------------
# Faithfulness & provenance
# ---------------------------------------------------------------------------

def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?؟])\s+", text) if s.strip()]


def lexical_support(claim: str, source: str) -> float:
    """String-matching faithfulness: share of the claim's content words found in the source.
    Fast but brittle (misses paraphrase) — combine with an LLM judge."""
    stop = {"the", "a", "an", "of", "and", "or", "to", "in", "on", "that", "is", "are", "was", "were", "for", "with"}
    words = [w for w in _tokens(claim) if w not in stop]
    if not words:
        return 0.0
    src = set(_tokens(source))
    return sum(w in src for w in words) / len(words)


def provenance_check(answer: str, retrieved: Sequence[tuple[Chunk, float]], embed: Embedder,
                     threshold: float = 0.3) -> list[dict]:
    """Match each answer sentence to its closest retrieved passage; flag low-similarity sentences
    as potentially ungrounded (may come from training data — or be a heavy paraphrase). Review, don't discard blindly."""
    sents = split_sentences(answer)
    if not sents or not retrieved:
        return []
    S = embed(sents)
    P = embed([c.text for c, _ in retrieved])
    sims = S @ P.T
    out = []
    for i, s in enumerate(sents):
        j = int(np.argmax(sims[i]))
        out.append({"sentence": s, "best_source": retrieved[j][0].id, "similarity": round(float(sims[i, j]), 3),
                    "grounded": bool(sims[i, j] >= threshold)})
    return out


def faithfulness_score(provenance: Sequence[dict]) -> float:
    """Share of answer sentences judged grounded (target ≥ 0.9 for publication-grade work)."""
    return sum(p["grounded"] for p in provenance) / max(len(provenance), 1)


JUDGE_PROMPT = """You are verifying faithfulness. Given a SOURCE passage and a CLAIM, answer with JSON:
{{"verdict": "supported" | "partially_supported" | "not_supported", "issue": "none" | "hallucination" | "distortion", "explanation": "<short>"}}
"partially_supported" means the claim drops or changes a qualification (distortion).

SOURCE:
{source}

CLAIM:
{claim}
"""


def llm_judge_faithfulness(llm: LLM, claim: str, source: str) -> dict:
    """LLM-as-judge check. Remember: judge choice and prompt wording shift scores — validate the judge."""
    raw = llm(JUDGE_PROMPT.format(source=source, claim=claim))
    m = re.search(r"\{.*\}", raw, flags=re.S)
    return json.loads(m.group(0)) if m else {"verdict": "unparseable", "raw": raw}


# ---------------------------------------------------------------------------
# Information extraction with provenance
# ---------------------------------------------------------------------------

EXTRACTION_PROMPT = """Extract information from the passage according to this codebook.

Categories:
- claim: a substantive assertion the authors make themselves.
- cited_finding: a result the authors attribute to other research (include the citation).
- method: a methodological approach used or discussed.

Return JSON: {{"items": [{{"category": "...", "content": "...", "quote": "<exact supporting text copied from the passage>"}}]}}
Only extract what is explicitly in the passage. Keep all qualifications (scope, conditions, hedges).

Passage:
{passage}
"""


def verify_extraction(items: Sequence[dict], source: str, min_support: float = 0.8) -> list[dict]:
    """Check every extracted item against the source:
    - quote must appear verbatim (whitespace-normalised) -> catches fabricated quotes (hallucination)
    - content words should be supported by the source -> rough distortion signal
    Omission can only be measured against a human gold standard (see omission_rate)."""
    norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
    src = norm(source)
    out = []
    for it in items:
        quote_ok = bool(it.get("quote")) and norm(it["quote"]) in src
        support = lexical_support(it.get("content", ""), source)
        out.append({**it, "quote_found": quote_ok, "content_support": round(support, 2),
                    "flag": (not quote_ok) or support < min_support})
    return out


def omission_rate(extracted_contents: Sequence[str], gold_contents: Sequence[str], match_threshold: float = 0.6) -> float:
    """Share of gold items with no sufficiently similar extracted item."""
    missed = 0
    for g in gold_contents:
        if not any(lexical_support(g, e) >= match_threshold for e in extracted_contents):
            missed += 1
    return missed / max(len(gold_contents), 1)


def diagnose_rag_triad(context_relevancy: float, faithfulness: float, answer_relevancy: float, ok: float = 0.8) -> str:
    """Point to the layer to fix first."""
    if context_relevancy < ok or (faithfulness >= ok and answer_relevancy < ok):
        return "Fix RETRIEVAL first (chunk size, k, embedding model, query rephrasing, metadata filters)."
    if faithfulness < ok:
        return "Fix GENERATION (source-only + citation constraints, stronger model)."
    if answer_relevancy < ok:
        return "Fix the PROMPT TEMPLATE (does it actually ask the question?)."
    return "All three layers above threshold — now audit a stratified sample manually."


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

_CORPUS = {
    "eu_ai_act": ("The European Union adopted a risk-based approach to AI governance. The AI Act classifies systems "
                  "by risk level and imposes strict obligations on high-risk applications such as biometric "
                  "identification. Critics argue that compliance costs may favour large firms."),
    "us_governance": ("In the United States, AI governance has relied largely on executive orders and voluntary "
                      "commitments from industry. Scholars describe this as a fragmented, sector-specific model "
                      "with limited democratic oversight by the legislature."),
    "china_governance": ("China regulates AI through targeted rules on recommendation algorithms and generative "
                         "models, emphasising state control over information and content security."),
    "accountability": ("Smith (2020) found that high-skilled immigration increases wages in some sectors. "
                       "This passage is about labour markets, not AI governance."),
}


def _mock_llm(prompt: str) -> str:
    if "Passages:" in prompt:
        return ("The EU follows a risk-based approach with strict obligations for high-risk systems [1]. "
                "The US relies on executive orders and voluntary industry commitments [2]. "
                "Japan has banned all generative AI since 2019.")  # <- deliberate hallucination
    return "{}"


def _demo() -> None:
    print("=" * 70, "\nModule 4 demo — RAG pipeline\n" + "=" * 70)
    chunks = [c for doc_id, text in _CORPUS.items() for c in chunk_document(text, doc_id, size=30, overlap=10,
                                                                          metadata={"topic": doc_id})]
    embed = TfidfEmbedder().fit([c.text for c in chunks])
    index = VectorIndex(embed)
    index.add(chunks)

    q = "How do the EU and the US approach AI governance?"
    res = rag_answer(_mock_llm, index, q, k=3)
    ids = [c.id for c, _ in res["retrieved"]]
    print("Retrieved:", [(c.id, round(s, 2)) for c, s in res["retrieved"]])
    relevant = {c.id for c in chunks if c.metadata["doc_id"] in {"eu_ai_act", "us_governance"}}
    print(f"Precision@3={precision_at_k(ids, relevant, 3):.2f}  Recall@3={recall_at_k(ids, relevant, 3):.2f}  "
          f"RR={reciprocal_rank(ids, relevant):.2f}")
    print("\nAnswer:", res["answer"])
    prov = provenance_check(res["answer"], res["retrieved"], embed, threshold=0.25)
    for p in prov:
        print(f"  {'✔' if p['grounded'] else '✘ FLAG'}  sim={p['similarity']:.2f}  {p['sentence'][:70]}")
    print(f"Faithfulness (provenance) = {faithfulness_score(prov):.2f}")

    print("\nExtraction verification (distortion example):")
    items = [{"category": "cited_finding", "content": "Smith (2020) found that immigration increases wages",
              "quote": "Smith (2020) found that high-skilled immigration increases wages in some sectors."},
             {"category": "claim", "content": "AI regulation reduces innovation", "quote": "AI regulation reduces innovation"}]
    for v in verify_extraction(items, _CORPUS["accountability"]):
        print(f"  quote_found={v['quote_found']} support={v['content_support']} flag={v['flag']} :: {v['content']}")
    print("  NB: item 1 passes lexical checks but DROPS the qualifiers 'high-skilled' and 'in some sectors'"
          " — exactly the subtle distortion automated metrics miss. Manual review decides.")
    print("\nTriad diagnosis (0.92 faithfulness, 0.54 answer relevancy):", diagnose_rag_triad(0.85, 0.92, 0.54))


if __name__ == "__main__":
    _demo()
