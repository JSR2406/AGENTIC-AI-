"""Legacy research entry point: operational inference intentionally disabled.

Use the private synthetic research API for bounded descriptive fixture summaries.
This entry point does not read patient files, infer cases, or call an LLM.
"""

def run_epidemic_agent():
    result = {
        "status": "disabled",
        "research_only": True,
        "notice": "No validated epidemic model or live feed. No forecast or alert generated.",
    }
    return result

if __name__ == "__main__":
    import json
    print(json.dumps(run_epidemic_agent(),indent=2))
