"""Tests for the course companion code. Run: python -m pytest tests -q"""
import asyncio
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

import m01_foundations as m1  # noqa: E402
import m02_prompting as m2  # noqa: E402
import m03_validation_and_scale as m3  # noqa: E402
import m04_rag as m4  # noqa: E402
import m05_react_agent as m5  # noqa: E402


# ----------------------------- Module 1 ------------------------------------

def test_cosine_similarity_bounds():
    a = np.array([1.0, 0.0])
    assert m1.cosine_similarity(a, a) == pytest.approx(1.0)
    assert m1.cosine_similarity(a, np.array([0.0, 1.0])) == pytest.approx(0.0)
    assert m1.cosine_similarity(a, -a) == pytest.approx(-1.0)


def test_causal_attention_is_lower_triangular_and_rows_sum_to_one():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(5, 4))
    _, w = m1.scaled_dot_product_attention(X, X, X, causal=True)
    assert np.allclose(np.triu(w, k=1), 0)
    assert np.allclose(w.sum(axis=1), 1)


def test_encoder_attention_is_bidirectional():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(4, 4))
    _, w = m1.scaled_dot_product_attention(X, X, X, causal=False)
    assert (w[np.triu_indices(4, k=1)] > 0).all()


def test_temperature_zero_is_greedy_and_high_temperature_flattens():
    logits = np.array([3.0, 1.0, 0.0])
    assert m1.softmax_with_temperature(logits, 0).tolist() == [1.0, 0.0, 0.0]
    low, high = m1.softmax_with_temperature(logits, 0.5), m1.softmax_with_temperature(logits, 5)
    assert low.max() > high.max()


def test_top_p_keeps_smallest_nucleus():
    probs = np.array([0.5, 0.3, 0.15, 0.05])
    out = m1.top_k_top_p_filter(probs, p=0.8)
    assert out[2] == 0 and out[3] == 0 and out.sum() == pytest.approx(1)


def test_perplexity_uniform_choice():
    assert m1.perplexity([0.05] * 20) == pytest.approx(20)


def test_bpe_learns_frequent_subwords():
    merges = m1.bpe_train(["low lower lowest"] * 10, num_merges=3)
    assert ("l", "o") in merges
    assert "".join(m1.bpe_encode("lowest", merges)).replace("</w>", "") == "lowest"


def test_kv_cache_matches_course_example():
    gb = m1.kv_cache_bytes(80, 8192, 8192) / 1e9
    assert 19 < gb < 23  # "roughly 20 GB"
    assert m1.kv_cache_bytes(80, 8192, 8192, gqa_group=8) * 8 == m1.kv_cache_bytes(80, 8192, 8192)


def test_attention_cost_is_quadratic():
    assert m1.attention_flops(1, 1, 200) == 4 * m1.attention_flops(1, 1, 100)


# ----------------------------- Module 2 ------------------------------------

def test_parse_label_validates_and_normalises():
    assert m2.parse_label('Sure! {"label": "Support"}', ["support", "oppose"])["label"] == "support"
    with pytest.raises(m2.ParseError):
        m2.parse_label("I think it's supportive", ["support", "oppose"])
    with pytest.raises(m2.ParseError):
        m2.parse_label('{"label": "neutral"}', ["support", "oppose"])


def test_prompt_render_contains_all_components():
    p = m2.ClassificationPrompt(task="t", labels={"a": "def a", "b": "def b"}, examples=[("x", "a")],
                                edge_rules=["rule"], chain_of_thought=True)
    txt = p.render("hello", label_order=["b", "a"])
    for part in ["def a", "def b", "rule", "Examples", "reasoning", "Allowed labels: b, a", 'Text: "hello"']:
        assert part in txt


# ----------------------------- Module 3 ------------------------------------

def test_cohens_kappa_hand_computed():
    assert m3.cohens_kappa([1, 1, 0, 0], [1, 0, 0, 0]) == pytest.approx(0.5)


