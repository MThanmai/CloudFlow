# CloudFlow Support Copilot - RAG System

A production-grade Retrieval-Augmented Generation (RAG) chatbot for customer support, built with FastAPI, LangChain.

---

## 📋 Project Overview

CloudFlow Support Copilot is an intelligent FAQ support system that uses semantic search and LLM generation to provide accurate, grounded answers to user queries. The system implements multi-layer hallucination control and hybrid retrieval for high accuracy.

### Key Features

- ✅ **Hybrid Retrieval**: Combines semantic embeddings (FAISS) + keyword matching (BM25)
- ✅ **Hallucination Control**: Multi-layer validation with confidence thresholds
- ✅ **Source Attribution**: Every answer shows retrieved FAQ sources
- ✅ **User Feedback**: Analytics system for continuous improvement
- ✅ **Production-Ready**: Error handling, logging, and graceful degradation

---

## 🏗️ Architecture

### System Design

```
┌──────────────────────────────────────────────────────┐
│              FastAPI Backend                         │
│                                                      │
│  ┌────────────────────────────────────────────────┐ │
│  │           RAG Pipeline                         │ │
│  │                                                │ │
│  │  1. Query Input                                │ │
│  │       ↓                                        │ │
│  │  2. Embedding Generation                       │ │
│  │     (all-mpnet-base-v2, 768-dim)              │ │
│  │       ↓                                        │ │
│  │  3. Hybrid Retrieval                           │ │
│  │     ├─ Semantic Search (FAISS - 70%)          │ │
│  │     └─ Keyword Search (BM25 - 30%)            │ │
│  │       ↓                                        │ │
│  │  4. Multi-Layer Validation                     │ │
│  │     ├─ Relevance Check                        │ │
│  │     ├─ Confidence Threshold (0.65/0.80)       │ │
│  │     ├─ Query-Answer Alignment                 │ │
│  │     └─ Contradiction Detection                │ │
│  │       ↓                                        │ │
│  │  5. LLM Generation                             │ │
│  │     (Hugging Face Inference API)              │ │
│  │       ↓                                        │ │
│  │  6. Grounded Answer + Sources                  │ │
│  └────────────────────────────────────────────────┘ │
│                                                      │
│  ┌────────────────────────────────────────────────┐ │
│  │        Data Components                         │ │
│  │  • FAQ Dataset (30 SaaS FAQs)                 │ │
│  │  • FAISS Index (cosine similarity)            │ │
│  │  • SQLite Database (users, logs, feedback)    │ │
│  └────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────┘
```

### Model Architecture

```
Input Query: "How do I upgrade my plan?"
     ↓
┌────────────────────────────────────────┐
│   Embedding Layer                      │
│   Model: all-mpnet-base-v2            │
│   Dimension: 768                       │
│   Normalization: Yes (for cosine)     │
└────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────┐
│   Retrieval Layer                      │
│                                        │
│   [Semantic Branch - 70%]             │
│   • FAISS IndexFlatIP                 │
│   • Cosine Similarity                 │
│   • Top-5 Results                     │
│                                        │
│   [Keyword Branch - 30%]              │
│   • BM25Okapi Algorithm               │
│   • Token-based Matching              │
│   • Top-5 Results                     │
│                                        │
│   ↓ Hybrid Fusion                     │
│   Final Score = 0.7*semantic + 0.3*bm25│
└────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────┐
│   Validation Layer                     │
│                                        │
│   IF score < 0.65: REJECT             │
│   IF 0.65 ≤ score < 0.80: MEDIUM      │
│   IF score ≥ 0.80: HIGH               │
└────────────────────────────────────────┘
     ↓
┌────────────────────────────────────────┐
│   Generation Layer                     │
│   • Context: Top-3 Retrieved FAQs     │
│   • Model: HF Inference (Mistral-7B)  │
│   • Max Tokens: 100                    │
│   • Temperature: 0.7                   │
└────────────────────────────────────────┘
     ↓
Output: Grounded Answer + Sources + Confidence
```

---

## 🎯 RAG Pipeline Details

### 1. Embedding Generation

**Model**: `all-mpnet-base-v2`
- **Architecture**: Sentence Transformer (MPNet-based)
- **Dimension**: 768
- **Normalization**: L2 normalized for cosine similarity
- **Performance**: 87%+ accuracy on MTEB benchmark

