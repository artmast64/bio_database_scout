from typing import List
import requests
from schemas import DatasetHit
from databases.base import BaseBioAdapter, register_adapter

@register_adapter
class ReactomeAdapter(BaseBioAdapter):
    name = "Reactome"
    category = "Pathways & Systems"

    def search(self, query: str, limit: int = 5, **kwargs) -> List[DatasetHit]:
        try:
            url = "https://reactome.org/ContentService/search/query"
            params = {"query": query, "types": "Pathway", "cluster": "true"}
            res = requests.get(url, params=params, timeout=10).json()
            hits = []
            for entry in res.get("results", [])[:limit]:
                for item in entry.get("entries", [])[:limit]:
                    hits.append(DatasetHit(
                        database=self.name,
                        accession_id=item.get("stId"),
                        title=item.get("name"),
                        description=f"Pathway Type: {item.get('type')}, Species: {item.get('species', ['N/A'])[0]}",
                        url=f"https://reactome.org/content/detail/{item.get('stId')}",
                        organism=item.get("species", ["N/A"])[0]
                    ))
            print(f"Reactome search returned {len(hits)} hits")
            return hits[:limit]
        except Exception:
            return []