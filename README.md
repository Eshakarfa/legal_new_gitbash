# ⚖️ AI Legal Research Assistant

## 📘 Project Overview
The **AI Legal Research Assistant** is a next-generation legal tech platform designed to revolutionize how legal professionals, students, and researchers interact with Indian case law and the Constitution. Unlike traditional query-based databases, this system leverages **Agentic AI**, **Hybrid Search (Keyword + Semantic)**, and **Multimodal capabilities** to generate comprehensive, grounded legal research reports.

We utilize the power of **Google's Gemini 2.5 Flash Lite** with **Thinking Mode** enabled to perform deep legal reasoning, moving beyond simple information retrieval to true synthesis of legal principles.

---

## 🌟 Key Features

### 1. 🔍 Intelligent Hybrid Search
Combines the precision of keyword matching with the understanding of semantic search.
-   **Keyword Search**: BM25 algorithm via **Elasticsearch** for exact legal term matching.
-   **Semantic Search**: Vector embeddings via **InLegalBERT** and **FAISS** to find conceptually similar cases (e.g., finding "murder" cases when searching for "culpable homicide").
-   **Hybrid Re-ranking**: Weighted combination of both scores for optimal relevance.

### 2. 📝 Autonomous Research Report Generator
A fully agentic workflow that plans, executes, and synthesizes research.
-   **Multimodal Input**: Accepts text queries, **PDF documents**, **Audio recordings**, and **Video evidence** as context.
-   **Thinking Mode**: Uses Gemini's chain-of-thought reasoning to analyze facts and identify legal issues *before* searching.
-   **Grounding**: Verifies all claims against the **Indian Kanoon API** and live web sources to prevent hallucinations.
-   **Export**: Download reports in **PDF** (via `reportlab`/`fpdf`) or **Word** (via `python-docx`).

### 3. 📜 Interactive Constitution Browser
A dedicated interface to navigate the Constitution of India.
-   **Hierarchical View**: Browse by Parts, Articles, and Schedules.
-   **Contextual Search**: Find specific articles instantly.
-   **Citation Stats**: See how many Supreme Court cases cite a specific Article (e.g., "Article 21 cited in 500+ cases").

### 4. 🔮 Case Outcome Prediction (Experimental)
A predictive analytics tool using Machine Learning.
-   Uses **Random Forest Classifier** to analyze historical case patterns (Bench size, Case type, Cited laws).
-   **Disclaimer**: This is an experimental feature designed to identify statistical correlations, not to replace judicial discretion.

---

## 🏗️ Technical Architecture & Deep Dive

This section provides a detailed look at the engineering choices, perfect for understanding the "Why" and "How" of the system.

### 🧠 The RAG Architecture (Retrieval-Augmented Generation)
We implement an advanced RAG pipeline to ensure accuracy:
1.  **Query Analysis**: The user's query is analyzed by Gemini to extract key legal terms and intent.
2.  **Retrieval (Hybrid)**:
    *   **Elasticsearch**: Scans the full text of judgments for specific keywords.
    *   **Vector DB (FAISS)**: Finds cases with similar legal context using embeddings.
3.  **Ranking**: Results are re-ranked based on relevance to the legal issue.
4.  **Context Construction**: Top case chunks + User uploaded documents + Constitution articles are fed into the LLM's context window.
5.  **Generation**: Gemini 2.5 Flash Lite synthesizes this context into a structured report with citations.

### 🔎 Why Elasticsearch? (vs. Simple Query-Based Search)
You might ask: *Why use Elasticsearch when we could just use SQL/MongoDB regex queries?*

Even though we currently have ~500 cases, our architecture is designed for scale (10,000+ cases).
1.  **Full-Text Search Engine**: Elasticsearch is built for searching massive text, not just exact matches. It handles *fuzzy matching* (e.g., finding "defence" even if typed "defense").
2.  **BM25 Ranking**: Unlike SQL's boolean (Match/No Match), ES calculates a *relevance score* based on term frequency and inverse document frequency. A case mentioning "Article 21" ten times is more relevant than one mentioning it once.
3.  **Scalability**: Regex queries are O(N) (slow). Elasticsearch uses inverted indices, making search O(1) or O(log N) – instant results even with millions of documents.
4.  **Highlighting**: It natively returns text snippets with the search terms highlighted, essential for legal review.

### 🧬 Vector Search & Embeddings
*   **Model**: We use **InLegalBERT** (a BERT model fine-tuned on Indian Legal documents) instead of generic embeddings. This ensures it understands that "Petitioner" and "Appellant" are related.
*   **Vector Store**:
    *   **Current (Dev)**: We use **FAISS (Facebook AI Similarity Search)**. It is lightweight, extremely fast, and runs locally.
    *   **Future (Prod)**: As we scale to 10k+ cases, we plan to migrate to **Qdrant** or **Pinecone** for managed, persistent vector storage with cloud filtering capabilities.

### 🧪 ML & Predictive Analytics
*   **Algorithm**: **Random Forest Classifier**.
*   **Why**: Selected for its ability to handle non-linear relationships and resistance to overfitting compared to single Decision Trees.
*   **Features**: It learns from features like *Case Category*, *Bench Size*, *Petitioner Type* and *Year of Judgment*.
*   **Status**: **EXPERIMENTAL**. Legal outcomes depend on nuanced facts and arguments, not just metadata. We are currently working on retraining this model with a larger dataset and Natural Language features for better accuracy.

