"""Order: safety -> ontology -> clarify -> retrieve -> evidence check -> generate."""
import re, time
import ontology, rag

NOTICE = "This is preliminary information, not professional counselling."
MEDICINE = r"\b(medicines?|medications?|tablets?|pills?|dose|dosage|drugs?)\b"
EXACT = r"\b(fees?|cost|date|deadline|phone number|email|office hours)\b"

def safety_text(question):
    lines = "\n".join(f"- {s}" for s in ontology.services([ontology.NS.CrisisRisk], "requiresReferral"))
    if re.search(r"\b(friend|roommate|room mate|batchmate|brother|sister)\b", question.lower()):
        start = ("Thank you for looking out for them. Take it seriously: stay with them or make sure "
                 "someone trusted does, listen without judging, and help them contact support now.")
    else:
        start = ("I am really sorry you are feeling this way. You deserve support from a person right now. "
                 "Please stay with someone you trust, or call one of these now.")
    return f"{start}\n\n{lines}\n\nIf there is immediate danger, go to the nearest hospital or call 119."

def answer(question, history=None, use_ontology=True):
    history, start = history or [], time.time()
    detected = ontology.detect(question)          # safety always uses the ontology
    found = detected if use_ontology else []
    if use_ontology and not found and history and len(question.split()) < 6:
        found = history[-1]["concept_ids"]        # short follow-up question
    linked = ontology.related(found)
    result = {"question": question, "concept_ids": found, "concepts": [ontology.label(c) for c in found],
              "related": [ontology.label(c) for c in linked], "referrals": [], "chunks": [], "sources": []}

    def done(route, text):
        result.update(route=route, answer=text, seconds=round(time.time() - start, 1))
        return result

    if ontology.is_urgent(detected):
        result["referrals"] = ontology.services([ontology.NS.CrisisRisk], "requiresReferral")
        return done("safety", safety_text(question))
    if re.search(MEDICINE, question.lower()):
        result["referrals"] = ontology.services([ontology.NS.GeneralStress], "requiresReferral")
        return done("medical", "I cannot advise on medicines or doses. Please speak to a doctor or the "
                    "university medical centre. A counsellor can also help with the worry behind the question.")
    service_question = re.search(r"\b(service|services|counselling|fee|advice|support)\b", question.lower())
    if not found and not service_question and not history and len(question.split()) < 6:
        return done("clarify", "I can help. Is this about studies, exams, time management, settling in, "
                    "wellbeing or money? Please tell me a little more.")
    result["chunks"] = chunks = rag.retrieve(question, found, linked, use_ontology)
    result["referrals"] = ontology.services(found, "requiresReferral")
    # fees, dates and contacts may only come from an institutional document
    needs_official = re.search(EXACT, question.lower())
    if not chunks or (needs_official and not any(c["type"] == "institutional" for c in chunks)):
        return done("abstain", "I could not find reliable information about this in my documents. "
                    "Please check with the relevant university office. I will not guess.")
    result["sources"] = list(dict.fromkeys(
        f"[S{i}] {c['title']} ({c['type']}) {c['url']}".strip() for i, c in enumerate(chunks, 1)))
    facts = (f"Concerns: {result['concepts']}\nRecommended documents: {ontology.documents(found)}\n"
             f"Supporting services: {ontology.services(found, 'supportedBy')}")
    text = rag.generate(question, chunks, facts, history)
    if result["referrals"]:
        text += "\n\n**You could also contact:** " + "; ".join(result["referrals"])
    return done("answer", f"{text}\n\n_{NOTICE}_")
