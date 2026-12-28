"""Loads the ontology and answers questions about it."""
import re
from rdflib import Graph, Namespace, RDFS
import config

NS = Namespace("http://example.org/counsel#")
g = Graph().parse(config.TTL, format="turtle")

def clean(text):
    return re.sub(r"['’]", "", text.lower())

def concerns():
    # subClassOf* means a CrisisConcern is also a WellbeingConcern and a StudentConcern
    q = "SELECT DISTINCT ?c WHERE { ?c a/rdfs:subClassOf* :StudentConcern }"
    return [r.c for r in g.query(q, initNs={"": NS, "rdfs": RDFS})]

def detect(text):
    text = clean(text)
    return sorted(c for c in concerns() if any(
        re.search(rf"\b{re.escape(clean(str(k)))}\b", text) for k in g.objects(c, NS.keyword)))

def related(found):
    """relatedTo is symmetric, so follow it in both directions."""
    out = set()
    for c in found:
        out |= set(g.objects(c, NS.relatedTo)) | set(g.subjects(NS.relatedTo, c))
    return sorted(out - set(found))

def label(c):
    return str(g.value(c, RDFS.label))

def categories(found):
    return {str(g.value(c, NS.category)) for c in found}

def is_urgent(found):
    return any(bool(g.value(c, NS.isUrgent)) for c in found)

def describe(s):
    title, contact = g.value(s, NS.title), str(g.value(s, NS.contact) or "")
    # never show a contact that has not been filled in
    return f"{title}: {contact}" if contact and contact != "PLACEHOLDER" else str(title)

def services(found, relation):
    """relation is 'requiresReferral' or 'supportedBy'."""
    return sorted({describe(s) for c in found for s in g.objects(c, NS[relation])})

def documents(found):
    return sorted({str(g.value(d, NS.title)) for c in found for d in g.objects(c, NS.recommendsResource)})