### 💾 Data Storage & Caching
*   **MongoDB**: Stores structured metadata (Case Title, Date, Judge Names, Summaries) and the parsed Constitution.
*   **Caching Strategy**: We cache the full judgement text from Indian Kanoon APIfor the cases to reduce API calls in the RAG chatbot.

---

## 🚀 Project Walkthrough

### 1. The Dashboard
The user lands on an analytics dashboard showing the "Pulse of the Judiciary" – trending laws, max citation years, and recent landmark judgments.

### 2. Legal Research (The Core)
*   The user asks: *"What are the guidelines for arrest under PMLA?"*
*   **Input**: They upload a PDF of the police report (FIR).
*   **Process**:
    *   **Understanding**: The Multimodal Agent reads the FIR and the user query.
    *   **Planning**: It breaks the problem into sub-tasks (e.g., "Search Section 19 PMLA", "Search SC PMLA judgments 2023-2024").
    *   **Execution**: It hits the Indian Kanoon API and our internal database simultaneously.
    *   **Synthesis**: It compiles the findings.
*   **Output**: A professionally formatted report is displayed, downloadable as **.docx** or **.pdf**.

### 3. Constitution Viewer
The user clicks on "Article 21" in the report. They are taken to the Constitution Browser where they can read the full text, see amendments, and view a graph of related cases.

---

## 🛠️ Technology Stack

| Component | Tech | Purpose |
| :--- | :--- | :--- |
| **LLM** | **Gemini 2.5 Flash Lite** | Core intelligence, Thinking Mode, Report Generation |
| **Backend** | **Python (FastAPI)** | High-performance API server |
| **Search (Text)** | **Elasticsearch** | Full-text keyword search & BM25 ranking |
| **Search (Vector)**| **FAISS + InLegalBERT** | Semantic search & Embeddings |
| **Database** | **MongoDB** | Primary data store for cases and users |
| **Frontend** | **React + Tailwind** | Modern, responsive UI |
| **Export** | **ReportLab / Python-docx** | Generating PDF and Word reports |
| **External API** | **Indian Kanoon / Google Search** | Live legal data and grounding |

---

## 💬 Top 10 Judges' Questions & Answers

### Q1: Why use AI for legal research? Isn't it risky (hallucinations)?
**A**: We mitigate hallucination risks by using **RAG (Retrieval Augmented Generation)** and **Grounding**. The AI is *not* allowed to generate laws from memory; it must cite a specific document retrieved from our database or the Indian Kanoon API. If it can't find a source, it states that.

### Q2: Why Elasticsearch? Why not just query your database?
**A**: Database queries (SQL/NoSQL) are binary—matches are either yes or no. Legal research requires **relevance**. Elasticsearch's BM25 algorithm ranks cases by how *significant* the match is. Also, for scaling to 10,000+ cases, direct DB regex searches would become critically slow, whereas Elasticsearch maintains sub-second speeds.

### Q3: How does your search handle synonyms (e.g., "Car" vs "Vehicle")?
**A**: That's where our **Hybrid Search** comes in. While Elasticsearch handles exact words, our **Vector Search (InLegalBERT)** understands semantic meaning. It calculates the mathematical distance between concepts, so it knows "Car" and "Vehicle" are contextually identical in legal terms.

### Q4: You mentioned "Thinking Mode". What is that?
**A**: Most LLMs jump straight to an answer. "Thinking Mode" forces Gemini 2.5 to generate an internal "Chain of Thought" – essentially outlining its logic, weighing counter-arguments, and planning the research steps – *before* producing the final report. This mirrors how a human lawyer thinks.

### Q5: How reliable is the Case Outcome Prediction?
**A**: We clearly label it as **Experimental**. It uses a Random Forest model on metadata (bench strength, case category). It is a statistical aid to see trends, not a "Robot Judge". We are transparent about its limitations to the user. We will further train it on a larger dataset and use other algorithms like XGBoost to improve its accuracy.

### Q6: Can this handle current live cases?
**A**: Yes. Our **Grounding Service** connects to the web (Google Search) and the Indian Kanoon API to fetch the absolute latest judgments that might not yet be in our static database.

### Q7: Why use FAISS instead of a cloud vector DB?
**A**: Currently, for development and cost-efficiency with 500 cases, FAISS (Facebook AI Similarity Search) is the fastest in-memory solution. As we move to production with millions of vectors, we have grouped our code to easily swap the backend for **Qdrant** or **Milvus**.

### Q8: What data formatting do you support for inputs?
**A**: We are multimodal. A lawyer can upload a scanned **PDF** of an FIR, an **Audio** recording of a client briefing, or even a **Video** from a crime scene. Gemini's multimodal capabilities process these directly.

### Q9: How is the Constitution data structured?
**A**: We parsed the raw text into a structured usage of Parts, Articles, and Schedules in MongoDB. This allows us to link every case back to the specific Constitutional Article it interprets, creating a citation graph.

### Q10: What is the future roadmap?
**A**: We plan to:
1.  Scale to 10,000+ cases.
2.  Implement "Moot Court" feature to simulate courtroom arguments based on the research for Law students.
3.  Add "Multilingual Support" to translate judgments into regional Indian languages using Gemini.
