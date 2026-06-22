# Data Operations Pipeline - Azure SRE Agent Demo

## 🎯 Description

Pipeline d'ingestion de données event-driven :
- **Trigger** : un fichier CSV déposé dans Azure Blob Storage
- **Traitement** : Azure Function (Python) qui valide et transforme les données
- **Monitoring** : Application Insights + Azure SRE Agent

## 🏗️ Architecture

```
┌──────────────┐     ┌─────────────────┐     ┌──────────────┐
│ Blob Storage │────▶│ Azure Function  │────▶│  Cosmos DB   │
│ (CSV upload) │     │ (Process CSV)   │     │  (Persist)   │
└──────────────┘     └─────────────────┘     └──────────────┘
                              │
                              ▼
                     ┌─────────────────┐     ┌──────────────┐
                     │ App Insights    │────▶│  SRE Agent   │
                     │ (Monitoring)    │     │  (Detect +   │
                     └─────────────────┘     │   Remediate) │
                                             └──────┬───────┘
                                                    │
                                                    ▼
                                             ┌──────────────┐
                                             │   GitHub     │
                                             │ (Issues/PRs) │
                                             └──────────────┘
```

## 📁 Structure

```
├── src/function/          # Azure Function (Python)
│   ├── process_csv/       # Blob-triggered function
│   ├── host.json          # Function host config
│   └── requirements.txt   # Python dependencies
├── infra/
│   └── main.bicep         # Infrastructure as Code
├── .github/workflows/
│   └── deploy.yml         # CI/CD pipeline
└── data/
    └── sample.csv         # Test data
```

## 🚀 Déploiement

### Prérequis
- Azure CLI installé
- Un Resource Group Azure
- GitHub repo connecté à Azure SRE Agent

### 1. Déployer l'infrastructure
```bash
az deployment group create \
  --resource-group rg-dataops-demo \
  --template-file infra/main.bicep
```

### 2. Configurer le CI/CD
Ajouter le secret `AZURE_FUNCTIONAPP_PUBLISH_PROFILE` dans les settings GitHub du repo.

### 3. Tester
```bash
# Upload un fichier CSV pour déclencher la Function
az storage blob upload \
  --account-name dataopssredemostprod \
  --container-name data-ingestion \
  --name test.csv \
  --file data/sample.csv
```

## 🔍 Monitoring avec SRE Agent

Azure SRE Agent est configuré pour :
- Surveiller les métriques Application Insights
- Détecter les anomalies (taux d'erreur, latence, timeouts)
- Créer des issues GitHub avec diagnostic
- Proposer des remédiations
