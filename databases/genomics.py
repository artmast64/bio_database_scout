import os
from typing import List, Optional
import requests
from schemas import DatasetHit
from databases.base import BaseBioAdapter, register_adapter

@register_adapter
class NCBIGenBankAdapter(BaseBioAdapter):
    name = "NCBI GenBank/Nucleotide"
    category = "Genomics"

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
            params = {"db": "nucleotide", "term": query, "retmode": "json", "retmax": limit, "email": email}
            if api_key:
                params["api_key"] = api_key
            res = requests.get(esearch_url, params=params, timeout=10).json()
            ids = res.get("esearchresult", {}).get("idlist", [])
            if not ids:
                return []

            esummary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
            params = {"db": "nucleotide", "id": ",".join(ids), "retmode": "json", "email": email}
            if api_key:
                params["api_key"] = api_key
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
            print(f"GenBank search returned {len(hits)} hits")
            return hits
        except Exception:
            return []

@register_adapter
class EnsemblAdapter(BaseBioAdapter):
    name = "Ensembl"
    category = "Genomics"

    def search(
        self,
        query: str,
        limit: int = 100,
        species: Optional[str] = None,
        clade: Optional[str] = None,
        **kwargs,
    ) -> List[DatasetHit]:
        try:
            if limit <= 0:
                return []

            headers = {"Content-Type": "application/json"}
            if clade:
                species_url = "https://rest.ensembl.org/info/species"
                species_response = requests.get(
                    species_url,
                    params={"division": clade},
                    headers=headers,
                    timeout=10,
                )
                if species_response.status_code != 200:
                    return []
                species_entries = species_response.json().get("species", [])
                if species:
                    requested_species = species.lower().replace(" ", "_")
                    species_entries = [
                        entry for entry in species_entries
                        if requested_species in {
                            entry.get("name", "").lower().replace(" ", "_"),
                            entry.get("display_name", "").lower().replace(" ", "_"),
                            *(alias.lower().replace(" ", "_") for alias in entry.get("aliases", [])),
                        }
                    ]
            else:
                species_name = species or "human"
                display_name = species_name.replace("_", " ").capitalize()
                species_entries = [{"name": species_name, "display_name": display_name}]

            hits = []
            seen_ids = set()
            for entry in species_entries:
                species_name = entry.get("name")
                if not species_name:
                    continue
                url = f"https://rest.ensembl.org/xrefs/symbol/{species_name}/{query}"
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code != 200:
                    continue

                for item in response.json():
                    accession_id = item.get("id")
                    if not accession_id or accession_id in seen_ids:
                        continue
                    seen_ids.add(accession_id)
                    hits.append(DatasetHit(
                        database=self.name,
                        accession_id=accession_id,
                        title=f"{query.upper()} ({item.get('display_id', '')})",
                        description=f"Type: {item.get('type', 'Gene')}, Source: {item.get('dbname', 'Ensembl')}",
                        url=f"https://www.ensembl.org/id/{accession_id}",
                        organism=entry.get("display_name", species_name.replace("_", " ")),
                    ))
                    if len(hits) >= limit:
                        print(f"Ensembl search returned {len(hits)} hits")
                        return hits
            print(f"Ensembl search returned {len(hits)} hits")
            return hits
        except Exception:
            return []