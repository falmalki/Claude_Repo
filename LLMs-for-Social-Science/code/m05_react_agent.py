"""
Module 5 — Agentic Workflows: a ReAct agent built from scratch, with safeguards.
الوحدة 5 — وكيل ReAct من الصفر مع الضمانات.

Components (as in the course):
  1. system prompt  — role, tools, exact Thought/Action/Action Input format, behavioural rules
  2. parser         — extracts Action / Action Input or Final Answer from model text
  3. loop           — call model, parse, run tool, append Observation, repeat
Safeguards: step budget (+ warning at N-2), minimum-evidence rule, format-drift recovery,
redundant-action detection, post-hoc provenance verification, full trajectory log, cost tracking.

Text-parsed ReAct is used here for teaching. In production prefer native tool calling
(JSON-schema tools), which eliminates format drift — the other failure modes remain.

Run directly for a demo with a scripted mock model:  python code/m05_react_agent.py
"""
from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass, field
from typing import Callable, Sequence

LLM = Callable[[str], str]


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@dataclass
class Tool:
    name: str
    description: str
    func: Callable[[str], str]
    is_evidence: bool = False  # does this tool return source evidence (counts toward minimum-evidence rule)?


_SAFE_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
             ast.Pow: operator.pow, ast.USub: operator.neg, ast.Mod: operator.mod}


def safe_calculate(expr: str) -> str:
    """Evaluate arithmetic safely (never use eval() on model output)."""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
            return _SAFE_OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_OPS:
            return _SAFE_OPS[type(node.op)](ev(node.operand))
        raise ValueError("unsupported expression")
    try:
        return str(ev(ast.parse(expr.strip(), mode="eval").body))
    except Exception as e:
        return f"ERROR: {e}"


# ---------------------------------------------------------------------------
# 1. System prompt
# ---------------------------------------------------------------------------

def build_system_prompt(tools: Sequence[Tool], max_steps: int) -> str:
    tool_lines = "\n".join(f"- {t.name}: {t.description}" for t in tools)
    return f"""You are a careful research assistant for social science. Answer the user's question using the tools.

Available tools:
{tool_lines}

Use EXACTLY this format, one tool call per turn:
Thought: <reason about what you need next>
Action: <one tool name from the list>
Action Input: <plain-text input for the tool>

When you have enough evidence, respond with:
Thought: <why the evidence is sufficient>
Final Answer: <answer; cite the source id in [brackets] after every claim>

Rules:
- Never invent information. Only state what tool Observations support.
- If the tools return nothing relevant, say the corpus does not contain the answer.
- Do not repeat an identical action.
- You have at most {max_steps} steps."""


# ---------------------------------------------------------------------------
# 2. Parser
# ---------------------------------------------------------------------------

@dataclass
class Parsed:
    kind: str  # "action" | "final" | "invalid"
    thought: str = ""
    action: str = ""
    action_input: str = ""
    final: str = ""


def parse_react(text: str) -> Parsed:
    thought = (re.search(r"Thought:\s*(.*?)(?:\n(?:Action|Final Answer):|\Z)", text, re.S) or [None, ""])[1]
    final = re.search(r"Final Answer:\s*(.*)", text, re.S)
    if final:
        return Parsed("final", thought.strip(), final=final.group(1).strip())
    act = re.search(r"Action:\s*([\w\-]+)", text)
    inp = re.search(r"Action Input:\s*(.*?)(?:\n(?:Observation|Thought):|\Z)", text, re.S)
    if act and inp:
        return Parsed("action", thought.strip(), act.group(1).strip(), inp.group(1).strip())
    return Parsed("invalid", thought.strip())


# ---------------------------------------------------------------------------
# 3. Loop with safeguards
# ---------------------------------------------------------------------------

@dataclass
class Step:
    n: int
    model_output: str
    parsed: Parsed
    observation: str = ""
    note: str = ""


