# bio_database_scout

**Bio Database Scout is an agentic AI-powered biology research tool.**

Provide the system with a research question or topic, and the system will search multiple databases from various biology fields to identify relevant datasets.

Bio Database Scout can be accessed through [Streamlit](https://biodatabasescout.streamlit.app/).

Created by Brady Johnson-Hill at Oakland University. Contact: [email](mailto:bjohnsonhill@oakland.edu)

> [!NOTE]
> This project is still under development. Please let us know if you encounter anything unusual!

### System Architecture

```
[User Natural Language Query]
               │
               ▼
   [Query & Planning Agent] 
    • Deconstructs biological entities & intent
    • Expands synonyms & ontology terms
    • Routes to target database adapters
               │
               ▼
   [Data Retrieval Dispatcher] ─── (Parallel MCP Adapters)
    ├── Genomics: NCBI Nucleotide, Ensembl
    ├── Transcriptomics: NCBI GEO, ArrayExpress
    ├── Proteomics: UniProt, PRIDE
    ├── Pathways: Reactome
    └── Taxonomy: NCBI Taxonomy
               │
               ▼
   [Relevance & Filtering Agent]
    • Evaluates metadata & abstracts against user intent
    • Filters false positives & computes relevance scores
               │
               ▼
   [Evidence Synthesis Agent]
    • Generates consolidated study & dataset dossier
```

### NCBI API key

Set the `NCBI_API_KEY` environment variable to use an NCBI E-utilities API key for GenBank and GEO searches. Both request up to 100 results by default; callers can still provide an explicit limit.

Ensembl searches also request up to 100 results by default. Pass a `species` name to search a particular species, or a `clade` value (an Ensembl division such as `EnsemblPlants`) to search species in that division. A species can be combined with a clade to restrict the search to that species within the division.

ArrayExpress / BioStudies searches request up to 100 results using the public search API; no account or API key is required.
