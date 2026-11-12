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
            print(f"UniProt search returned {len(hits)} hits")
            return hits
        except Exception:
            return []

@register_adapter
class PRIDEAdapter(BaseBioAdapter):
    name = "PRIDE"
    category = "Proteomics"

    def search(self, query: str, limit: int = 5, **kwargs) -> List[DatasetHit]:
        url = f"https://www.ebi.ac.uk/pride/ws/archive/v2/search/projects?keyword={query}&pageSize={limit}"
        res = requests.get(url, timeout=10).json()
        return [
            DatasetHit(
                database=self.name,
                accession_id=item["accession"],
                title=item["title"],
                description=item.get("projectDescription", "")[:250],
                url=f"https://www.ebi.ac.uk/pride/archive/projects/{item['accession']}",
                organism=item.get("organisms", ["N/A"])[0]
            )
            for item in res.get("_embedded", {}).get("projects", [])
        ]