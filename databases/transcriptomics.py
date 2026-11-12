import os
from typing import List, Optional
import requests
from schemas import DatasetHit
from databases.base import BaseBioAdapter, register_adapter

@register_adapter
class NCBIGEOAdapter(BaseBioAdapter):
    name = "NCBI GEO"
    category = "Transcriptomics"

    def search(
        self,
        query: str,
        limit: int = 100,
        email: str = "scout@bio.org",
        api_key: Optional[str] = None,
    ) -> List[DatasetHit]:
        try:
            api_key = api_key or os.getenv("NCBI_API_KEY")
            esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            params = {"db": "gds", "term": f"{query} AND gse[Entry Type]", "retmode": "json", "retmax": limit, "email": email}
            if api_key:
                params["api_key"] = api_key
            res = requests.get(esearch_url, params=params, timeout=10).json()
            ids = res.get("esearchresult", {}).get("idlist", [])
            if not ids:
                return []

            esummary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
            params = {"db": "gds", "id": ",".join(ids), "retmode": "json", "email": email}
            if api_key:
                params["api_key"] = api_key
            summary = requests.get(esummary_url, params=params, timeout=10).json()

            hits = []
            for uid in ids:
                doc = summary.get("result", {}).get(uid, {})
                acc = doc.get("gse", f"GDS{uid}")
                if isinstance(acc, int):
                    acc = f"GSE{acc}"
                hits.append(DatasetHit(
                    database=self.name,
                    accession_id=acc,
                    title=doc.get("title", "No Title"),
                    description=doc.get("summary", "No Description Available")[:300] + "...",
                    url=f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE{acc}",
                    organism=doc.get("taxon", "N/A")
                ))
            print(f"GEO search returned {len(hits)} hits")
            return hits
        except Exception:
            return []

@register_adapter
class BioStudiesAdapter(BaseBioAdapter):
    name = "ArrayExpress / BioStudies"
    category = "Transcriptomics"

    def search(self, query: str, limit: int = 100, **kwargs) -> List[DatasetHit]:
        try:
            url = "https://www.ebi.ac.uk/biostudies/api/v1/search"
            params = {"query": query, "pageSize": limit}
            res = requests.get(url, params=params, timeout=10).json()
            hits = []
            for item in res.get("hits", []):
                hits.append(DatasetHit(
                    database=self.name,
                    accession_id=item.get("accession"),
                    title=item.get("title", "Untitled"),
                    description=item.get("description", "No description available")[:300] + "...",
                    url=f"https://www.ebi.ac.uk/biostudies/studies/{item.get('accession')}",
                    organism=item.get("organism", "N/A")
                ))
            print(f"ArrayExpress search returned {len(hits)} hits")
            return hits
        except Exception:
            return []