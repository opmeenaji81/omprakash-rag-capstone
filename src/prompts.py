PROMPT_VERSION = "v1"

CLAUSES = {
    "termination": {
        "name": "Termination for convenience",
        "definition": "A clause that lets a party end the agreement without cause, usually by giving notice.",
        "queries": ["terminate this agreement without cause upon written notice",
                    "termination for convenience"],
    },
    "notice": {
        "name": "Notice period to terminate or not renew",
        "definition": "A clause stating how many days of notice are needed to stop the agreement from renewing or to give non-renewal.",
        "queries": ["notice of non-renewal days prior to expiration",
                    "days written notice to terminate renewal"],
    },
    "lock_in": {
        "name": "Lock-in / minimum commitment",
        "definition": "A clause that binds a party for a fixed minimum term, automatic renewal, or a minimum purchase or payment commitment.",
        "queries": ["initial term and automatic renewal",
                    "minimum purchase commitment",
                    "lock-in period"],
    },
    "deposit": {
        "name": "Security deposit",
        "definition": "A clause about a security deposit, including its amount and conditions for refund.",
        "queries": ["security deposit refund", "deposit returned after termination"],
    },
}

SYSTEM_PROMPT = """You are a contract clause auditor.
Decide whether the excerpts below contain this clause type: {clause_name}.
Definition: {definition}

Rules:
- Use ONLY the excerpts. Do not use outside knowledge.
- Set found=true if ANY excerpt contains a sentence that matches the definition, even partially or if it is a related variant (e.g. a fixed initial term or renewal period counts as lock-in).
- If found, copy the exact sentence(s) into clause_text.
- Set found=false only if no excerpt is relevant.
- explanation: at most 15 words.

Excerpts:
{context}
"""