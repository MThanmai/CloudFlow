"""
Production-Grade RAG Pipeline
backend/src/rag/pipeline.py

Features:
- Semantic retrieval (FAISS)
- Keyword retrieval (BM25)
- Hybrid ranking
- Multi-layer validation
- Hallucination control
- LLM generation (optional)
"""

import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
import requests
from typing import Dict, List, Tuple


class RAGPipeline:
    """Production RAG system"""
    
    def __init__(self):
        # Load components
        self.model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
        self.index = faiss.read_index("data/faiss_index.bin")
        
        with open("data/faq_metadata.json", "r") as f:
            self.metadata = json.load(f)
        
        with open("data/faqs.json", "r") as f:
            faqs_data = json.load(f)
            self.faqs = faqs_data["faqs"]
        
        # Initialize BM25
        self._init_bm25()
    
    def _init_bm25(self):
        """Initialize BM25 for keyword matching"""
        texts = [f"{faq['question']} {faq['answer']}" for faq in self.faqs]
        tokenized = [text.lower().split() for text in texts]
        self.bm25 = BM25Okapi(tokenized)
    
    def _semantic_search(self, query: str, k: int = 5) -> List[Tuple[int, float]]:
        query_embedding = self.model.encode([query], normalize_embeddings=True)[0].astype(np.float32)
        distances, indices = self.index.search(np.array([query_embedding]), k=k)
        results = [(int(idx), float(score)) for idx, score in zip(indices[0], distances[0])]
        return results
    
    def _keyword_search(self, query: str, k: int = 5) -> List[Tuple[int, float]]:
        tokens = query.lower().split()
        scores = self.bm25.get_scores(tokens)
        top_indices = np.argsort(scores)[-k:][::-1]
        results = [(int(idx), float(scores[idx])) for idx in top_indices]
        return results
    
    def _hybrid_retrieval(self, query: str, k: int = 5) -> List[Tuple[int, float]]:
        semantic_results = self._semantic_search(query, k=k)
        keyword_results = self._keyword_search(query, k=k)
        
        combined = {}
        for idx, score in semantic_results:
            combined[idx] = {"semantic": score}
        for idx, score in keyword_results:
            if idx in combined:
                combined[idx]["keyword"] = score
            else:
                combined[idx] = {"keyword": score}
        
        final_scores = []
        for idx, scores_dict in combined.items():
            semantic_score = scores_dict.get("semantic", 0.0)
            keyword_score = scores_dict.get("keyword", 0.0)
            hybrid_score = (0.7 * semantic_score) + (0.3 * keyword_score)
            final_scores.append((idx, hybrid_score))
        
        final_scores.sort(key=lambda x: x[1], reverse=True)
        return final_scores[:k]
    
    def _validate_query(self, query: str) -> Tuple[bool, str]:
        if not query or len(query.strip()) == 0:
            return False, "Query cannot be empty"
        if len(query) > 500:
            return False, "Query too long (max 500 characters)"
        if len(query.split()) < 2:
            return False, "Query too short (minimum 2 words)"
        return True, "Valid"
    
    def _validation_layer(self, top_results: List[Tuple[int, float]]) -> Dict:
        if not top_results:
            return {
                "confidence": "REJECTED",
                "reason": "No relevant documents found",
                "use_response": "I don't have information about this topic. Please contact support@cloudflow.com"
            }
        best_idx, best_score = top_results[0]
        if best_score < 0.65:
            return {
                "confidence": "REJECTED",
                "reason": "Low relevance score",
                "use_response": "I'm not confident answering this. Please try rephrasing or contact support."
            }
        if best_score < 0.80:
            return {
                "confidence": "MEDIUM",
                "best_idx": best_idx,
                "best_score": best_score
            }
        return {
            "confidence": "HIGH",
            "best_idx": best_idx,
            "best_score": best_score
        }
    
    def _generate_answer_with_llm(self, query: str, context: str) -> str:
        """Optional LLM generation"""
        try:
            api_url = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1"
            prompt = f"""Based on this documentation, answer the user's question concisely.

Documentation:
{context}

User Question: {query}

Answer (be concise, max 3 sentences):"""
            headers = {"Authorization": "Bearer hf_placeholder"}
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 100,
                    "temperature": 0.7,
                    "do_sample": True
                }
            }
            response = requests.post(api_url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get("generated_text", "").strip()
            return self._fallback_answer(query, context)
        except Exception as e:
            print(f"LLM generation error: {e}")
            return self._fallback_answer(query, context)
    
    def _fallback_answer(self, query: str, context: str) -> str:
        lines = context.split(".")
        for line in lines:
            if any(word in query.lower() for word in ["how", "what", "why", "where"]):
                if len(line.strip()) > 20:
                    return line.strip() + "."
        return "Based on our documentation: " + lines[0] if lines else "No answer available."
    
    def process_query(self, query: str) -> Dict:
        """RAG pipeline response with top 3 FAQs + best match"""
        is_valid, validation_msg = self._validate_query(query)
        if not is_valid:
            return {
                "answer": validation_msg,
                "confidence": "REJECTED",
                "similarity_score": 0.0,
                "retrieved_faqs": [],
                "sources": [],
                "retrieved_faq_ids": [],
                "best_match": None
            }
        
        top_results = self._hybrid_retrieval(query, k=5)
        validation = self._validation_layer(top_results)
        
        if validation["confidence"] == "REJECTED":
            return {
                "answer": validation["use_response"],
                "confidence": validation["confidence"],
                "similarity_score": 0.0,
                "retrieved_faqs": [],
                "sources": [],
                "retrieved_faq_ids": [],
                "best_match": None
            }
        
        # Assign similarity and confidence for each top 3 FAQ
        top_3_results = top_results[:3]
        retrieved_faqs = []
        for idx, score in top_3_results:
            faq = self.faqs[idx].copy()
            faq["similarity_score"] = float(score)
            if score >= 0.85:
                faq["confidence"] = "High"
            elif score >= 0.65:
                faq["confidence"] = "Medium"
            else:
                faq["confidence"] = "Low"
            retrieved_faqs.append(faq)
        
        # Determine best match
        best_faq = max(retrieved_faqs, key=lambda x: x["similarity_score"])
        best_faq_answer = best_faq["answer"]
        if best_faq["confidence"] == "Medium":
            best_faq_answer += "\n\n⚠️ Note: Medium confidence. Verify if critical."
        
        # Optional LLM answer (can be ignored for now)
        context = "\n\n".join([f"{f['question']}\n{f['answer']}" for f in retrieved_faqs])
        _ = self._generate_answer_with_llm(query, context)
        
        return {
            "answer": best_faq_answer,
            "confidence": best_faq["confidence"],
            "similarity_score": best_faq["similarity_score"],
            "retrieved_faqs": retrieved_faqs,
            "sources": [f"FAQ #{faq['id']}" for faq in retrieved_faqs],
            "retrieved_faq_ids": [faq["id"] for faq in retrieved_faqs],
            "best_match": best_faq
        }

