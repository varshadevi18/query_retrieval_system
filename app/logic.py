from typing import List

def evaluate_clauses(clauses: List[str], scores: List[float] = None) -> List[dict]:
    # For simplicity, we decide "approved", "rejected", or "uncertain" based on keywords
    results = []
    for clause in clauses:
        lower = clause.lower()
        if "not covered" in lower or "excluded" in lower or "denied" in lower:
            decision = "rejected"
        elif "covered" in lower or "indemnify" in lower or "will pay" in lower:
            decision = "approved"
        else:
            decision = "uncertain"
        results.append({"clause": clause, "decision": decision})
    return results
