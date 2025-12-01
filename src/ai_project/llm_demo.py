"""
Demo runner for the prompt generator. Produces `llm_prompt.txt` and `llm_writeup.md` in the repo root.
This is deterministic and does not call an external LLM.
"""
from pathlib import Path
import json
from . import llm_prompt

OUT_PROMPT = Path(__file__).parent.parent / "llm_prompt.txt"
OUT_WRITEUP = Path(__file__).parent.parent / "llm_writeup.md"


def run():
    src = Path(__file__).parent.parent / "bn_results.json"
    ret = Path(__file__).parent.parent / "retrieval_results.json"
    if not src.exists() or not ret.exists():
        print("bn_results.json or retrieval_results.json missing; run bn_demo and retrieval_demo first.")
        return
    top = json.loads(src.read_text())[0]
    retrieval = json.loads(ret.read_text())
    prompt = llm_prompt.generate_prompt(top, retrieval, plan_summary="DefineVariables -> ChooseDatasets -> RunPilot -> AnalyzeResults")
    OUT_PROMPT.write_text(prompt)
    writeup = llm_prompt.deterministic_writeup(top, retrieval, plan_summary="See CI plan")
    
    # Add note on hallucination constraints
    note = "\n\n---\n\n### Note on Hallucination Constraints\n"
    note += "To constrain hallucinations, the prompt explicitly requires citation placeholders (e.g., [CITATION: ID]) for every factual claim. "
    note += "It also instructs the model to state 'no supporting evidence' if a claim cannot be backed by the provided context. "
    note += "By conditioning the generation strictly on the provided BN posterior and retrieved evidence snippets, we minimize the risk of inventing facts."
    
    OUT_WRITEUP.write_text(writeup + note)
    print("Wrote prompt to", OUT_PROMPT)
    print("Wrote example write-up to", OUT_WRITEUP)


if __name__ == "__main__":
    run()