def test_accuracy_trap_kappa_zero():
    gold = ["s"] * 80 + ["o"] * 20
    assert m3.accuracy(gold, ["s"] * 100) == pytest.approx(0.8)
    assert m3.cohens_kappa(gold, ["s"] * 100) == pytest.approx(0.0)


def test_krippendorff_alpha_hand_computed_and_perfect():
    assert m3.krippendorff_alpha_nominal([[1, 1], [1, 0], [0, 0], [0, 0]]) == pytest.approx(8 / 15)
    assert m3.krippendorff_alpha_nominal([["a", "a", None], ["b", "b", "b"]]) == pytest.approx(1.0)


def test_per_class_and_macro_f1():
    gold = ["a", "a", "b", "b"]
    pred = ["a", "b", "b", "b"]
    prf = m3.per_class_prf(gold, pred)
    assert prf["a"]["precision"] == 1.0 and prf["a"]["recall"] == 0.5
    assert prf["b"]["precision"] == pytest.approx(2 / 3) and prf["b"]["recall"] == 1.0
    assert m3.macro_f1(gold, pred) == pytest.approx((2 / 3 + 0.8) / 2)


def test_kappa_sample_size_matches_course_calculator():
    assert 190 <= m3.kappa_sample_size(0.70, 2, 0.10) <= 210  # course: ~200


def test_lora_params_match_course_calculator():
    assert m3.lora_trainable_params(2560, 36, 16) == pytest.approx(11.8e6, rel=0.01)


def test_cost_batch_discount_halves():
    pr = m3.Pricing("x", 1.0, 5.0)
    full = m3.estimate_cost(1000, 50, 100, 10, pr)["cost_usd"]
    half = m3.estimate_cost(1000, 50, 100, 10, pr, batch_discount=True)["cost_usd"]
    assert half == pytest.approx(full / 2)


def test_ensemble_and_routing():
    votes = m3.ensemble_vote([["a", "b"], ["a", "a"], ["a", "b"]])
    assert votes[0] == {"label": "a", "agreement": 1.0, "flag": False}
    assert votes[1]["label"] == "b" and votes[1]["flag"]
    auto, review = m3.confidence_routing([{"confidence": 0.9}, {"confidence": 0.5}])
    assert len(auto) == 1 and len(review) == 1


def test_split_is_disjoint_and_complete():
    tr, va, te = m3.train_val_test_split(range(100))
    assert len(tr) + len(va) + len(te) == 100
    assert not (set(tr) & set(va) or set(tr) & set(te) or set(va) & set(te))


def test_checkpointed_pipeline_resumes(tmp_path):
    calls = []

    async def clf(item):
        calls.append(item["id"])
        return {"label": "x"}

    items = [{"id": i} for i in range(10)]
    ck = tmp_path / "ck.jsonl"
    asyncio.run(m3.run_with_checkpoints(items[:6], clf, ck))
    asyncio.run(m3.run_with_checkpoints(items, clf, ck))
    assert sorted(calls) == list(range(10))  # nothing classified twice
    assert len(ck.read_text().splitlines()) == 10


# ----------------------------- Module 4 ------------------------------------

def test_chunking_overlap():
    text = " ".join(str(i) for i in range(25))
    chunks = m4.chunk_document(text, "d", size=10, overlap=5)
    assert chunks[0].text.split()[-5:] == chunks[1].text.split()[:5]
    assert chunks[-1].text.split()[-1] == "24"


def test_retrieval_metrics():
    ret = ["a", "x", "b", "y"]
    rel = {"a", "b", "c"}
    assert m4.precision_at_k(ret, rel, 4) == 0.5
    assert m4.recall_at_k(ret, rel, 4) == pytest.approx(2 / 3)
    assert m4.reciprocal_rank(["x", "a"], rel) == 0.5
    assert m4.mean_reciprocal_rank([(["a"], rel), (["x", "a"], rel)]) == pytest.approx(0.75)


