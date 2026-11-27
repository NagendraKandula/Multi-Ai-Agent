import json
import re

from .agents import DISPLAY, ask
from .graph import debate_graph

DEFAULT_AGENTS = ["CTO", "CFO", "CMO"]


def parse_json(text: str) -> dict:
    """Tolerant JSON extraction: strips ``` fences / chatter around the object."""
    text = re.sub(r"```(?:json)?", "", text).strip()
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start : end + 1])


async def run_startup_simulation(form: dict) -> dict:
    agents = form.get("selectedAgents") or DEFAULT_AGENTS
    prompt = f"""
Startup: {form.get('businessName') or 'Unknown'}
Problem: {form.get('problemSolving') or 'Not specified'}
Constraint: {form.get('constraint') or 'None'}
Agents: {', '.join(agents)}

Provide a clear startup roadmap.
"""
    return {"plan": await ask("supervisor", prompt)}


async def handle_live_debate(message: str, data: dict) -> dict:
    agent_names = data.get("selectedAgents") or DEFAULT_AGENTS
    context = f"""
Startup: {data.get('businessName') or 'Unknown'}
Problem: {data.get('problemSolving') or 'Not specified'}
Constraint: {data.get('constraint') or 'None'}
Agenda: {message}

Meeting transcript:
"""
    try:
        final = await debate_graph.ainvoke(
            {"context": context, "agent_names": agent_names, "rounds": [], "turn": 0, "next": ""}
        )
        return {"rounds": final["rounds"], "transcript": final["context"]}
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc()
        return {"rounds": [{"round": 1, "messages": [
            {"agent": "Supervisor", "content": "Something went wrong. Please try again."}]}]}


async def generate_decision_summary(transcript, data: dict, agenda: str | None) -> dict:
    text = "\n".join(transcript) if isinstance(transcript, list) else transcript
    prompt = f"""
Startup: {data.get('businessName') or 'Unknown'}
Problem: {data.get('problemSolving') or 'Not specified'}
Agenda: {agenda or 'Not specified'}

Meeting Transcript:
{text}

Based on the debate above, act as the CEO/Supervisor and provide a final decision summary.
Respond with ONLY a valid JSON object with these keys:
{{
  "score": "A number out of 10 evaluating viability (e.g., '8/10')",
  "finalSummary": "A comprehensive paragraph summarizing the final decision and strategic direction.",
  "strengths": ["key strengths identified in the debate"],
  "concerns": ["key risks or concerns identified in the debate"],
  "actionPlan": ["concrete, actionable steps to solve the stated problem and execute the decision"]
}}
"""
    try:
        return parse_json(await ask("supervisor", prompt))
    except Exception as e:  # noqa: BLE001
        print("Summary generation failed:", e)
        return {"score": "N/A",
                "finalSummary": "Debate concluded, but failed to generate a formatted summary.",
                "strengths": ["Data unavailable"], "concerns": ["Formatting error"],
                "actionPlan": ["Analyze failure and retry"]}


ROLE_EXPECTATIONS = {
    "CTO": "- Define MVP scope (features list)\n- Suggest tech stack\n- Provide development phases\n- Mention tradeoffs",
    "CMO": "- Define target audience\n- Propose acquisition channels\n- Create messaging strategy\n- Include growth funnel",
    "CFO": "- Estimate costs\n- Identify risks\n- Suggest budget allocation\n- Highlight ROI",
    "COO": "- Break execution into steps\n- Define timelines\n- Identify bottlenecks\n- Suggest process improvements",
    "Legal": "- Identify compliance risks\n- Suggest legal structure\n- Mention regulatory concerns",
}


async def execute_task(task: str, startup_context) -> dict:
    routing = await ask("supervisor", f"""
Task: "{task}"
Which executive role is best suited to execute this?
Choose ONLY ONE: CTO, CMO, CFO, COO, Legal, CSO.
Respond with exactly the acronym.
""")
    cleaned = re.sub(r"[^a-zA-Z]", "", routing).lower()
    agent_id = cleaned if cleaned in DISPLAY else "coo"   # fallback to COO
    role = DISPLAY[agent_id]

    prompt = f"""
Startup Context: {json.dumps(startup_context)}

You are the {role} of this startup.

Task: "{task}"

Your job is to EXECUTE this task with high-quality, practical output.
- Be specific, actionable, and structured
- Avoid generic advice
- Think like a real operator, not a consultant
- Tailor everything to the startup context

Role Expectations:
{ROLE_EXPECTATIONS.get(role, '')}

Respond EXACTLY in this JSON format:
{{
  "agent": "{role}",
  "status": "Completed",
  "thoughtProcess": "Brief reasoning behind your approach",
  "deliverableTitle": "Clear title of the output",
  "deliverableContent": "Structured output using bullet points or sections"
}}
Return ONLY valid JSON.
"""
    try:
        return parse_json(await ask(agent_id, prompt))
    except Exception as e:  # noqa: BLE001
        print("Execution failed:", e)
        return {"agent": role, "status": "Failed",
                "thoughtProcess": "System encountered an error during task decomposition.",
                "deliverableTitle": "Error",
                "deliverableContent": "Failed to execute task due to API timeout."}
