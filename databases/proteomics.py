from typing import List
import requests
from schemas import DatasetHit
from databases.base import BaseBioAdapter, register_adapter

@register_adapter
class UniProtAdapter(BaseBioAdapter):
    name = "UniProt"
    category = "Proteomics"

    def search(self, query: str, limit: int = 5, **kwargs) -> List[DatasetHit]:
        try:
            url = "https://rest.uniprot.org/uniprotkb/search"
            params = {"query": query, "format": "json", "size": limit}
            res = requests.get(url, params=params, timeout=10).json()
            hits = []
            for item in res.get("results", []):
                acc = item.get("primaryAccession")
                prot_name = item.get("proteinDescription", {}).get("recommendedName", {}).get("fullName", {}).get("value", "Unknown Protein")
                org = item.get("organism", {}).get("scientificName", "N/A")
                hits.append(DatasetHit(
                    database=self.name,
                    accession_id=acc,
                    title=f"{prot_name} ({item.get('uniProtkbId')})",
                    description=f"Gene: {item.get('genes', [{}])[0].get('geneName', {}).get('value', 'N/A')}",
                    url=f"https://www.uniprot.org/uniprotkb/{acc}/entry",
                    organism=org
                ))
            return hits
        except Exception:
            return []