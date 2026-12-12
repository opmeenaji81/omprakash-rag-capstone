PROMPT_VERSION = "v2"

CLAUSES = {
    "termination": {
        "name": "Termination for convenience",
        "definition": "A clause letting a party end the agreement AT ANY TIME WITHOUT CAUSE by giving notice. Termination for breach, insolvency, or specific events does NOT count.",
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
        "definition": "Any sentence stating the length of the initial term, an automatic or optional renewal term, or a minimum purchase, volume, or payment commitment. A simple statement like 'the term is 3 years and renews for 1 year' counts.",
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