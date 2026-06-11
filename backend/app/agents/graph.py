"""LangGraph multi-agent orchestration for Telecom AI Copilot.

Implements the 17-agent vision with practical, deterministic routing.
Many 'agents' are represented as nodes or lightweight conditionals.
"""
from __future__ import annotations

from typing import Any, Dict, Literal

from langgraph.graph import END, StateGraph

from app.agents.state import TelecomCopilotState
from app.agents.nodes.gateway import gateway_node
from app.agents.nodes.intent import intent_node
from app.agents.nodes.planner import planner_node
from app.agents.nodes.retrieval import retrieval_node
from app.agents.nodes.specialists import (
    personalization_node,
    device_node,
    offer_node,
    coverage_node,
    eligibility_node,
    cost_optimization_node,
    comparison_node,
    recommendation_node,
)
from app.agents.nodes.safety_confidence import safety_node, confidence_node, human_escalation_node
from app.agents.nodes.synthesizer import synthesizer_node
from app.agents.nodes.critic import critic_node
from app.agents.nodes.evaluation_agent import evaluation_node


def _should_escalate(state: TelecomCopilotState) -> Literal["human", "continue"]:
    if state.get("requires_human"):
        return "human"
    return "continue"


def _route_after_planner(state: TelecomCopilotState) -> Literal["retrieval", "specialists"]:
    return "retrieval"


def build_graph() -> StateGraph:
    graph = StateGraph(TelecomCopilotState)

    # Core flow nodes
    graph.add_node("gateway", gateway_node)
    graph.add_node("intent_extraction", intent_node)
    graph.add_node("planner", planner_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("personalization", personalization_node)
    graph.add_node("device", device_node)
    graph.add_node("offer", offer_node)
    graph.add_node("coverage", coverage_node)
    graph.add_node("eligibility", eligibility_node)
    graph.add_node("cost_opt", cost_optimization_node)
    graph.add_node("comparison_table", comparison_node)
    graph.add_node("recommendation", recommendation_node)
    graph.add_node("synthesizer", synthesizer_node)
    graph.add_node("critic", critic_node)
    graph.add_node("safety_guard", safety_node)
    graph.add_node("confidence_scorer", confidence_node)
    graph.add_node("human_handoff", human_escalation_node)
    graph.add_node("evaluation_node", evaluation_node)

    # Entry
    graph.set_entry_point("gateway")

    # Linear backbone with conditional branches
    graph.add_edge("gateway", "safety_guard")
    graph.add_edge("safety_guard", "intent_extraction")
    graph.add_edge("intent_extraction", "planner")
    graph.add_edge("planner", "retrieval")
    graph.add_edge("retrieval", "personalization")

    # Parallel-ish specialists from personalization (in practice sequential here for simplicity + determinism)
    graph.add_edge("personalization", "device")
    graph.add_edge("personalization", "offer")
    graph.add_edge("personalization", "coverage")
    graph.add_edge("personalization", "eligibility")
    graph.add_edge("personalization", "cost_opt")

    # All specialists feed recommendation
    graph.add_edge("device", "recommendation")
    graph.add_edge("offer", "recommendation")
    graph.add_edge("coverage", "recommendation")
    graph.add_edge("eligibility", "recommendation")
    graph.add_edge("cost_opt", "recommendation")

    graph.add_edge("recommendation", "comparison_table")
    graph.add_edge("comparison_table", "synthesizer")
    graph.add_edge("synthesizer", "critic")
    graph.add_edge("critic", "evaluation_node")
    graph.add_edge("evaluation_node", "confidence_scorer")

    # Conditional
    graph.add_conditional_edges(
        "confidence_scorer",
        _should_escalate,
        {
            "human": "human_handoff",
            "continue": END,
        },
    )
    graph.add_edge("human_handoff", END)

    return graph


# Compiled graph (singleton for the app)
_graph = None


def get_graph():
    global _graph
    if _graph is None:
        builder = build_graph()
        _graph = builder.compile()
    return _graph


async def run_copilot_graph(initial_state: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience runner."""
    graph = get_graph()
    result = await graph.ainvoke(initial_state)
    return result
