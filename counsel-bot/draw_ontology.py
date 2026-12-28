import matplotlib.pyplot as plt
import networkx as nx
from rdflib import RDF, RDFS
import ontology as o

G = nx.DiGraph()
name = lambda x: str(x).split("#")[-1]
keep = ["subClassOf", "type", "relatedTo", "requiresReferral", "recommendsResource", "supportedBy"]
for s, p, obj in o.g:
    if name(p) in keep and str(obj).startswith(str(o.NS)):
        G.add_edge(name(s), name(obj), label=name(p))
plt.figure(figsize=(18, 13))
pos = nx.spring_layout(G, k=1.6, seed=4, iterations=200)
nx.draw(G, pos, with_labels=True, node_color="#D9E2F3", node_size=1800, font_size=8, edge_color="#888")
nx.draw_networkx_edge_labels(G, pos, nx.get_edge_attributes(G, "label"), font_size=6)
plt.savefig("ontology_graph.png", dpi=200, bbox_inches="tight")
print("Saved ontology_graph.png")
