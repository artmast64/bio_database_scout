from typing import List
import requests
from schemas import DatasetHit
from databases.base import BaseBioAdapter, register_adapter

@register_adapter
class NCBIGenBankAdapter(BaseBioAdapter):
    name = "NCBI GenBank/Nucleotide"
    category = "Genomics"

    def search(self, query: str, limit: int = 5, email: str = "scout@bio.org") -> List[DatasetHit]:
        try:
            esearch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
            params = {"db": "nucleotide", "term": query, "retmode": "json", "retmax": limit, "email": email}
            res = requests.get(esearch_url, params=params, timeout=10).json()
            ids = res.get("esearchresult", {}).get("idlist", [])
            if not ids:
                return []

            esummary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
            params = {"db": "nucleotide", "id": ",".join(ids), "retmode": "json", "email": email}
            summary = requests.get(esummary_url, params=params, timeout=10).json()

            hits = []
            for uid in ids:
                doc = summary.get("result", {}).get(uid, {})
                acc = doc.get("caption", uid)
                hits.append(DatasetHit(
                    database=self.name,
                    accession_id=acc,
                    title=doc.get("title", "No Title"),
                    description=f"Length: {doc.get('slen', 'N/A')} bp, MolType: {doc.get('moltype', 'N/A')}",
                    url=f"https://www.ncbi.nlm.nih.gov/nuccore/{acc}",
                    organism=doc.get("organism", "N/A")
                ))
            return hits
        except Exception:
            return []

@register_adapter
class EnsemblAdapter(BaseBioAdapter):
    name = "Ensembl"
    category = "Genomics"

    def search(self, query: str, limit: int = 5, species: str = "human", **kwargs) -> List[DatasetHit]:
        try:
            url = f"https://rest.ensembl.org/xrefs/symbol/{species}/{query}"
            res = requests.get(url, headers={"Content-Type": "application/json"}, timeout=10)
            if res.status_code != 200:
                return []
            
            data = res.json()[:limit]
            return [
                DatasetHit(
                    database=self.name,
                    accession_id=item.get("id"),
                    title=f"{query.upper()} ({item.get('display_id', '')})",
                    description=f"Type: {item.get('type', 'Gene')}, Source: {item.get('dbname', 'Ensembl')}",
                    url=f"https://www.ensembl.org/Homo_sapiens/Gene/Summary?g={item.get('id')}",
                    organism=species.capitalize()
                )
                for item in data
            ]
        except Exception:
            return []