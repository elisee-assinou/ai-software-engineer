# AI Software Engineer

Système multi-agent LangGraph qui transforme une description de feature en code production-ready, en respectant strictement tes règles d'architecture dans `~/ai-system/`.

## Comment ça marche

Tu décris une feature en une phrase → le système :

1. **Analyse le repo cible** (détecte le stack, cartographie la structure avec Graphify)
2. **Récupère les règles pertinentes** (RAG sur ai-system/ — seules les sections utiles, pas tout le fichier)
3. **Décompose en tâches** (backend, frontend, mobile, tests — un agent spécialisé par tâche)
4. **Génère le code** (Clean Architecture, DDD, Result pattern, mappers — strictement selon tes règles)
5. **Valide la structure** (taille des fichiers, imports domain, conventions de nommage)
6. **Affiche un aperçu** (tableau formaté avec statut de validation par fichier)
7. **Attend ta confirmation** (approuver, rejeter avec feedback, ou annuler)
8. **Écrit dans le repo** (uniquement après approbation)

## Installation

```bash
cd ~/ai-software-engineer

# Le venv Python 3.12 est déjà configuré
source .venv/bin/activate

# Vérifier que tout est en place
python main.py status

# Configurer la clé Claude API (pour la génération de code)
echo "ANTHROPIC_API_KEY=sk-ant-..." >> .env

# Indexer les règles ai-system/ pour le RAG
python main.py index
```

### Prérequis

- Python 3.12+
- Ollama avec `nomic-embed-text` (embeddings RAG) et `qwen3.5:9b-mlx` (fallback local)
- Clé API Anthropic (pour Claude, le provider par défaut)
- `~/ai-system/` avec tes règles, workflows, et prompts

## Utilisation

### Générer une feature

```bash
# Avec Claude API (par défaut, meilleure qualité)
python main.py implement "Ajouter un système de parrainage" --repo ~/for-you-platform

# Avec Ollama (gratuit, offline)
python main.py implement "Ajouter un endpoint de parrainage" --repo ~/for-you-platform --provider ollama
```

### Exemples de descriptions qui marchent bien

```
"Ajouter un module de parrainage avec code promo et bonus wallet"
"Créer un endpoint pour bloquer un chauffeur après 2 impayés"
"Ajouter la page de suivi de livraison avec carte en temps réel"
"Implémenter le module auth avec login OTP et JWT"
```

**Conseils :**
- Sois spécifique sur le module et le comportement attendu
- Mentionne le stack si le repo en a plusieurs (backend + frontend)
- Précise si c'est un nouveau module ou une modification d'existant

### Gérer l'aperçu

Après la génération et la validation, le système affiche un tableau :

```
┌─────────────────────────────────────────────────────┐
│ Feature: Ajouter un système de parrainage           │
└─────────────────────────────────────────────────────┘

┌────────┬─────────────────────────────────────────┬───────┬────────┐
│ Status │ File Path                               │ Lines │ Layer  │
├────────┼─────────────────────────────────────────┼───────┼────────┤
│ PASS   │ src/modules/referral/domain/...         │    45 │ domain │
│ PASS   │ src/modules/referral/application/...    │    38 │ app    │
│ FAIL   │ src/modules/referral/infrastructure/... │   162 │ infra  │
└────────┴─────────────────────────────────────────┴───────┴────────┘

Validation: 2/3 files passed

Approve (a), Reject with feedback (r), or Cancel (c)?
```

- **a** : écrit les fichiers dans le repo
- **r** : donne du feedback → le système re-génère avec tes corrections
- **c** : annule tout

### Commandes

| Commande | Description |
|---|---|
| `python main.py implement "..." --repo /path` | Génère une feature complète |
| `python main.py index [--force]` | Indexe/ré-indexe les règles ai-system/ |
| `python main.py status` | Vérifie l'installation (Ollama, ChromaDB, API key, Graphify) |

## Architecture du système

```
feature_description + repo_path
         │
         ▼
   [analyze_repo]      ← Graphify + détection stack
         │
         ▼
   [retrieve_context]  ← RAG sur ai-system/ (règles pertinentes seulement)
         │
         ▼
   [decompose_feature] ← Supervisor : 1 phrase → N tâches
         │
         ▼
   [generate_code]     ← 1 agent par tâche (backend/frontend/mobile/test)
         │
         ▼
   [validate_code]     ← Checks déterministes + revue LLM
         │
    ┌────┴─── échec ──→ retour à generate_code (max 2 retries)
    │
    ▼
   [preview]           ← Tableau formaté (Rich)
         │
         ▼
   [human_review]      ← Toi : approuver / rejeter / annuler
         │
         ▼
   [write_files]       ← Écriture dans le repo
```

## Comment ça utilise ai-system/

Le système ne charge **jamais** tout ai-system/ d'un coup. Grâce au RAG :

1. **Indexation** : tous les fichiers markdown sont découpés par sections (##) et transformés en embeddings via `nomic-embed-text` (Ollama local)
2. **Stockage** : les embeddings sont dans ChromaDB (`data/chroma/`), un fichier local — pas de serveur
3. **Requête** : pour chaque tâche, le système récupère les 5 sections les plus pertinentes pour le stack et la couche concernée
4. **Résultat** : ~4000 tokens de contexte ciblé au lieu de ~60K tokens si tout était chargé

Les workflows (new/existing × backend/frontend) sont chargés en entier car ils sont courts (~55 lignes).

## Comment ça utilise Graphify

Graphify cartographie la structure du repo cible **avant** la décomposition en tâches :
- Modules existants (bounded contexts)
- Dépendances entre fichiers
- Entités et relations

Ça permet au système de savoir où placer le nouveau code et quels fichiers existants modifier. Si Graphify n'est pas installé, le système fonctionne quand même (détection de stack par lecture de package.json/requirements.txt).

## Dossiers

| Dossier | Rôle |
|---|---|
| `config/` | Settings (chemins, modèles) + factory LLM |
| `state/` | Définition du state LangGraph |
| `graph/` | StateGraph + noeuds du pipeline |
| `agents/` | Agents spécialisés (supervisor, backend, frontend, mobile, test, validator) |
| `tools/` | Outils LangChain (lecture fichiers, RAG, validation, écriture) |
| `rag/` | Pipeline RAG (chunking, ChromaDB, retrieval) |
| `context/` | Détection stack + assemblage de prompts |
| `data/chroma/` | Base ChromaDB persistante |