def test_index_retrieves_relevant_chunk_and_filters():
    chunks = [m4.Chunk("eu", "European Union risk based AI act", {"region": "eu"}),
              m4.Chunk("us", "United States executive orders on AI", {"region": "us"})]
    emb = m4.TfidfEmbedder().fit([c.text for c in chunks])
    idx = m4.VectorIndex(emb)
    idx.add(chunks)
    assert idx.search("European AI act", k=1)[0][0].id == "eu"
    assert idx.search("European AI act", k=1, where=lambda m: m["region"] == "us")[0][0].id == "us"


def test_provenance_flags_ungrounded_sentence():
    chunks = [m4.Chunk("p1", "The EU uses a risk based approach to AI regulation.")]
    emb = m4.TfidfEmbedder().fit([c.text for c in chunks] + ["Japan banned generative models"])
    prov = m4.provenance_check("The EU uses a risk based approach. Japan banned generative models.",
                               [(chunks[0], 1.0)], emb, threshold=0.3)
    assert prov[0]["grounded"] and not prov[1]["grounded"]


def test_extraction_verification_catches_fabricated_quote():
    src = "Smith (2020) found that high-skilled immigration increases wages in some sectors."
    res = m4.verify_extraction([{"content": "x", "quote": "Smith found nothing"}], src)
    assert res[0]["quote_found"] is False and res[0]["flag"]


def test_triad_diagnosis_points_to_retrieval():
    assert "RETRIEVAL" in m4.diagnose_rag_triad(0.85, 0.92, 0.54)


# ----------------------------- Module 5 ------------------------------------

def test_parser_variants():
    a = m5.parse_react("Thought: t\nAction: search_literature\nAction Input: foo bar")
    assert (a.kind, a.action, a.action_input) == ("action", "search_literature", "foo bar")
    assert m5.parse_react("Thought: done\nFinal Answer: 42 [d1]").final == "42 [d1]"
    assert m5.parse_react("let me search").kind == "invalid"


def test_safe_calculate_rejects_code():
    assert m5.safe_calculate("3 * (4 + 2)") == "18"
    assert m5.safe_calculate("__import__('os')").startswith("ERROR")


def _agent(script, **kw):
    tools = [m5.Tool("search_literature", "search", m5.search_literature, True)]
    return m5.ReActAgent(m5._ScriptedLLM(script), tools, **kw)


def test_step_limit_stops_runaway_agent():
    run = _agent(["Thought: x\nAction: search_literature\nAction Input: q{}".format(i) for i in range(20)],
                 max_steps=4).run("q")
    assert run.stop_reason == "step_limit" and len(run.steps) == 4


def test_minimum_evidence_rule_rejects_premature_answer():
    script = ["Thought: t\nFinal Answer: guess",
              "Thought: t\nAction: search_literature\nAction Input: facebook",
              "Thought: t\nAction: search_literature\nAction Input: twitter",
              "Thought: t\nFinal Answer: mixed [doc1] [doc2]."]
    run = _agent(script, min_evidence_calls=2).run("q")
    assert run.final_answer == "mixed [doc1] [doc2]."
    assert "rejected" in run.steps[0].note


def test_redundant_actions_do_not_count_as_evidence():
    script = ["Thought: t\nAction: search_literature\nAction Input: facebook",
              "Thought: t\nAction: search_literature\nAction Input: facebook",
              "Thought: t\nFinal Answer: x [doc1].",
              "Thought: t\nAction: search_literature\nAction Input: twitter",
              "Thought: t\nFinal Answer: y [doc1]."]
    run = _agent(script, min_evidence_calls=2).run("q")
    assert run.final_answer == "y [doc1]."


def test_format_drift_gives_up_after_limit():
    run = _agent(["blah"] * 10, max_format_errors=2).run("q")
    assert run.stop_reason == "format_drift"


def test_provenance_detects_fabricated_citation():
    run = m5.AgentRun("q", final_answer="Claim [doc9].")
    run.steps.append(m5.Step(1, "", m5.Parsed("action", action="search_literature"), observation="[doc1] text"))
    res = m5.verify_agent_provenance(run)
    assert not res["ok"] and res["unsupported_citations"] == ["doc9"]
