import logging
import re
from typing import List, Dict, Optional, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)


class ConstitutionService:
    """Service for Constitution-related operations"""
    
    def __init__(self, mongo_repo):
        self.mongo_repo = mongo_repo
    
    def _extract_article_number_for_sorting(self, article_number: str) -> int:
        """
        Extract numeric part from article number for natural sorting.
        Examples: 'Article 21' -> 21, 'Article 21A' -> 21
        """
        match = re.search(r'(\d+)', article_number)
        if match:
            return int(match.group(1))
        return 0
    
    def _truncate_text(self, text: str, max_length: int = 200) -> str:
        """Truncate text to specified length"""
        if len(text) <= max_length:
            return text
        return text[:max_length].rsplit(' ', 1)[0] + '...'
    
    def get_all_parts(self) -> List[Dict]:
        """
        Get a structured list of all Parts in the Constitution.
        
        Returns:
            List of Parts with article counts and ranges
        """
        try:
            # Get all constitution articles from MongoDB
            articles = list(self.mongo_repo.db.constitution.find({}, {"_id": 0}))
            
            if not articles:
                logger.warning("No constitution articles found in database")
                return []
            
            # Group articles by Part
            parts_dict = defaultdict(list)
            for article in articles:
                part_num = article.get('part_number', '').strip()
                if part_num:  # Only include articles with Part numbers
                    parts_dict[part_num].append(article)
            
            # Build Parts summary
            parts_list = []
            for part_num in sorted(parts_dict.keys(), key=lambda x: self._extract_part_number(x)):
                articles_in_part = parts_dict[part_num]
                
                # Get Part title from first article
                part_title = articles_in_part[0].get('part_title', 'Unknown')
                
                # Get article range
                article_numbers = []
                for art in articles_in_part:
                    art_num = art.get('article_number', '')
                    # Extract just the number for range display
                    match = re.search(r'(\d+[A-Z]*)', art_num)
                    if match:
                        article_numbers.append(match.group(1))
                
                if article_numbers:
                    # Sort naturally
                    article_numbers.sort(key=lambda x: (int(re.search(r'\d+', x).group()), x))
                    if len(article_numbers) == 1:
                        article_range = f"Article {article_numbers[0]}"
                    else:
                        article_range = f"Articles {article_numbers[0]}-{article_numbers[-1]}"
                else:
                    article_range = "N/A"
                
                parts_list.append({
                    'part_number': part_num,
                    'part_title': part_title,
                    'articles_count': len(articles_in_part),
                    'article_range': article_range
                })
            
            logger.info(f"Retrieved {len(parts_list)} Parts from Constitution")
            return parts_list
            
        except Exception as e:
            logger.error(f"Error getting all Parts: {e}")
            return []
    
    def _extract_part_number(self, part_str: str) -> int:
        """Extract numeric part from Part string for sorting (e.g., 'Part III' -> 3)"""
        roman_to_int = {
            'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5,
            'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
            'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15,
            'XVI': 16, 'XVII': 17, 'XVIII': 18, 'XIX': 19, 'XX': 20,
            'XXI': 21, 'XXII': 22
        }
        
        # Try to extract Roman numeral
        match = re.search(r'Part\s+([IVX]+)', part_str, re.IGNORECASE)
        if match:
            roman = match.group(1).upper()
            return roman_to_int.get(roman, 999)
        
        # Try to extract regular number
        match = re.search(r'Part\s+(\d+)', part_str, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return 999  # Unknown parts go to end
    
    def get_articles_by_part(self, part_number: str) -> Tuple[List[Dict], str]:
        """
        Get all Articles belonging to a specific Part.
        
        Args:
            part_number: Part number (e.g., "Part III")
            
        Returns:
            Tuple of (list of articles, part_title)
        """
        try:
            # Query MongoDB for articles in this Part
            query = {"part_number": part_number}
            articles = list(self.mongo_repo.db.constitution.find(query, {"_id": 0}))
            
            if not articles:
                logger.warning(f"No articles found for {part_number}")
                return [], "Unknown Part"
            
            # Get Part title
            part_title = articles[0].get('part_title', 'Unknown Part')
            
            # Sort articles naturally by number
            articles.sort(key=lambda x: self._extract_article_number_for_sorting(x.get('article_number', '')))
            
            # Format articles for response
            formatted_articles = []
            for article in articles:
                article_text = article.get('article_text', '')
                formatted_articles.append({
                    'article_id': article.get('article_id', ''),
                    'article_number': article.get('article_number', ''),
                    'article_title': article.get('article_title', ''),
                    'article_snippet': self._truncate_text(article_text, 200),
                    'part_number': article.get('part_number', '')
                })
            
            logger.info(f"Retrieved {len(formatted_articles)} articles for {part_number}")
            return formatted_articles, part_title
            
        except Exception as e:
            logger.error(f"Error getting articles for {part_number}: {e}")
            return [], "Unknown Part"
    
    def get_article_by_number(self, article_number: str) -> Optional[Dict]:
        """
        Get complete details of a specific Article.
        
        Args:
            article_number: Article number (e.g., "Article 21")
            
        Returns:
            Complete article details with navigation info
        """
        try:
            # Get the article from MongoDB
            article = self.mongo_repo.db.constitution.find_one(
                {"article_number": article_number},
                {"_id": 0}
            )
            
            if not article:
                logger.warning(f"Article not found: {article_number}")
                return None
            
            # Count cases citing this article
            cases_count = self.mongo_repo.count_cases({"articles_mentioned": article_number})
            
            # Get previous and next articles for navigation
            prev_article, next_article = self._get_adjacent_articles(article_number)
            
            # Build response
            result = {
                'article_id': article.get('article_id', ''),
                'article_number': article.get('article_number', ''),
                'article_title': article.get('article_title', ''),
                'article_text': article.get('article_text', ''),
                'part_number': article.get('part_number', ''),
                'part_title': article.get('part_title', ''),
                'cases_count': cases_count,
                'prev_article': prev_article,
                'next_article': next_article
            }
            
            logger.info(f"Retrieved article: {article_number} (cited in {cases_count} cases)")
            return result
            
        except Exception as e:
            logger.error(f"Error getting article {article_number}: {e}")
            return None
    
    def _get_adjacent_articles(self, article_number: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Get previous and next article numbers for navigation.
        
        Args:
            article_number: Current article number
            
        Returns:
            Tuple of (prev_article, next_article)
        """
        try:
            # Get all articles sorted
            all_articles = list(self.mongo_repo.db.constitution.find(
                {},
                {"article_number": 1, "_id": 0}
            ))
            
            # Sort naturally
            all_articles.sort(key=lambda x: self._extract_article_number_for_sorting(x.get('article_number', '')))
            
            # Find current article index
            article_numbers = [a['article_number'] for a in all_articles]
            
            try:
                current_index = article_numbers.index(article_number)
            except ValueError:
                return None, None
            
            # Get previous and next
            prev_article = article_numbers[current_index - 1] if current_index > 0 else None
            next_article = article_numbers[current_index + 1] if current_index < len(article_numbers) - 1 else None
            
            return prev_article, next_article
            
        except Exception as e:
            logger.error(f"Error getting adjacent articles: {e}")
            return None, None
    
    def get_preamble(self) -> Optional[Dict]:
        """
        Get the Preamble text.
        
        Returns:
            Preamble data formatted as ArticleDetail
        """
        try:
            preamble = self.mongo_repo.db.constitution.find_one(
                {"article_number": "Preamble"},
                {"_id": 0}
            )
            
            if not preamble:
                logger.warning("Preamble not found in database")
                return None
            
            # Format as ArticleDetail
            result = {
                'article_id': preamble.get('article_id', 'PREAMBLE'),
                'article_number': 'Preamble',
                'article_title': preamble.get('article_title', 'Preamble of the Constitution of India'),
                'article_text': preamble.get('article_text', ''),
                'part_number': '',
                'part_title': '',
                'cases_count': 0,
                'prev_article': None,
                'next_article': 'Article 1'  # Preamble comes before all articles
            }
            
            logger.info("Retrieved Preamble")
            return result
            
        except Exception as e:
            logger.error(f"Error getting Preamble: {e}")
            return None
    
    def get_schedules(self) -> List[Dict]:
        """
        Get all Schedules.
        
        Returns:
            List of schedules
        """
        try:
            # Query for documents where article_number starts with "Schedule"
            schedules = list(self.mongo_repo.db.constitution.find(
                {"article_number": {"$regex": "^Schedule", "$options": "i"}},
                {"_id": 0}
            ))
            
            # Sort by schedule number
            schedules.sort(key=lambda x: self._extract_schedule_number(x.get('article_number', '')))
            
            # Format schedules
            formatted_schedules = []
            for schedule in schedules:
                formatted_schedules.append({
                    'article_id': schedule.get('article_id', ''),
                    'article_number': schedule.get('article_number', ''),
                    'article_title': schedule.get('article_title', ''),
                    'article_text': schedule.get('article_text', ''),
                    'part_number': '',
                    'part_title': '',
                    'cases_count': 0,
                    'prev_article': None,
                    'next_article': None
                })
            
            logger.info(f"Retrieved {len(formatted_schedules)} Schedules")
            return formatted_schedules
            
        except Exception as e:
            logger.error(f"Error getting schedules: {e}")
            return []
    
    def _extract_schedule_number(self, schedule_str: str) -> int:
        """Extract schedule number for sorting"""
        match = re.search(r'Schedule\s+([IVX]+|\d+)', schedule_str, re.IGNORECASE)
        if match:
            num_str = match.group(1)
            # Try Roman numeral first
            roman_to_int = {
                'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5,
                'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
                'XI': 11, 'XII': 12
            }
            if num_str.upper() in roman_to_int:
                return roman_to_int[num_str.upper()]
            # Try regular number
            try:
                return int(num_str)
            except:
                pass
        return 999
    
    def search_constitution(self, query: str, part_filter: Optional[str] = None) -> List[Dict]:
        """
        Search within Constitution text.
        
        Args:
            query: Search string
            part_filter: Optional Part number to limit search
            
        Returns:
            List of matching articles with snippets
        """
        try:
            # Build search query
            search_query = {"$text": {"$search": query}}
            
            if part_filter:
                search_query["part_number"] = part_filter
            
            # Execute search
            results = list(self.mongo_repo.db.constitution.find(
                search_query,
                {
                    "_id": 0,
                    "article_number": 1,
                    "article_title": 1,
                    "article_text": 1,
                    "part_number": 1,
                    "score": {"$meta": "textScore"}
                }
            ).sort([("score", {"$meta": "textScore"})]).limit(20))
            
            # Format results with snippets
            formatted_results = []
            for result in results:
                article_text = result.get('article_text', '')
                
                # Create snippet with query highlighting
                snippet = self._create_snippet_with_highlight(article_text, query)
                
                formatted_results.append({
                    'article_number': result.get('article_number', ''),
                    'article_title': result.get('article_title', ''),
                    'snippet': snippet,
                    'part_number': result.get('part_number', ''),
                    'score': result.get('score', 0.0)
                })
            
            logger.info(f"Found {len(formatted_results)} results for query: {query}")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching constitution: {e}")
            return []
    
    def _create_snippet_with_highlight(self, text: str, query: str, snippet_length: int = 200) -> str:
        """
        Create a snippet from text with query terms highlighted.
        
        Args:
            text: Full text
            query: Search query
            snippet_length: Length of snippet
            
        Returns:
            Snippet with highlighted terms
        """
        try:
            # Find first occurrence of query terms
            query_words = query.lower().split()
            text_lower = text.lower()
            
            # Find earliest position of any query word
            min_pos = len(text)
            for word in query_words:
                pos = text_lower.find(word)
                if pos != -1 and pos < min_pos:
                    min_pos = pos
            
            # If query not found, return beginning
            if min_pos == len(text):
                return self._truncate_text(text, snippet_length)
            
            # Get context around match
            start = max(0, min_pos - 50)
            end = min(len(text), min_pos + snippet_length - 50)
            
            snippet = text[start:end]
            
            # Add ellipsis
            if start > 0:
                snippet = '...' + snippet
            if end < len(text):
                snippet = snippet + '...'
            
            return snippet
            
        except Exception as e:
            logger.error(f"Error creating snippet: {e}")
            return self._truncate_text(text, snippet_length)
    
    def get_constitution_statistics(self) -> Dict:
        """
        Get overview statistics about the Constitution.
        
        Returns:
            Statistics dictionary
        """
        try:
            # Count total articles (excluding Preamble and Schedules)
            total_articles = self.mongo_repo.db.constitution.count_documents({
                "article_number": {
                    "$regex": "^Article",
                    "$options": "i"
                }
            })
            
            # Count total Parts
            parts = self.mongo_repo.db.constitution.distinct("part_number")
            total_parts = len([p for p in parts if p.strip()])  # Exclude empty strings
            
            # Count total Schedules
            total_schedules = self.mongo_repo.db.constitution.count_documents({
                "article_number": {
                    "$regex": "^Schedule",
                    "$options": "i"
                }
            })
            
            # Get most cited articles
            most_cited = self.mongo_repo.get_unique_articles_with_counts()[:10]
            
            most_cited_articles = [
                {
                    'article': item['article'],
                    'cases_count': item['case_count']
                }
                for item in most_cited
            ]
            
            result = {
                'total_articles': total_articles,
                'total_parts': total_parts,
                'total_schedules': total_schedules,
                'most_cited_articles': most_cited_articles
            }
            
            logger.info(f"Constitution statistics: {total_articles} articles, {total_parts} Parts, {total_schedules} Schedules")
            return result
            
        except Exception as e:
            logger.error(f"Error getting constitution statistics: {e}")
            return {
                'total_articles': 0,
                'total_parts': 0,
                'total_schedules': 0,
                'most_cited_articles': []
            }
