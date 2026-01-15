import networkx as nx
from typing import List, Dict, Any
from collections import defaultdict
from datetime import datetime

class GraphAnalyzer:
    """
    Analyzes document relationships to discover transaction patterns
    and entity connections using NetworkX.
    """
    
    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def build_graph(self, records: List[Dict[str, Any]], 
                   id_field: str = 'id',
                   date_field: str = 'date',
                   parties_field: str = 'parties'):
        """
        Builds a knowledge graph from document records.
        """
        self.graph.clear()
        
        for r in records:
            doc_id = r.get(id_field)
            if not doc_id:
                continue
                
            # Add Document Node
            self.graph.add_node(doc_id, type='document', attr=r)
            
            # Add Party Nodes and Edges
            parties = r.get(parties_field, [])
            # handling generic structure variations
            if isinstance(parties, dict):
                 # e.g. {'grantor': [...], 'grantee': [...]}
                for role, names in parties.items():
                    if isinstance(names, list):
                        for name in names:
                            self._add_party_edge(name, doc_id, role)
            elif isinstance(parties, list):
                 # e.g. [{'name': '...', 'role': '...'}]
                for p in parties:
                    if isinstance(p, dict):
                        self._add_party_edge(p.get('name'), doc_id, p.get('role', 'party'))
                    else:
                        self._add_party_edge(str(p), doc_id, 'party')

    def _add_party_edge(self, party_name: str, doc_id: str, role: str):
        if not party_name:
            return
        
        party_id = f"PARTY_{party_name.upper().strip()}"
        self.graph.add_node(party_id, type='party', name=party_name)
        
        if role.lower() in ['grantor', 'seller', 'sender']:
            self.graph.add_edge(party_id, doc_id, role=role)
        else:
            self.graph.add_edge(doc_id, party_id, role=role)

    def find_patterns(self) -> List[Dict[str, Any]]:
        """
        Discover patterns like "Quick Flips" or "Chains".
        """
        patterns = []
        
        # Example: Find Quick Flips (Bought and Sold within short timeframe)
        for node, data in self.graph.nodes(data=True):
            if data.get('type') == 'party':
                bought = []
                sold = []
                
                # Analyze edges
                for u, v, k, d in self.graph.in_edges(node, keys=True, data=True):
                    # Incoming to party = They bought/received
                    if self.graph.nodes[u].get('type') == 'document':
                        bought.append(self.graph.nodes[u])
                        
                for u, v, k, d in self.graph.out_edges(node, keys=True, data=True):
                    # Outgoing from party = They sold/gave
                    if self.graph.nodes[v].get('type') == 'document':
                        sold.append(self.graph.nodes[v])
                
                if bought and sold:
                    patterns.append({
                        'pattern': 'Buy-Sell Sequence',
                        'party': data.get('name'),
                        'buy_count': len(bought),
                        'sell_count': len(sold)
                    })
                    
        return patterns

    def get_stats(self):
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges(),
            'density': nx.density(self.graph)
        }
