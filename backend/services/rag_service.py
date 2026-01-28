import logging
import numpy as np
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import re

from services.embedding_service import EmbeddingService
from services.indiankanoon_service import IndianKanoonService
from services.gemini_service import GeminiService

logger = logging.getLogger(__name__)

class RAGService:
    """
    Service for RAG (Retrieval-Augmented Generation) pipeline for Q&A.
    """
    
    def __init__(self, mongo_repo, vector_repo):
        self.mongo_repo = mongo_repo
        self.vector_repo = vector_repo
        self.embedding_service = EmbeddingService()
        self.indiankanoon_service = IndianKanoonService()
        self.gemini_service = GeminiService()
        
        # Track processing status for background operations
        self._processing_cases = {}  # {case_id: {"status": "processing", "progress": 0.5}}
        
        logger.info("RAGService initialized")
    
    def chunk_text_by_sentences(self, text: str, target_chunk_size: int = 2000, overlap: int = 300) -> List[Dict]:
        """
        Split text by complete sentences for better semantic coherence.
        OPTIMIZED: Sentence-based chunking + larger chunks (2000 chars) = fewer embeddings + better quality
        
        Args:
            text: Full judgment text
            target_chunk_size: Target number of characters per chunk (default: 2000)
            overlap: Number of characters to overlap between chunks (default: 300)
            
        Returns:
            List of chunk dictionaries
        """
        try:
            # Split into sentences using legal-aware regex
            # Matches sentence boundaries after punctuation followed by space and capital letter
            sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
            
            chunks = []
            current_chunk = []
            current_length = 0
            start_char = 0
            
            for sentence in sentences:
                sentence_length = len(sentence)
                
                # If adding this sentence exceeds target, save current chunk
                if current_length + sentence_length > target_chunk_size and current_chunk:
                    chunk_text = ' '.join(current_chunk)
                    chunks.append({
                        "chunk_id": f"chunk_{len(chunks)}",
                        "chunk_text": chunk_text,
                        "chunk_index": len(chunks),
                        "start_char": start_char,
                        "end_char": start_char + len(chunk_text),
                        "sentence_count": len(current_chunk),
                        "word_count": len(chunk_text.split())
                    })
                    
                    # Create overlap by keeping last few sentences
                    overlap_sentences = []
                    overlap_length = 0
                    for sent in reversed(current_chunk):
                        if overlap_length + len(sent) < overlap:
                            overlap_sentences.insert(0, sent)
                            overlap_length += len(sent)
                        else:
                            break
                    
                    start_char = start_char + len(chunk_text) - overlap_length
                    current_chunk = overlap_sentences
                    current_length = overlap_length
                
                current_chunk.append(sentence)
                current_length += sentence_length
            
            # Add final chunk
            if current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    "chunk_id": f"chunk_{len(chunks)}",
                    "chunk_text": chunk_text,
                    "chunk_index": len(chunks),
                    "start_char": start_char,
                    "end_char": start_char + len(chunk_text),
                    "sentence_count": len(current_chunk),
                    "word_count": len(chunk_text.split())
                })
            
            logger.info(f"Created {len(chunks)} sentence-based chunks from text of length {len(text)}")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking text by sentences: {e}")
            # Fallback to simple paragraph-based chunking
            return self.chunk_text_simple(text, target_chunk_size, overlap)
    
    def chunk_text_simple(self, text: str, chunk_size: int = 2000, overlap: int = 300) -> List[Dict]:
        """
        Fallback simple chunking method (paragraph-based).
        """
        try:
            paragraphs = text.split('\n\n')
            chunks = []
            current_chunk = ""
            start_pos = 0
            chunk_index = 0
            
            for paragraph in paragraphs:
                if len(current_chunk) + len(paragraph) < chunk_size:
                    current_chunk += paragraph + "\n\n"
                else:
                    if current_chunk.strip():
                        chunk_text = current_chunk.strip()
                        chunks.append({
                            "chunk_id": f"chunk_{chunk_index}",
                            "chunk_text": chunk_text,
                            "chunk_index": chunk_index,
                            "start_char": start_pos,
                            "end_char": start_pos + len(chunk_text),
                            "word_count": len(chunk_text.split())
                        })
                        chunk_index += 1
                    
                    if len(current_chunk) > overlap:
                        overlap_text = current_chunk[-overlap:]
                    else:
                        overlap_text = current_chunk
                    
                    current_chunk = overlap_text + paragraph + "\n\n"
                    start_pos = start_pos + len(current_chunk) - overlap - len(paragraph) - 2
            
            if current_chunk.strip():
                chunk_text = current_chunk.strip()
                chunks.append({
                    "chunk_id": f"chunk_{chunk_index}",
                    "chunk_text": chunk_text,
                    "chunk_index": chunk_index,
                    "start_char": start_pos,
                    "end_char": start_pos + len(chunk_text),
                    "word_count": len(chunk_text.split())
                })
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error in simple chunking: {e}")
            raise
    
    def prepare_judgment_for_qa(self, case_id: str) -> Dict:
        """
        Prepare a judgment for Q&A by fetching, chunking, embedding, and caching.
        OPTIMIZED: Batch embedding + sentence-based chunking for 5-10x speed improvement
        
        Args:
            case_id: Case identifier
            
        Returns:
            Status dictionary
        """
        try:
            # Mark as processing
            self._processing_cases[case_id] = {"status": "processing", "progress": 0.0}
            
            # Check if already cached
            if self.indiankanoon_service.is_judgment_cached(case_id, self.mongo_repo):
                cached_data = self.indiankanoon_service.get_cached_judgment(case_id, self.mongo_repo)
                logger.info(f"Judgment already cached for case {case_id}")
                # Remove from processing
                self._processing_cases.pop(case_id, None)
                return {
                    "status": "ready",
                    "message": "Judgment already prepared and ready for questions",
                    "chunks_count": len(cached_data.get("chunks", [])),
                    "docid": cached_data.get("docid"),
                    "title": cached_data.get("title", "Unknown")
                }
            
            # Fetch case metadata from MongoDB
            self._processing_cases[case_id]["progress"] = 0.1
            case = self.mongo_repo.get_case_by_id(case_id)
            if not case:
                self._processing_cases.pop(case_id, None)
                raise Exception(f"Case not found: {case_id}")
            
            indian_kanoon_url = case.get('indian_kanoon_url')
            if not indian_kanoon_url:
                self._processing_cases.pop(case_id, None)
                raise Exception(f"No Indian Kanoon URL found for case {case_id}")
            
            # Extract document ID
            docid = self.indiankanoon_service.extract_docid_from_url(indian_kanoon_url)
            
            # Fetch full judgment
            self._processing_cases[case_id]["progress"] = 0.2
            logger.info(f"Fetching full judgment for case {case_id}, docid {docid}")
            judgment_data = self.indiankanoon_service.fetch_full_judgment(docid)
            full_judgment_text = judgment_data['full_text']
            self._processing_cases[case_id]["progress"] = 0.4
            
            # Chunk the text using optimized sentence-based chunking
            self._processing_cases[case_id]["progress"] = 0.5
            logger.info(f"Chunking judgment text ({len(full_judgment_text)} characters)")
            chunks = self.chunk_text_by_sentences(full_judgment_text, target_chunk_size=2000, overlap=300)
            self._processing_cases[case_id]["progress"] = 0.6
            
            # Generate embeddings for ALL chunks in ONE batch (OPTIMIZED: 5-10x faster)
            self._processing_cases[case_id]["progress"] = 0.7
            logger.info(f"Generating embeddings for {len(chunks)} chunks in batch mode")
            
            # Extract all chunk texts
            all_chunk_texts = [chunk['chunk_text'] for chunk in chunks]
            
            # Generate ALL embeddings at once (much faster than batching)
            import time
            start_time = time.time()
            all_embeddings = self.embedding_service.encode_batch(all_chunk_texts)
            elapsed = time.time() - start_time
            self._processing_cases[case_id]["progress"] = 0.85
            logger.info(f"✓ Generated {len(all_embeddings)} embeddings in {elapsed:.2f}s ({len(all_embeddings)/elapsed:.1f} embeddings/sec)")
            
            # Add embeddings to chunks
            for i, embedding in enumerate(all_embeddings):
                chunks[i]['embedding'] = embedding.tolist()
            self._processing_cases[case_id]["progress"] = 0.9
            
            # Store in cache (MongoDB)
            logger.info(f"Caching judgment data for case {case_id}")
            cached_doc = {
                "case_id": case_id,
                "docid": docid,
                "title": judgment_data['title'],
                "full_judgment_text": full_judgment_text,
                "chunks": chunks,
                "fetched_at": datetime.utcnow(),
                "expires_at": datetime.utcnow() + timedelta(hours=24)
            }
            
            # Create TTL index on expires_at if not exists
            try:
                self.mongo_repo.db['cached_judgments'].create_index(
                    "expires_at", 
                    expireAfterSeconds=0
                )
            except Exception:
                pass  # Index might already exist
            
            # Insert or update
            self.mongo_repo.db['cached_judgments'].replace_one(
                {'case_id': case_id},
                cached_doc,
                upsert=True
            )
            
            # Mark as complete
            self._processing_cases[case_id]["progress"] = 1.0
            self._processing_cases.pop(case_id, None)
            
            logger.info(f"Successfully prepared judgment for case {case_id}")
            
            return {
                "status": "ready",
                "message": "Judgment prepared for Q&A",
                "chunks_count": len(chunks),
                "docid": docid,
                "title": judgment_data['title']
            }
            
        except Exception as e:
            # Clean up processing status on error
            self._processing_cases.pop(case_id, None)
            logger.error(f"Error preparing judgment for case {case_id}: {e}")
            raise
    
    def ask_question(self, case_id: str, question: str, chat_history: Optional[List] = None) -> Dict:
        """
        Answer a question about a judgment using RAG.
        
        Args:
            case_id: Case identifier
            question: User's question
            chat_history: Optional list of previous messages
            
        Returns:
            Answer dictionary
        """
        try:
            # Verify judgment is cached
            cached_judgment = self.indiankanoon_service.get_cached_judgment(case_id, self.mongo_repo)
            if not cached_judgment:
                raise Exception("Judgment not prepared. Please initialize chat first.")
            
            chunks = cached_judgment.get('chunks', [])
            if not chunks:
                raise Exception("No chunks found for this judgment")
            
            # Encode question
            logger.info(f"Encoding question: {question[:100]}...")
            question_embedding = self.embedding_service.encode_query(question)
            
            # Find relevant chunks using cosine similarity
            logger.info("Finding relevant chunks...")
            chunk_scores = []
            for chunk in chunks:
                chunk_embedding = np.array(chunk['embedding'])
                # Cosine similarity
                similarity = np.dot(question_embedding, chunk_embedding)
                chunk_scores.append({
                    'chunk': chunk,
                    'similarity': float(similarity)
                })
            
            # Sort by similarity (descending)
            chunk_scores.sort(key=lambda x: x['similarity'], reverse=True)
            
            # Get top 5 chunks
            top_k = 5
            relevant_chunks = chunk_scores[:top_k]
            
            # Check if we have sufficient context
            has_sufficient_context = relevant_chunks[0]['similarity'] > 0.5 if relevant_chunks else False
            
            logger.info(f"Top chunk similarity: {relevant_chunks[0]['similarity']:.3f}")
            
            # Construct RAG prompt
            prompt = self._construct_rag_prompt(
                question=question,
                relevant_chunks=relevant_chunks,
                chat_history=chat_history,
                case_title=cached_judgment.get('title', 'Unknown')
            )
            
            # Generate answer using Gemini
            logger.info("Generating answer with Gemini...")
            answer = self.gemini_service.generate_answer(prompt)
            
            # Format response
            references = []
            for item in relevant_chunks:
                chunk = item['chunk']
                references.append({
                    "chunk_id": chunk['chunk_id'],
                    "chunk_text": chunk['chunk_text'][:300] + "..." if len(chunk['chunk_text']) > 300 else chunk['chunk_text'],
                    "similarity_score": item['similarity'],
                    "chunk_index": chunk['chunk_index']
                })
            
            return {
                "answer": answer,
                "references": references,
                "question": question,
                "timestamp": datetime.utcnow(),
                "has_sufficient_context": has_sufficient_context
            }
            
        except Exception as e:
            logger.error(f"Error answering question: {e}")
            raise
    
    def _construct_rag_prompt(self, question: str, relevant_chunks: List[Dict], 
                             chat_history: Optional[List] = None, case_title: str = "") -> str:
        """
        Construct the RAG prompt for Gemini.
        """
        prompt = f"""You are a legal research assistant analyzing a Supreme Court of India judgment.

Case Title: {case_title}

Context from the judgment:

"""
        
        # Add relevant chunks
        for i, item in enumerate(relevant_chunks, 1):
            chunk = item['chunk']
            similarity = item['similarity']
            prompt += f"[Chunk {i} - Similarity: {similarity:.2f}]\n"
            prompt += f"{chunk['chunk_text']}\n\n"
        
        # Add chat history if provided
        if chat_history and len(chat_history) > 0:
            prompt += "\nPrevious conversation:\n\n"
            # Include last 3 exchanges (6 messages)
            recent_history = chat_history[-6:] if len(chat_history) > 6 else chat_history
            for msg in recent_history:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                if role == 'user':
                    prompt += f"User: {content}\n"
                else:
                    prompt += f"Assistant: {content}\n"
            prompt += "\n"
        
        # Add instructions and question
        prompt += f"""Based on the above context from the judgment, please answer the following question:

Question: {question}

Instructions:
- Provide a clear, accurate answer based ONLY on the information in the context provided
- If the context doesn't contain enough information to answer the question, clearly state so
- Include relevant quotes from the judgment when appropriate (use quotation marks)
- Be concise but comprehensive
- Use legal terminology appropriately
- Do not make assumptions or add information not present in the context

Answer:"""
        
        return prompt
    
    def is_processing(self, case_id: str) -> bool:
        """
        Check if a case is currently being processed.
        
        Args:
            case_id: Case identifier
            
        Returns:
            True if processing, False otherwise
        """
        return case_id in self._processing_cases
    
    def get_progress(self, case_id: str) -> Optional[float]:
        """
        Get processing progress for a case.
        
        Args:
            case_id: Case identifier
            
        Returns:
            Progress value between 0 and 1, or None if not processing
        """
        if case_id in self._processing_cases:
            return self._processing_cases[case_id].get("progress", 0)
        return None
    
    def clear_cache(self, case_id: str) -> bool:
        """
        Manually clear cached judgment data.
        
        Args:
            case_id: Case identifier
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = self.mongo_repo.db['cached_judgments'].delete_one({'case_id': case_id})
            logger.info(f"Cleared cache for case {case_id}")
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False
