#!/usr/bin/env python3
"""
PolicyRAG: Retrieval-Augmented Generation Assistant for Employee Benefits Handbook

A single-file RAG system that:
1. Loads benefits_policies.md
2. Chunks by policy boundary (POL-001, POL-002, etc.)
3. Embeds using sentence-transformers (all-MiniLM-L6-v2)
4. Retrieves top-3 policies with cosine similarity
5. Detects conflicts between policies
6. Generates answers using OpenAI (if API key available) or rule-based fallback
7. Cites all policy IDs used
8. Refuses to answer if similarity < 0.40
9. Acknowledges conflicts and ambiguities

Dual-Mode LLM:
- Mode A: OpenAI GPT-3.5-turbo (if OPENAI_API_KEY env var set)
- Mode B: Rule-based fallback (deterministic, no API key needed)
"""

import os
import re
import sys
from typing import List, Dict, Tuple, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class PolicyRAG:
    """Retrieval-Augmented Generation assistant for benefits handbook."""
    
    def __init__(self, handbook_path: str = "data/benefits_policies.md"):
        """Initialize RAG system with handbook and embedding model.
        
        Args:
            handbook_path: Path to benefits_policies.md
        """
        self.handbook_path = handbook_path
        self.policies = {}  # {policy_id: policy_text}
        self.embeddings = {}  # {policy_id: embedding}
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.similarity_threshold = 0.40
        
        # Hardcoded conflict rules (based on benefits_policies.md)
        self.conflicts = {
            ("POL-007", "POL-015"): "401k match schedule change (effective 2026-01-01)",
            ("POL-016", "POL-016"): "POL-016 internal contradiction: 5 years vs 7 years approval"
        }
        
        print("[PolicyRAG] Initializing...")
        self.load_documents()
        self.chunk()
        self.embed()
        print(f"[PolicyRAG] Loaded {len(self.policies)} policies, embedded {len(self.embeddings)} chunks")
    
    def load_documents(self) -> None:
        """Load benefits_policies.md."""
        if not os.path.exists(self.handbook_path):
            raise FileNotFoundError(f"Handbook not found: {self.handbook_path}")
        
        with open(self.handbook_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.raw_content = content
    
    def chunk(self) -> None:
        """Chunk handbook by policy boundary (## POL-### headers)."""
        # Split on ## POL-\d{3} header pattern
        pattern = r'^## (POL-\d{3}).*?(?=^## POL-\d{3}|\Z)'
        matches = re.finditer(pattern, self.raw_content, re.MULTILINE | re.DOTALL)
        
        for match in matches:
            policy_id = match.group(1)
            policy_text = match.group(0).strip()
            self.policies[policy_id] = policy_text
    
    def embed(self) -> None:
        """Create embeddings for all policies."""
        for policy_id, policy_text in self.policies.items():
            embedding = self.model.encode(policy_text, convert_to_tensor=False)
            self.embeddings[policy_id] = embedding
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[str, float, str]]:
        """Retrieve top-k policies by cosine similarity to query.
        
        Args:
            query: User question
            top_k: Number of results to return
        
        Returns:
            List of (policy_id, similarity_score, policy_text) sorted by similarity
        """
        query_embedding = self.model.encode(query, convert_to_tensor=False)
        
        results = []
        for policy_id, policy_embedding in self.embeddings.items():
            similarity = cosine_similarity(
                query_embedding.reshape(1, -1),
                policy_embedding.reshape(1, -1)
            )[0][0]
            results.append((policy_id, float(similarity), self.policies[policy_id]))
        
        # Sort by similarity descending
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
    
    def detect_conflicts(self, policy_ids: List[str]) -> List[str]:
        """Detect known conflicts between retrieved policies.
        
        Args:
            policy_ids: List of policy IDs
        
        Returns:
            List of conflict descriptions (if any)
        """
        conflicts = []
        
        # Check POL-007 vs POL-015 (401k match change)
        if "POL-007" in policy_ids and "POL-015" in policy_ids:
            conflicts.append(
                "CONFLICT: POL-007 describes current 401k match (100% first 3%, 50% next 2%). "
                "POL-015 supersedes this effective 2026-01-01 with new schedule (100% first 4%, immediate vesting). "
                "Employees should verify which schedule applies to their enrollment date."
            )
        
        # Check POL-016 internal ambiguity
        if "POL-016" in policy_ids:
            conflicts.append(
                "AMBIGUITY: POL-016 states sabbatical is 'eligible after 5 years' but 'approved only for 7+ years.' "
                "This appears contradictory. Employees should consult People Operations for clarification."
            )
        
        # Check POL-005 vs POL-006 (HSA/FSA mutual exclusion)
        if "POL-005" in policy_ids and "POL-006" in policy_ids:
            conflicts.append(
                "MUTUAL EXCLUSION: POL-005 describes HSA. POL-006 states FSA and HSA cannot be selected together. "
                "Employees must choose one account type."
            )
        
        return conflicts
    
    def answer_openai(self, query: str, retrieved_policies: List[Tuple[str, float, str]]) -> Tuple[str, List[str]]:
        """Generate answer using OpenAI GPT-3.5-turbo (if API key available).
        
        Args:
            query: User question
            retrieved_policies: List of (policy_id, similarity, text)
        
        Returns:
            (answer, policy_ids)
        """
        try:
            import openai
        except ImportError:
            return None  # Fall back to rule-based
        
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return None  # Fall back to rule-based
        
        # Construct context
        context = "\n\n".join([
            f"### {policy_id} (similarity: {score:.3f})\n{text}"
            for policy_id, score, text in retrieved_policies
        ])
        
        prompt = f"""You are a benefits handbook assistant. Answer the user's question using ONLY the provided policies. 

Rules:
1. Answer based ONLY on the provided context.
2. Do NOT add external knowledge.
3. If the handbook doesn't answer, say: "The handbook does not provide enough information to answer this question."
4. If policies conflict, present both sides and cite both sources.
5. End every response with a "Sources:" section listing policy IDs.

Context:
{context}

User Question: {query}

Answer:"""
        
        try:
            openai.api_key = api_key
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=500
            )
            answer = response.choices[0].message["content"].strip()
            policy_ids = [p[0] for p in retrieved_policies]
            return answer, policy_ids
        except Exception as e:
            print(f"[PolicyRAG] OpenAI error: {e}. Falling back to rule-based mode.")
            return None  # Fall back to rule-based
    
    def answer_rulebased(self, query: str, retrieved_policies: List[Tuple[str, float, str]]) -> Tuple[str, List[str]]:
        """Generate answer using rule-based fallback (deterministic, no API key needed).
        
        Args:
            query: User question
            retrieved_policies: List of (policy_id, similarity, text)
        
        Returns:
            (answer, policy_ids)
        """
        policy_ids = [p[0] for p in retrieved_policies]
        
        # Extract first 2-3 sentences from each policy
        answer_parts = []
        for policy_id, score, text in retrieved_policies:
            # Remove header, extract first few sentences
            text_clean = re.sub(r'^## POL-\d{3}.*?\n', '', text).strip()
            sentences = re.split(r'(?<=[.!?])\s+', text_clean)[:3]
            excerpt = ' '.join(sentences)
            answer_parts.append(f"{policy_id}: {excerpt}")
        
        answer = " ".join(answer_parts)
        return answer, policy_ids
    
    def answer(self, query: str) -> str:
        """Answer user question using RAG pipeline.
        
        Args:
            query: User question
        
        Returns:
            Answer with citations
        """
        # Retrieve
        retrieved = self.retrieve(query, top_k=3)
        
        # Check similarity threshold
        if not retrieved or retrieved[0][1] < self.similarity_threshold:
            return "The handbook does not provide enough information to answer this question.\n\nSources:\nNone"
        
        # Detect conflicts
        policy_ids = [p[0] for p in retrieved]
        conflicts = self.detect_conflicts(policy_ids)
        
        # Try OpenAI first
        result = self.answer_openai(query, retrieved)
        if result:
            answer, cited_ids = result
        else:
            # Fall back to rule-based
            answer, cited_ids = self.answer_rulebased(query, retrieved)
        
        # Add conflicts if detected
        if conflicts:
            answer = answer + "\n\n" + "\n\n".join(conflicts)
        
        # Add citations
        sources_text = "\n".join([f"- {pid}" for pid in sorted(cited_ids)])
        full_answer = f"Answer:\n{answer}\n\nSources:\n{sources_text}"
        
        return full_answer
    
    def run(self) -> None:
        """Interactive CLI loop."""
        print("\n" + "="*80)
        print("PolicyRAG: Benefits Handbook Assistant")
        print("="*80)
        print("Type your question or 'quit' to exit.\n")
        
        while True:
            try:
                query = input("Q: ").strip()
                if query.lower() in ('quit', 'exit', 'q'):
                    print("Goodbye!")
                    break
                
                if not query:
                    continue
                
                print("\n" + answer := self.answer(query))
                print()
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                print()


def main():
    """Main entry point."""
    project_dir = os.path.dirname(os.path.abspath(__file__))
    handbook_path = os.path.join(project_dir, "data", "benefits_policies.md")
    
    try:
        rag = PolicyRAG(handbook_path=handbook_path)
        rag.run()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