**Process**:
```python
Input: "How do I upgrade my plan?"
   ↓
Tokenization → [101, 2129, 2079, 1045, ...]
   ↓
Encoding → 768-dimensional vector
   ↓
Normalization → Unit vector (L2 norm = 1)
   ↓
Output: [0.023, -0.045, 0.067, ..., 0.012]
```

### 2. Hybrid Retrieval

**A. Semantic Search (70% weight)**

```
Technology: FAISS IndexFlatIP
Similarity Metric: Inner Product (normalized = cosine)
Process:
  1. Convert query to embedding
  2. Search FAISS index
  3. Get top-5 with similarity scores
  4. Score range: 0.0 to 1.0
```

**B. Keyword Search (30% weight)**

```
Algorithm: BM25Okapi
Parameters:
  - k1 = 1.5 (term frequency saturation)
  - b = 0.75 (length normalization)
Process:
  1. Tokenize query
  2. Calculate BM25 scores for all docs
  3. Get top-5 ranked results
```

**C. Hybrid Fusion**

```python
for each document:
    semantic_score = faiss_similarity(query, doc)
    keyword_score = bm25_score(query, doc)
    
    final_score = (0.7 * semantic_score) + (0.3 * keyword_score)
    
rank by final_score (descending)
return top-5
```

### 3. Multi-Layer Validation

**Layer 1: Relevance Check**
```
IF no documents retrieved:
    RETURN "I don't have information about this topic"
```

**Layer 2: Confidence Threshold**
```
IF top_score < 0.65:
    RETURN "Low confidence - rejected"
    REASON: Document not relevant enough

IF 0.65 ≤ top_score < 0.80:
    RETURN answer + "⚠️ Medium confidence warning"
    
IF top_score ≥ 0.80:
    RETURN answer (high confidence)
```

**Layer 3: Query-Answer Alignment**
```
CHECK: Does generated answer contain query keywords?
IF NOT aligned:
    RETURN "Cannot generate confident answer"
```

**Layer 4: Contradiction Detection**
```
CHECK: Does answer contradict source FAQ?
IF contradiction detected:
    RETURN source FAQ directly (no generation)
```

**Layer 5: Confidence Calibration**
```
MEDIUM confidence answers include:
    "⚠️ Note: This answer has medium confidence. 
     Please verify with official documentation if critical."
```

### 4. Answer Generation

**LLM Configuration**:
```
Model: Mistral-7B-Instruct-v0.1 (via HF Inference API)
Max Tokens: 100
Temperature: 0.7
Top-p: 0.9
```

**Prompt Template**:
```
Based on this documentation, answer the user's question concisely.

Documentation:
{retrieved_faq_1}
{retrieved_faq_2}
{retrieved_faq_3}

User Question: {query}

Answer (be concise, max 3 sentences):
```

**Grounding Strategy**:
- Context limited to top-3 retrieved FAQs only
- No external knowledge allowed
- Answer must derive from provided context
- Source attribution required

### 5. Hallucination Prevention

**Techniques Implemented**:

1. **Grounded Generation**: All answers based on retrieved FAQs
2. **Source Attribution**: Shows which FAQs were used
3. **Confidence Scoring**: Visible similarity scores (0-1 range)
4. **Rejection Logic**: Uncertain queries return "I don't know"
5. **No Inference**: System never invents information
6. **Context Limiting**: Only top-3 FAQs used as context
7. **Validation Checks**: Query-answer alignment verification

**Example**:
```
Query: "Do you accept Bitcoin?"
Retrieved: FAQ #4 (payments) - Score: 0.71

Validation:
  ✓ Score > 0.65 (pass threshold)
  ✗ Bitcoin NOT mentioned in FAQ #4
  
Action: Generate answer mentioning only what's in FAQ
Result: "We accept Visa, Mastercard, and PayPal."
        (NOT "We don't accept Bitcoin" - that would be inference)
```

---

### Key Libraries
```
sentence-transformers==2.2.2
faiss-cpu==1.7.4
rank-bm25==0.2.2
langchain==0.1.0
fastapi==0.104.1
```

---

**Built for production-grade AI/ML applications**