@dataclass
class AgentRun:
    question: str
    steps: list[Step] = field(default_factory=list)
    final_answer: str | None = None
    stop_reason: str = ""
    llm_calls: int = 0
    prompt_chars: int = 0  # proxy for token cost

    @property
    def tool_calls(self) -> list[Step]:
        return [s for s in self.steps if s.parsed.kind == "action"]

    def trace(self) -> str:
        lines = [f"QUESTION: {self.question}"]
        for s in self.steps:
            p = s.parsed
            if p.kind == "action":
                lines.append(f"[{s.n}] Thought: {p.thought}\n    Action: {p.action}({p.action_input!r})\n"
                             f"    Observation: {s.observation[:160]}")
            elif p.kind == "final":
                lines.append(f"[{s.n}] Thought: {p.thought}\n    FINAL: {p.final}")
            else:
                lines.append(f"[{s.n}] INVALID FORMAT -> {s.note}")
            if s.note and p.kind != "invalid":
                lines.append(f"    note: {s.note}")
        lines.append(f"STOP REASON: {self.stop_reason} | tool calls: {len(self.tool_calls)} | LLM calls: {self.llm_calls}")
        return "\n".join(lines)


class ReActAgent:
    def __init__(self, llm: LLM, tools: Sequence[Tool], max_steps: int = 8, min_evidence_calls: int = 2,
                 max_format_errors: int = 2) -> None:
        self.llm = llm
        self.tools = {t.name: t for t in tools}
        self.max_steps = max_steps
        self.min_evidence_calls = min_evidence_calls
        self.max_format_errors = max_format_errors
        self.system = build_system_prompt(tools, max_steps)

    def run(self, question: str) -> AgentRun:
        run = AgentRun(question)
        transcript = f"{self.system}\n\nQuestion: {question}\n"
        seen_actions: set[tuple[str, str]] = set()
        format_errors = 0

        for n in range(1, self.max_steps + 1):
            # Safeguard: budget awareness at N-2
            if n == self.max_steps - 1:
                transcript += "\n[System: You have 2 steps remaining. Summarize your findings soon.]\n"
            output = self.llm(transcript)
            run.llm_calls += 1
            run.prompt_chars += len(transcript)
            p = parse_react(output)
            step = Step(n, output, p)
            run.steps.append(step)

            if p.kind == "invalid":  # Safeguard: format drift recovery
                format_errors += 1
                step.note = "re-injected format reminder"
                if format_errors > self.max_format_errors:
                    run.stop_reason = "format_drift"
                    return run
                transcript += (f"\n{output}\n[System: Invalid format. Reply with 'Thought:' then either "
                               "'Action:' + 'Action Input:' or 'Final Answer:'.]\n")
                continue

            if p.kind == "final":
                evidence = sum(1 for s in run.tool_calls
                               if s.parsed.action in self.tools and self.tools[s.parsed.action].is_evidence
                               and "redundant" not in s.note and not s.observation.startswith("ERROR"))
                if evidence < self.min_evidence_calls and n < self.max_steps:  # Safeguard: minimum evidence
                    step.note = f"rejected: only {evidence} evidence call(s), need {self.min_evidence_calls}"
                    transcript += (f"\n{output}\n[System: Not enough evidence yet. Search at least "
                                   f"{self.min_evidence_calls} times before answering.]\n")
                    continue
                run.final_answer = p.final
                run.stop_reason = "answered"
                return run

            # action
            key = (p.action, p.action_input.lower())
            if p.action not in self.tools:
                obs = f"ERROR: unknown tool '{p.action}'. Choose one of {list(self.tools)}."
            elif key in seen_actions:  # Safeguard: redundant action
                obs = "WARNING: you already ran this exact action. Try a different query or answer."
                step.note = "redundant action blocked"
            else:
                seen_actions.add(key)
                try:
                    obs = self.tools[p.action].func(p.action_input)
                except Exception as e:
                    obs = f"ERROR: tool failed: {e}"
            step.observation = obs
            transcript += f"\n{output.strip()}\nObservation: {obs}\n"

        run.stop_reason = "step_limit"
        return run


# ---------------------------------------------------------------------------
# Post-hoc evaluation: provenance & trajectory review
# ---------------------------------------------------------------------------

def verify_agent_provenance(run: AgentRun) -> dict:
    """Every [source-id] cited in the final answer must appear in some tool Observation,
    and every sentence should carry a citation. Grounded citations are NECESSARY, not SUFFICIENT:
    a human still checks the interpretation."""
    if not run.final_answer:
        return {"ok": False, "reason": "no final answer"}
    observed = " ".join(s.observation for s in run.tool_calls)
    cited = re.findall(r"\[([^\]]+)\]", run.final_answer)
    unsupported = [c for c in cited if c not in observed]
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", run.final_answer) if s.strip()]
    uncited = [s for s in sentences if not re.search(r"\[[^\]]+\]", s)]
    return {"ok": not unsupported and not uncited, "cited": cited, "unsupported_citations": unsupported,
            "uncited_sentences": uncited}


