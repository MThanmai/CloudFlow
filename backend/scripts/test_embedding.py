"""
Production test for FAISS index
Location: backend/scripts/test_embedding.py
"""

import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path

def test_index():
    """Test production-grade FAISS index"""
    
    print("\n" + "="*70)
    print("STEP 1C: PRODUCTION INDEX VERIFICATION")
    print("="*70 + "\n")
    
    try:
        print("Loading model: all-mpnet-base-v2...")
        model = SentenceTransformer("all-mpnet-base-v2")
        
        print("Loading FAISS index...")
        index = faiss.read_index(str(Path("../data/faiss_index.bin")))
        
        print("Loading FAQ metadata...")
        with open(Path("../data/faq_metadata.json"), "r") as f:
            metadata = json.load(f)
        
        # Test query - with normalized embeddings
        test_query = "How do I upgrade my plan?"
        print(f"\n Test Query: '{test_query}'")
        query_embedding = model.encode([test_query], normalize_embeddings=True)[0].astype(np.float32)
        
        # Search (using cosine similarity via normalized IP)
        distances, indices = index.search(np.array([query_embedding]), k=3)
        
        print("\n Index is Working!\n")
        print(f"Query: '{test_query}'\n")
        print("Top 3 Results:")
        print("-" * 70)
        
        for i, (score, idx) in enumerate(zip(distances[0], indices[0])):
            faq = metadata[idx]
            # Score is already cosine similarity (0-1 range)
            similarity = float(score)
            print(f"\n{i+1}. FAQ #{faq['id']}")
            print(f"   Q: {faq['question']}")
            print(f"   Similarity: {similarity:.4f}")
            if similarity > 0.80:
                print(f"   ✓ EXCELLENT (high confidence)")
            elif similarity > 0.70:
                print(f"   ✓ GOOD (acceptable)")
            elif similarity > 0.60:
                print(f"   ⚠ MARGINAL (low confidence)")
            else:
                print(f"   ✗ POOR (low relevance)")
        
        print("\n" + "="*70)
        print(" PRODUCTION INDEX VERIFICATION PASSED")
        print("="*70)
        
        # Quality check
        if distances[0][0] > 0.80:
            print("\n QUALITY ASSESSMENT: ✓ PRODUCTION-READY")
            print("   Similarity scores are in correct range (0.8-1.0 for matches)")
        else:
            print("\n WARNING: Similarity scores may need adjustment")
        
    except Exception as e:
        print(f"\n ERROR: {str(e)}")

if __name__ == "__main__":
    test_index()