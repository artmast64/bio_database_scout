from typing import List
import requests
from schemas import DatasetHit
from databases.base import BaseBioAdapter, register_adapter

@register_adapter
class NCBITaxonomyAdapter(BaseBioAdapter):
    name = "NCBI Taxonomy"
    category = "Taxonomy & Biodiversity"

    def search(self, query: str, limit: int = 5, email: str = "scout@bio.org") -> List[DatasetHit]:
        try:
            esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            params = {"db": "taxonomy", "term": query, "retmode": "json", "retmax": limit, "email": email}
            res = requests.get(esearch_url, params=params, timeout=10).json()
            ids = res.get("esearchresult", {}).get("idlist", [])
            if not ids:
                return []

            esummary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
            params = {"db": "taxonomy", "id": ",".join(ids), "retmode": "json", "email": email}
            summary = requests.get(esummary_url, params=params, timeout=10).json()

            hits = []
            for uid in ids:
                doc = summary.get("result", {}).get(uid, {})
                hits.append(DatasetHit(
                    database=self.name,
                    accession_id=f"TaxID:{uid}",
                    title=doc.get("scientificname", "Unknown"),
                    description=f"Common Name: {doc.get('commonname', 'N/A')}, Rank: {doc.get('rank', 'N/A')}",
                    url=f"https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id={uid}",
                    organism=doc.get("scientificname", "N/A")
                ))
            print(f"NCBI Taxonomy search returned {len(hits)} hits")
            return hits
        except Exception:
            return []