def trajectory_review(run: AgentRun, required_tools: Sequence[str] = ("search_literature",)) -> dict:
    """The three trajectory questions from the course, as an automatic first pass:
    1) defensible path? 2) claims grounded in observations? 3) stopped for the right reason?"""
    used = [s.parsed.action for s in run.tool_calls]
    prov = verify_agent_provenance(run)
    return {
        "defensible_path": all(t in used for t in required_tools),
        "grounded": prov.get("ok", False),
        "right_stop_reason": run.stop_reason == "answered",
        "n_tool_calls": len(used),
        "redundant_blocked": sum("redundant" in s.note for s in run.steps),
        "cost_proxy_chars": run.prompt_chars,
    }


def run_task_battery(agent: ReActAgent, battery: Sequence[dict]) -> list[dict]:
    """Regression test: fixed questions with known answers, re-run after ANY prompt/model/tool change.
    battery item: {"question": str, "expected_keywords": [...]}"""
    rows = []
    for item in battery:
        run = agent.run(item["question"])
        ans = (run.final_answer or "").lower()
        correct = all(k.lower() in ans for k in item.get("expected_keywords", []))
        rows.append({"question": item["question"], "correct": correct, **trajectory_review(run)})
    return rows


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

# Toy corpus: one-line paraphrases for demonstration only — read the original studies before citing them.
_DOCS = {
    "doc1": "Allcott et al. find that deactivating Facebook reduced polarization of policy views modestly.",
    "doc2": "Bail et al. show that exposure to opposing views on Twitter can increase political polarization.",
    "doc3": "Guess et al. report that changing feed algorithms had little effect on polarization in 2020.",
}


def search_literature(query: str) -> str:
    q = set(re.findall(r"\w+", query.lower()))
    hits = [(len(q & set(re.findall(r"\w+", t.lower()))), d, t) for d, t in _DOCS.items()]
    hits = [h for h in sorted(hits, reverse=True) if h[0] > 0][:2]
    return " | ".join(f"[{d}] {t}" for _, d, t in hits) or "No relevant passages found."


class _ScriptedLLM:
    """Plays back a fixed sequence of outputs (to demonstrate safeguards deterministically)."""

    def __init__(self, outputs: Sequence[str]) -> None:
        self.outputs, self.i = list(outputs), 0

    def __call__(self, prompt: str) -> str:
        out = self.outputs[min(self.i, len(self.outputs) - 1)]
        self.i += 1
        return out


def _demo() -> None:
    tools = [
        Tool("search_literature", "Search the political-science corpus. Input: a search query.", search_literature, True),
        Tool("calculate", "Evaluate an arithmetic expression. Input: e.g. '3 * (4 + 2)'.", safe_calculate),
    ]
    script = [
        "Thought: I should answer directly.\nFinal Answer: Social media clearly increases polarization.",  # premature
        "Thought: Search first.\nAction: search_literature\nAction Input: social media polarization",
        "I think I'll look for Facebook stuff now",  # format drift
        "Thought: Search for platform experiments.\nAction: search_literature\nAction Input: social media polarization",  # redundant
        "Thought: Different query.\nAction: search_literature\nAction Input: Facebook deactivation feed algorithm",
        "Thought: I have evidence from several studies.\nFinal Answer: Evidence is mixed: exposure to opposing "
        "views increased polarization on Twitter [doc2]. Facebook deactivation reduced it modestly [doc1]. "
        "Feed-algorithm changes had little effect [doc3].",
    ]
    agent = ReActAgent(_ScriptedLLM(script), tools, max_steps=8, min_evidence_calls=2)
    run = agent.run("Does social media increase political polarization?")
    print("=" * 70, "\nModule 5 demo — ReAct agent with safeguards\n" + "=" * 70)
    print(run.trace())
    print("\nProvenance:", verify_agent_provenance(run))
    print("Trajectory review:", trajectory_review(run))


if __name__ == "__main__":
    _demo()
