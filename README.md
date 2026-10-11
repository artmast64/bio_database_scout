# bio_database_scout

**Bio Database Scout is an agentic AI-powered biology research tool.**

Provide the system with a research question or topic, and the system will search multiple databases from various biology fields to identify relevant datasets.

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