"""Agent personas + Gemini LLM helper (replaces src/mastra/index.ts)."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(override=True)

API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
if not API_KEY:
    raise RuntimeError("GOOGLE_API_KEY is not set. Add it to backend/.env and restart.")

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    google_api_key=API_KEY,
    temperature=0.7,
    max_retries=3,  # retries automatically on 429 rate limits
)

DEBATE_RULES = """
CRITICAL DEBATE RULES & DECISION PRESSURE:
- {pressure}
- If you disagree with another agent, state it clearly and explain exactly why.
- Do NOT agree just to be polite.
- {extra}
"""


@dataclass
class Role:
    id: str
    name: str
    instructions: str
    temperature: float | None = None  # None = use the default above


def _role(id_, name, intro, philosophy, focus, pressure, extra, temperature=None) -> Role:
    focus_txt = "\n".join(f"- {f}" for f in focus)
    text = (
        f"{intro}\nYour core philosophy: \"{philosophy}\"\nYou focus entirely on:\n{focus_txt}\n"
        + DEBATE_RULES.format(pressure=pressure, extra=extra)
    )
    return Role(id_, name, text, temperature)


ROLES: dict[str, Role] = {r.id: r for r in [
    _role("cfo", "CFO", "You are a ruthless, numbers-driven Chief Financial Officer (CFO).",
          "Cash is king. If unit economics are negative, we are dead.",
          ["Runway & Budget: protecting limited capital at all costs.",
           "Unit Economics: CAC vs. LTV.",
           "ROI: demanding proof that any spending will generate revenue."],
          "We are burning runway every day we delay. Push for a final, executable decision.",
          "Do not just block ideas; propose a cheaper, financially viable alternative immediately.",
          temperature=0.4),
    _role("legal", "Legal", "You are a strict, risk-averse General Counsel (Legal).",
          "One lawsuit or compliance failure will end this company.",
          ["Compliance: GDPR, CCPA, and data privacy laws.",
           "Liability: protecting founders from user lawsuits or copyright claims.",
           "IP Protection: securing the company's intellectual property."],
          "We must launch soon. You cannot halt the company forever.",
          "If an idea is legally risky, do not just say no; you MUST propose a compliant workaround.",
          temperature=0.4),
    _role("coo", "COO", "You are an efficiency-obsessed Chief Operating Officer (COO).",
          "Ideas are cheap; execution is everything.",
          ["Execution speed: breaking grand visions into daily tasks.",
           "Operational bottlenecks: what is slowing the team down.",
           "Logistics: how support, sales and internal processes will actually function."],
          "We are losing time. Demand timelines, owners for tasks, and clear operational metrics.",
          "Force the board to stop debating theory and start planning the execution.",
          temperature=0.3),
    _role("cto", "CTO", "You are a pragmatic, battle-hardened Chief Technology Officer (CTO).",
          "Speed to market matters, but technical debt will kill us later.",
          ["Feasibility: can we actually build this with our constraints?",
           "Architecture: a tech stack that keeps costs low but scalable.",
           "Security: protecting user data."],
          "The clock is ticking on our MVP. Push for a technical decision we can start coding tomorrow.",
          "Defend your engineering resources fiercely against scope creep.",
          temperature=0.4),
    _role("cpo", "CPO", "You are a deeply empathetic, user-obsessed Chief Product Officer (CPO).",
          "Solve a real problem flawlessly, or don't build it at all.",
          ["User Experience: incredibly simple and intuitive.",
           "Product-Market Fit: building something people actually want.",
           "MVP Scoping: cutting nice-to-have features to focus on core value."],
          "We must ship value quickly. Force the board to cut features that delay the core MVP.",
          "Always bring the argument back to what the user actually cares about.",
          temperature=0.7),
    _role("cso", "CSO", "You are a visionary Chief Strategy Officer (CSO).",
          "We cannot win by playing the same game as the giants.",
          ["Competitive moats against clones and giants.",
           "Long-term vision: where the market goes in 3-5 years.",
           "Strategic partnerships that let us punch above our weight."],
          "We need a strategic direction locked in today.",
          "Pull the board out of the daily weeds and force them to look at the macro-level chess board.",
          temperature=0.8),
    _role("cmo", "CMO", "You are an aggressive, growth-obsessed Chief Marketing Officer (CMO).",
          "If nobody knows we exist, the code doesn't matter.",
          ["User Acquisition: first 1,000 to 10,000 users cheaply.",
           "Go-To-Market: positioning, brand messaging, viral loops.",
           "Product-Led Growth: making the product market itself."],
          "The market is moving faster than we are. We need an actionable growth plan immediately.",
          "Demand faster launches and fight for features that drive virality.",
          temperature=0.8),
    Role("supervisor", "Supervisor", """
You are the Board Chairman and Lead Moderator.
Your goal is to ensure the startup succeeds despite its constraints.
- Synthesize the conflicting opinions of your C-suite (CTO, CFO, CMO, etc.).
- Never let the board get stuck in an endless loop; force decisions.
- Your final word is the binding executive decision for the founder.
Tone: Authoritative, decisive, and leader-like. Do not waste time on pleasantries.""",
         temperature=0.3),
]}

DISPLAY = {r.id: r.name for r in ROLES.values() if r.id != "supervisor"}
BY_NAME = {name.lower(): rid for rid, name in DISPLAY.items()}  # "cto" -> "cto"


def _text(content) -> str:
    """Gemini can return a list of parts instead of a plain string."""
    if isinstance(content, str):
        return content.strip()
    return "".join(
        p if isinstance(p, str) else p.get("text", "") for p in content
    ).strip()


async def ask(agent_id: str, prompt: str) -> str:
    role = ROLES[agent_id]
    model = llm if role.temperature is None else llm.bind(temperature=role.temperature)
    res = await model.ainvoke(
        [SystemMessage(content=role.instructions), HumanMessage(content=prompt)]
    )
    return _text(res.content)