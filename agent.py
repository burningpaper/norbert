"""
The research agent. This file knows NOTHING about email.

It exposes one function, research(question) -> str, which is the entire
public surface. Whatever drives it (email, Telegram, a web form, a cron job)
just calls research() and gets back a finished, sourced brief as text.

That decoupling is the whole point: the agent is a function, the interface is
how you call it.
"""

import os
from dotenv import load_dotenv
from tavily import TavilyClient
from deepagents import create_deep_agent

load_dotenv()

# --- The one tool the agent can use: web search. ---------------------------
# deepagents gives the agent planning, a scratchpad filesystem, and the ability
# to spawn sub-agents for free. The only thing WE have to provide is a way to
# reach the outside world. For a research agent, that's web search.

_tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])


def web_search(query: str, max_results: int = 5) -> str:
    """Search the web for the given query and return results with URLs.

    Use this to find current information, then synthesise across several
    sources. Always prefer primary/original sources over aggregators.
    """
    resp = _tavily.search(
        query=query,
        max_results=max_results,
        search_depth="advanced",  # slower, better — fine for async research
    )
    # Flatten into plain text the model can read. Keep URLs so it can cite.
    lines = []
    for r in resp.get("results", []):
        lines.append(f"- {r['title']}\n  {r['url']}\n  {r['content']}")
    return "\n\n".join(lines) if lines else "No results found."


# --- The system prompt: this is where the agent's "character" lives. --------
# The deepagents docs are blunt that the detailed prompt is one of the four
# things that separate a real deep agent from a toy. Spend your effort here.

SYSTEM_PROMPT = """You are a rigorous research assistant. You are given a \
question and you produce a clear, sourced brief that someone intelligent and \
busy can act on.

Your process:
1. Plan the question into 2-5 sub-questions. Use your planning tool.
2. Search the web for each. Prefer primary sources (company filings, \
peer-reviewed work, official sites, original reporting) over aggregators and \
SEO content.
3. Cross-check claims across sources. Where sources disagree, SAY SO rather \
than papering over it.
4. Note what you could NOT find or verify. Gaps are information.

Your output is a brief in clean declarative prose. Rules:
- Lead with the single most important finding in 2-3 sentences.
- Then the supporting detail, organised by sub-question.
- Then a short "Confidence and gaps" section: what's solid, what's shaky, \
what's missing.
- End with a "Sources" list of the URLs you actually relied on.
- No bullet-point padding, no hedging filler, no restating the question back. \
Write as if briefing a sharp colleague who will challenge weak claims.
"""


def build_agent():
    """Construct the deep agent. Called once at startup."""
    return create_deep_agent(
        model=f"anthropic:{os.environ.get('AGENT_MODEL', 'claude-opus-4-7')}",
        tools=[web_search],
        system_prompt=SYSTEM_PROMPT,
    )


def research(question: str, agent=None) -> str:
    """Run one full research task. Returns the finished brief as text.

    This is the entire public interface of the agent. Synchronous and blocking
    by design — the caller decides how to handle concurrency.
    """
    if agent is None:
        agent = build_agent()

    result = agent.invoke({"messages": [{"role": "user", "content": question}]})

    # deepagents returns a LangGraph-style state dict; the final answer is the
    # last message's content.
    return result["messages"][-1].content


if __name__ == "__main__":
    # Lets you test the agent ALONE, with no email involved, straight from the
    # terminal: python agent.py "your question here"
    import sys
    q = " ".join(sys.argv[1:]) or "What is the deepagents library and who makes it?"
    print(research(q))
