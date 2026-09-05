<div align="center">

# 🧠 ContextAI

### Context-Aware Personal Knowledge & Intelligence Workspace

**A local-first AI system that connects emails, files, semantic search, knowledge graphs, and local language models into a unified context layer.**

<br>

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=black)
![Electron](https://img.shields.io/badge/Electron-Desktop-47848F?style=flat-square&logo=electron&logoColor=white)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black?style=flat-square)
![spaCy](https://img.shields.io/badge/NLP-spaCy-09A3D5?style=flat-square)
![Sentence Transformers](https://img.shields.io/badge/Embeddings-SentenceTransformers-orange?style=flat-square)

</div>

---

## 📌 Overview

**ContextAI** is an experimental context-aware AI workspace designed to bring information from different personal data sources into a unified searchable context.

Instead of treating every email or document as an isolated piece of information, the system combines:

- Natural-language processing
- Semantic embeddings
- Knowledge-graph relationships
- Hybrid search
- Local language models
- Email integration
- File-system monitoring
- Context aggregation

The goal is to make information retrieval more **context-aware rather than purely keyword-based**.

---

## 🎯 The Problem

Traditional search systems often answer:

> **"Where is this word mentioned?"**

Context-aware retrieval aims to answer something closer to:

> **"What information is relevant to what I'm trying to understand?"**

For example, information related to an internship could exist across:

- Emails
- Documents
- Files
- Previous related information
- Connected entities

ContextAI attempts to connect these pieces and surface them together.

---

## 🧩 Core Capabilities

<table>
<tr>
<td width="50%" valign="top">

### 🧠 Local AI Processing

Uses local NLP and embedding models for:

- Entity extraction
- Semantic embeddings
- Text understanding
- Structured opportunity extraction

</td>

<td width="50%" valign="top">

### 🔎 Hybrid Search

Combines multiple retrieval strategies:

- Filename matching
- Metadata matching
- Semantic vector search
- Context-aware result aggregation

</td>
</tr>

<tr>
<td width="50%" valign="top">

### 🕸️ Knowledge Graph

Uses graph-based relationships to connect knowledge objects with their surrounding contexts.

</td>

<td width="50%" valign="top">

### 🤖 Local LLM

Integrates with **Ollama** for local language-model generation and structured JSON responses.

</td>
</tr>

<tr>
<td width="50%" valign="top">

### 📧 Gmail Integration

Connects to Gmail through Google's API and monitors unread messages for processing.

</td>

<td width="50%" valign="top">

### 📁 File Monitoring

Includes filesystem watcher components for detecting and processing local information sources.

</td>
</tr>
</table>

---

## 🔬 AI Pipeline

The current architecture combines several AI components rather than relying on a single model.

```text
             Personal Information
                      │
          ┌───────────┴───────────┐
          │                       │
       Emails                   Files
          │                       │
          └───────────┬───────────┘
                      ▼
              Data Connectors
                      │
                      ▼
             Knowledge Objects
                      │
          ┌───────────┴───────────┐
          │                       │
          ▼                       ▼
    Entity Extraction       Text Embeddings
        spaCy               SentenceTransformers
          │                       │
          ▼                       ▼
     Knowledge Graph          Vector Store
        Kuzu                  LanceDB
          │                       │
          └───────────┬───────────┘
                      ▼
                Hybrid Search
                      │
                      ▼
              Context Aggregation
                      │
                      ▼
                 Local LLM
                  Ollama
                      │
                      ▼
              Contextual Response
