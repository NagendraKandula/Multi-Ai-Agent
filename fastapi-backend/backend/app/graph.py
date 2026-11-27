"""LangGraph boardroom debate: supervisor picks speaker -> agent speaks -> loop."""
import re
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from .agents import BY_NAME, DISPLAY, ask

MAX_TURNS = 6
ROLE_HINTS = {
    "CTO": "Focus on tech feasibility and speed.",
    "CFO": "Focus on cost, ROI, and financial risk.",
    "CMO": "Focus on growth, users, and market impact.",
    "COO": "Focus on execution and operational efficiency.",
    "CPO": "Focus on product value and user experience.",
    "Legal": "Focus on compliance and risk exposure.",
}


class DebateState(TypedDict):
    context: str          # running transcript
    agent_names: list[str]
    rounds: list[dict]
    turn: int
    next: str             # agent id, or "END"


async def supervisor_node(state: DebateState) -> dict:
    if state["turn"] >= MAX_TURNS:
        return {"next": "END"}

    names = ", ".join(state["agent_names"])
    text = await ask("supervisor", f"""
{state['context']}

You are the meeting chairman.

Decide:
- Who should speak next
- OR end the meeting if enough discussion happened

Choose ONLY from: {names}

End ONLY if:
- Tradeoffs are discussed
- A direction is clear

Respond ONLY in one of these formats:
NEXT: <one of {names}>
END
""")
    if re.match(r"\s*END\b", text, re.I):
        return {"next": "END", "turn": state["turn"] + 1}

    m = re.search(r"NEXT:\s*(\w+)", text, re.I)
    picked = m.group(1).lower() if m else None
    allowed = {n.lower() for n in state["agent_names"]}
    if picked in allowed and picked in BY_NAME:
        return {"next": BY_NAME[picked], "turn": state["turn"] + 1}
    # invalid pick: retry (still counts as a turn, same as the old `continue`)
    return {"next": "supervisor", "turn": state["turn"] + 1}


def make_agent_node(agent_id: str):
    name = DISPLAY[agent_id]

    async def node(state: DebateState) -> dict:
        last_line = state["context"].strip().split("\n")[-1]
        reply = await ask(agent_id, f"""
{state['context']}

Latest statement:
{last_line}

You are the {name}.
{ROLE_HINTS.get(name, "")}

Instructions:
- Respond directly to the latest speaker
- Agree, disagree, or challenge
- Add a NEW point (do not repeat yourself)
- Be natural and conversational
- It's okay to disagree
- Keep it to 4-5 sentences max
""")
        rounds = state["rounds"] + [
            {"round": len(state["rounds"]) + 1, "messages": [{"agent": name, "content": reply}]}
        ]
        return {"context": f"{state['context']}\n{name}: {reply}", "rounds": rounds}

    return node


def _route(state: DebateState) -> str:
    return END if state["next"] == "END" else state["next"]


def build_graph():
    g = StateGraph(DebateState)
    g.add_node("supervisor", supervisor_node)
    for agent_id in DISPLAY:
        g.add_node(agent_id, make_agent_node(agent_id))
        g.add_edge(agent_id, "supervisor")
    g.add_edge(START, "supervisor")
    g.add_conditional_edges("supervisor", _route, [*DISPLAY.keys(), "supervisor", END])
    return g.compile()


debate_graph = build_graph()
