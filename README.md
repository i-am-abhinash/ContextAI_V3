# 🧠 ContextAI

### Context-Aware Personal Knowledge & Intelligence Workspace

A local-first AI system for connecting personal information, semantic search, knowledge graphs, and local language models.

---

## 📌 Overview

**ContextAI** is an experimental context-aware AI workspace designed to bring information from different personal data sources into a unified searchable context.

The system combines:

- Natural Language Processing
- Semantic embeddings
- Knowledge graphs
- Hybrid search
- Local Large Language Models
- Email integration
- File-system monitoring
- Context aggregation

The goal is to move beyond traditional keyword-based search toward **context-aware information retrieval**.

---

## 🎯 The Problem

Traditional search systems mainly answer:

> Where is this word mentioned?

Context-aware retrieval aims to answer something closer to:

> What information is relevant to what I'm trying to understand?

Information related to a single topic may exist across emails, files, documents, and previously discovered entities.

ContextAI explores how these disconnected pieces of information can be connected and retrieved as a unified context.

---

## 💡 Core Capabilities

### 🧠 Local AI Processing

Uses local AI components for:

- Entity extraction
- Semantic embeddings
- Text processing
- Structured information extraction

### 🔎 Hybrid Search

Combines multiple retrieval strategies:

- Keyword matching
- Metadata matching
- Semantic vector search
- Context-aware result aggregation

### 🕸️ Knowledge Graph

Uses graph-based storage to represent relationships between knowledge objects and their surrounding context.

### 🤖 Local LLM

Integrates with **Ollama** to support local language-model processing and structured responses.

### 📧 Gmail Integration

Connects to Gmail through Google's API and processes authorized email information.

### 📁 File Monitoring

Includes filesystem monitoring components for detecting and processing local information sources.

---

## 🔬 AI Pipeline

```text
Personal Information
        |
        +-------------------+
        |                   |
      Emails              Files
        |                   |
        +---------+---------+
                  |
                  v
          Data Connectors
                  |
                  v
          Knowledge Objects
                  |
        +---------+---------+
        |                   |
        v                   v
 Entity Extraction    Text Embeddings
      spaCy           Sentence Transformers
        |                   |
        v                   v
 Knowledge Graph       Vector Store
      Kuzu                LanceDB
        |                   |
        +---------+---------+
                  |
                  v
             Hybrid Search
                  |
                  v
          Context Aggregation
                  |
                  v
              Local LLM
               Ollama
                  |
                  v
        Contextual Response
```

---

## 🔎 Hybrid Search

The search architecture combines different retrieval approaches instead of depending on a single search method.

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

## 🤖 AI Architecture

The AI layer combines multiple components:

| Component | Purpose |
| --- | --- |
| spaCy | Entity extraction and NLP |
| Sentence Transformers | Semantic embeddings |
| Ollama | Local LLM processing |
| PyTorch | Machine-learning infrastructure |
| Transformers | NLP model ecosystem |

The embedding pipeline uses the `all-MiniLM-L6-v2` model.

---

## 🗄️ Storage Architecture

Different storage systems are used for different types of information.

| Storage | Purpose |
| --- | --- |
| Kuzu | Knowledge graph |
| LanceDB | Vector and semantic search |
| SQLite | Local application state |
| JSON | Structured data |

This separation allows graph relationships, vector similarity, and local application state to be handled independently.

---

## 🖥️ Desktop Application

ContextAI also contains a desktop interface built using:

- Electron
- React
- TypeScript
- Vite
- Tailwind CSS
- Lucide React

The desktop layer provides the user-facing interface for the underlying AI and data-processing components.

---

## 📧 Data Connectors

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

## 🏗️ Architecture

```text
+-----------------------+
|     Data Sources      |
|                       |
| Gmail | Files | Data  |
+-----------+-----------+
            |
            v
+-----------------------+
|      Connectors       |
+-----------+-----------+
            |
            v
+-----------------------+
| Knowledge Processing  |
|                       |
| NLP | Embeddings      |
| Entities | Metadata   |
+-----------+-----------+
            |
       +----+----+
       |         |
       v         v
+----------+ +----------+
|  Kuzu    | | LanceDB  |
|  Graph   | | Vectors  |
+----------+ +----------+
       |         |
       +----+----+
            |
            v
+-----------------------+
|    Hybrid Search      |
+-----------+-----------+
            |
            v
+-----------------------+
|   Context Aggregation |
+-----------+-----------+
            |
            v
+-----------------------+
|     Ollama / LLM      |
+-----------+-----------+
            |
            v
+-----------------------+
|   Contextual Output   |
+-----------------------+
```

---

## 🛠️ Technology Stack

### Artificial Intelligence

`spaCy` `Sentence Transformers` `Transformers` `PyTorch` `Ollama`

### Search and Knowledge

`Kuzu` `LanceDB` `Semantic Search` `Hybrid Search`

### Backend

`Python` `FastAPI` `AsyncIO`

### Desktop

`Electron` `React` `TypeScript` `Vite` `Tailwind CSS`

### Storage

`SQLite` `PyArrow` `JSON`

### Integrations

`Gmail API` `Google OAuth` `Filesystem Watcher`

---

## 📂 Project Structure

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

## ⚙️ Configuration

ContextAI uses environment-based configuration for external credentials.

Create your local environment configuration using:

`.env.template`

Example:

```env
IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USER=your_email@gmail.com
IMAP_PASS=your_app_password
```

For Gmail API functionality, valid Google OAuth credentials are required.

> **Never commit real credentials, passwords, OAuth tokens, API keys, or other secrets to the repository.**

---

## 🚀 Development

### Python Setup

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

### Desktop Setup

Move into the desktop application:

```bash
cd desktop
```

Install dependencies:

```bash
npm install
```

Run the development environment:

```bash
npm run dev
```

For Electron development:

```bash
npm run electron:dev
```

Build the desktop application:

```bash
npm run build
```

---

## 🧪 Development Status

ContextAI is an **active experimental project** exploring context-aware information retrieval and local AI systems.

The repository currently contains components for:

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

## 🔮 Future Direction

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

## 👨‍💻 Author

### Gowri Abhinash

AI/ML Engineering Student & Software Developer

[GitHub](https://github.com/i-am-abhinash)

[LinkedIn](https://www.linkedin.com/in/gowri-abhinash-modugumudi-a7a1aa2b)

---

### 🧠 Building toward more context-aware AI systems.

⭐ Explore the repository to see how the individual components work together.
