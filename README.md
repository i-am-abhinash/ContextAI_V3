# ContextAI

<p align="center">
  <img src="./docs/readme-hero.svg" width="100%" alt="ContextAI — Context-aware personal knowledge workspace" />
</p>

<p align="center">
  <a href="#what-is-contextai">What is ContextAI?</a> &nbsp;·&nbsp; <a href="#core-capabilities">Core Capabilities</a> &nbsp;·&nbsp; <a href="#ai-architecture">AI Architecture</a> &nbsp;·&nbsp; <a href="#storage-architecture">Storage Architecture</a> &nbsp;·&nbsp; <a href="#system-architecture">System Architecture</a> &nbsp;·&nbsp; <a href="#technology-stack">Technology Stack</a>
</p>

<div align="center">


### Context-Aware Personal Knowledge & Intelligence Workspace

<p>
A local-first AI system for connecting personal information, semantic search,
knowledge graphs, and local language models.
</p>

<br>

<a href="https://github.com/i-am-abhinash/ContextAI_V3">
  <img src="https://img.shields.io/badge/GitHub-ContextAI-181717?style=for-the-badge&logo=github" alt="GitHub">
</a>
<a href="https://www.python.org/">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
</a>
<a href="https://react.dev/">
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React">
</a>
<a href="https://www.electronjs.org/">
  <img src="https://img.shields.io/badge/Electron-Desktop-47848F?style=for-the-badge&logo=electron&logoColor=white" alt="Electron">
</a>

<br><br>

<a href="https://ollama.com/">
  <img src="https://img.shields.io/badge/LLM-Ollama-black?style=flat-square" alt="Ollama">
</a>
<a href="https://spacy.io/">
  <img src="https://img.shields.io/badge/NLP-spaCy-09A3D5?style=flat-square" alt="spaCy">
</a>
<a href="https://www.sbert.net/">
  <img src="https://img.shields.io/badge/Embeddings-Sentence%20Transformers-orange?style=flat-square" alt="Sentence Transformers">
</a>
<a href="https://github.com/lancedb/lancedb">
  <img src="https://img.shields.io/badge/Vector%20DB-LanceDB-blue?style=flat-square" alt="LanceDB">
</a>
<a href="https://kuzudb.com/">
  <img src="https://img.shields.io/badge/Graph%20DB-Kuzu-purple?style=flat-square" alt="Kuzu">
</a>

</div>

---

## Contents

- [What is ContextAI?](#what-is-contextai)
- [The Problem](#the-problem)
- [Core Capabilities](#core-capabilities)
- [AI Pipeline](#ai-pipeline)
- [Hybrid Search](#hybrid-search)
- [AI Architecture](#ai-architecture)
- [Storage Architecture](#storage-architecture)
- [Desktop Application](#desktop-application)
- [Data Connectors](#data-connectors)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Development](#development)
- [Security](#security)
- [Development Status](#development-status)
- [Future Direction](#future-direction)
- [Author](#author)

## What is ContextAI?

**ContextAI** is an experimental context-aware AI workspace designed to connect information from different personal data sources into a unified searchable context.

Instead of treating every email, file, or piece of information as an isolated item, ContextAI explores how these sources can be connected through **semantic relationships, knowledge graphs, and local AI models**.

The system combines:

- 🧠 Natural Language Processing
- 🔎 Semantic and hybrid search
- 🕸️ Knowledge graphs
- 📚 Vector embeddings
- 🤖 Local Large Language Models
- 📧 Gmail integration
- 📁 Filesystem monitoring
- 🖥️ Desktop application interface

---

## The Problem

Traditional search systems are generally designed around matching words.

For example:

> **"Where is this word mentioned?"**

But personal information is often distributed across multiple sources.

A more useful question is:

> **"What information is relevant to what I'm trying to understand?"**

ContextAI explores this problem by connecting information from emails, files, metadata, entities, and semantic relationships into a unified context layer.

---

## Core Capabilities

<table>
<tr>
<td width="50%" valign="top">

### Local AI Processing

ContextAI uses local AI components for:

- Entity extraction
- Natural language processing
- Semantic embeddings
- Structured information extraction

</td>

<td width="50%" valign="top">

### Hybrid Search

Combines multiple retrieval strategies:

- Keyword matching
- Metadata matching
- Semantic vector search
- Context expansion
- Result aggregation

</td>
</tr>

<tr>
<td width="50%" valign="top">

### Knowledge Graph

Uses graph-based storage to represent relationships between knowledge objects and their surrounding context.

</td>

<td width="50%" valign="top">

### Local LLM

Integrates with **Ollama** to support local language-model processing and structured responses.

</td>
</tr>

<tr>
<td width="50%" valign="top">

### Gmail Integration

Connects to Gmail through Google's API and processes authorized email information.

</td>

<td width="50%" valign="top">

### Filesystem Monitoring

Includes filesystem monitoring components for detecting and processing local information sources.

</td>
</tr>
</table>

---

## AI Pipeline

<div align="center">

```text
                    PERSONAL INFORMATION
                             |
                +------------+------------+
                |                         |
              Emails                    Files
                |                         |
                +------------+------------+
                             |
                             v
                    DATA CONNECTORS
                             |
                             v
                    KNOWLEDGE OBJECTS
                             |
                 +-----------+-----------+
                 |                       |
                 v                       v
          ENTITY EXTRACTION       TEXT EMBEDDINGS
               spaCy             Sentence Transformers
                 |                       |
                 v                       v
          KNOWLEDGE GRAPH          VECTOR STORE
               Kuzu                   LanceDB
                 |                       |
                 +-----------+-----------+
                             |
                             v
                       HYBRID SEARCH
                             |
                             v
                   CONTEXT AGGREGATION
                             |
                             v
                         LOCAL LLM
                          Ollama
                             |
                             v
                    CONTEXTUAL OUTPUT
```

</div>

---

## Hybrid Search

ContextAI does not depend on a single retrieval method.

A query can pass through several retrieval strategies before the results are combined.

```text
User Query
    |
    +-- Keyword Search
    |
    +-- Metadata Search
    |
    +-- Semantic Search
    |
    +-- Context Expansion
    |
    v
Result Aggregation
    |
    v
Context Grouping
    |
    v
Ranked Results
```

This allows exact matches and semantically related information to contribute to the same search experience.

---

## AI Architecture

The AI layer combines several specialized components.

<table>
<tr>
<th>Component</th>
<th>Purpose</th>
</tr>

<tr>
<td><b>spaCy</b></td>
<td>Entity extraction and NLP</td>
</tr>

<tr>
<td><b>Sentence Transformers</b></td>
<td>Semantic embedding generation</td>
</tr>

<tr>
<td><b>Ollama</b></td>
<td>Local large language model processing</td>
</tr>

<tr>
<td><b>PyTorch</b></td>
<td>Machine-learning infrastructure</td>
</tr>

<tr>
<td><b>Transformers</b></td>
<td>NLP model ecosystem</td>
</tr>
</table>

The embedding pipeline uses the `all-MiniLM-L6-v2` model.

---

## Storage Architecture

Different storage systems are used for different types of information.

<table>
<tr>
<th>Storage</th>
<th>Purpose</th>
</tr>

<tr>
<td><b>Kuzu</b></td>
<td>Knowledge graph relationships</td>
</tr>

<tr>
<td><b>LanceDB</b></td>
<td>Vector and semantic search</td>
</tr>

<tr>
<td><b>SQLite</b></td>
<td>Local application state</td>
</tr>

<tr>
<td><b>JSON</b></td>
<td>Structured data and intermediate information</td>
</tr>
</table>

This separation allows graph relationships, vector similarity, and application state to be handled independently.

---

## Desktop Application

ContextAI also contains a desktop interface built using:

<div align="center">

| Technology | Role |
|:---:|---|
| ⚡ **Electron** | Desktop application runtime |
| ⚛️ **React** | User interface |
| 🔷 **TypeScript** | Application development |
| ⚡ **Vite** | Frontend tooling |
| 🎨 **Tailwind CSS** | Interface styling |
| ✨ **Lucide React** | UI icons |

</div>

The desktop layer provides the user-facing interface for the underlying AI and data-processing components.

---

## Data Connectors

### Gmail

The Gmail connector uses Google's OAuth flow and Gmail API.

It can:

- Authenticate with Google
- Monitor unread messages
- Extract email metadata
- Calculate an initial importance score
- Normalize email information
- Store local processing state

### Filesystem

A filesystem watcher is included for monitoring local information sources and detecting changes that can be processed by the system.

---

## System Architecture

<div align="center">

```text
+-------------------------------------------------------+
|                   DATA SOURCES                        |
|                                                       |
|        Gmail       Files       Other Data             |
+--------------------------+----------------------------+
                           |
                           v
+-------------------------------------------------------+
|                    CONNECTORS                         |
|                                                       |
|       Gmail API       Filesystem       Data Sources   |
+--------------------------+----------------------------+
                           |
                           v
+-------------------------------------------------------+
|                KNOWLEDGE PROCESSING                   |
|                                                       |
|     NLP      Entities      Metadata      Embeddings   |
+--------------------------+----------------------------+
                           |
              +------------+------------+
              |                         |
              v                         v
       +-------------+           +-------------+
       |    Kuzu     |           |   LanceDB   |
       | Knowledge   |           |   Vectors   |
       |   Graph     |           |             |
       +-------------+           +-------------+
              |                         |
              +------------+------------+
                           |
                           v
+-------------------------------------------------------+
|                    HYBRID SEARCH                      |
+--------------------------+----------------------------+
                           |
                           v
+-------------------------------------------------------+
|                CONTEXT AGGREGATION                    |
+--------------------------+----------------------------+
                           |
                           v
+-------------------------------------------------------+
|                    LOCAL LLM                          |
|                      Ollama                           |
+--------------------------+----------------------------+
                           |
                           v
+-------------------------------------------------------+
|                  CONTEXTUAL OUTPUT                    |
+-------------------------------------------------------+
```

</div>

---

## Technology Stack

<table>
<tr>
<td><b>Artificial Intelligence</b></td>
<td>spaCy · Sentence Transformers · Transformers · PyTorch · Ollama</td>
</tr>

<tr>
<td><b>Search & Knowledge</b></td>
<td>Kuzu · LanceDB · Semantic Search · Hybrid Search</td>
</tr>

<tr>
<td><b>Backend</b></td>
<td>Python · FastAPI · AsyncIO</td>
</tr>

<tr>
<td><b>Desktop</b></td>
<td>Electron · React · TypeScript · Vite · Tailwind CSS</td>
</tr>

<tr>
<td><b>Storage</b></td>
<td>SQLite · PyArrow · JSON</td>
</tr>

<tr>
<td><b>Integrations</b></td>
<td>Gmail API · Google OAuth · Filesystem Watcher</td>
</tr>
</table>

---

## Project Structure

```text
ContextAI_V3/
|
+-- cmd/
|
+-- desktop/
|   +-- src/
|   +-- public/
|   +-- main.cjs
|   +-- package.json
|   +-- vite.config.ts
|   +-- tsconfig.json
|
+-- internal/
|   +-- ai/
|   +-- domain/
|   +-- engine/
|   +-- plugins/
|   +-- search/
|   +-- storage/
|
+-- pkg/
|
+-- requirements.txt
+-- .env.template
+-- README.md
```

---

## Configuration

ContextAI uses environment-based configuration for external credentials.

Create your local environment configuration using:

```text
.env.template
```

Example:

```env
IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USER=your_email@gmail.com
IMAP_PASS=your_app_password
```

For Gmail API functionality, valid Google OAuth credentials are required.

> ⚠️ **Never commit real credentials, passwords, OAuth tokens, API keys, or other secrets to the repository.**

---

## Development

### 1. Clone the repository

```bash
git clone https://github.com/i-am-abhinash/ContextAI_V3.git
cd ContextAI_V3
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Install desktop dependencies

```bash
cd desktop
npm install
```

### 4. Run the development environment

```bash
npm run dev
```

### 5. Run Electron development

```bash
npm run electron:dev
```

### 6. Build the desktop application

```bash
npm run build
```

---

## Security

If connecting ContextAI to real personal or institutional data:

- Never commit passwords or API keys.
- Use environment variables for credentials.
- Keep OAuth tokens outside version control.
- Use test or synthetic data when sharing the project publicly.
- Review generated database and cache files before committing them.

---

## Development Status

<div align="center">

### Active Development

</div>

ContextAI is an **active experimental project** exploring context-aware information retrieval and local AI systems.

The repository contains components for:

- Local NLP
- Semantic embeddings
- Hybrid retrieval
- Knowledge graphs
- Vector storage
- Gmail integration
- Filesystem monitoring
- Local LLM integration
- Electron and React desktop development

Some components are still under active development and experimentation.

---

## Future Direction

Potential future improvements include:

- More advanced context ranking
- Improved intent and ontology expansion
- Additional data connectors
- Graph-based reasoning
- Better context explainability
- Background synchronization
- Improved local-model management
- Production-grade packaging
- Deployment and monitoring

---

## Author

<div align="center">

### Gowri Abhinash

**AI/ML Engineering Student & Software Developer**

<br>

<a href="https://github.com/i-am-abhinash">
  <img src="https://img.shields.io/badge/GitHub-i--am--abhinash-181717?style=for-the-badge&logo=github" alt="GitHub">
</a>

<a href="https://www.linkedin.com/in/gowri-abhinash-modugumudi-a7a1aa2b">
  <img src="https://img.shields.io/badge/LinkedIn-Gowri%20Abhinash-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn">
</a>

</div>

---

<div align="center">

### Building toward more context-aware AI systems.

**Explore the repository to see how local AI, semantic search, and knowledge graphs work together.**

<br>

⭐ **If you find ContextAI interesting, consider giving the repository a star.**

</div>
