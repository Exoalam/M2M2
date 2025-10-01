"""
Object Matcher for M2M2 System
Handles matching of relocated objects using property similarity
"""

import json
from typing import Dict, List, Optional, Tuple
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()


class ObjectMatcher:
    """
    Matches objects that may have moved locations
    Uses LLM to compare properties and determine similarity
    """

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4o-mini"
        self.similarity_threshold = 0.90  # 90% threshold for matching

    def calculate_similarity(self, obj1_properties: Dict, obj2_properties: Dict) -> float:
        """
        Use LLM to calculate similarity between two objects based on their properties

        Args:
            obj1_properties: Properties of first object
            obj2_properties: Properties of second object

        Returns:
            Similarity score between 0 and 1
        """
        system_prompt = """You are an object similarity analyzer.
Compare two objects based on their properties and determine how similar they are.

Consider:
- Matching property names and values
- Similar colors, brands, materials
- Comparable sizes and dimensions
- Any unique identifiers (like brand names, labels)

Return a JSON object with:
{
    "similarity_score": 0.0 to 1.0,
    "reasoning": "brief explanation of the score",
    "matching_properties": ["list", "of", "matching", "properties"],
    "different_properties": ["list", "of", "different", "properties"]
}

Be strict in your evaluation. Only give high scores (>0.9) if objects are almost certainly the same."""

        user_prompt = f"""Object 1 Properties:
{json.dumps(obj1_properties, indent=2)}

Object 2 Properties:
{json.dumps(obj2_properties, indent=2)}

Calculate the similarity score between these two objects."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.2
            )

            result = json.loads(response.choices[0].message.content)
            similarity_score = result.get("similarity_score", 0.0)

            print(f"\nSimilarity Analysis:")
            print(f"  Score: {similarity_score:.2f}")
            print(f"  Reasoning: {result.get('reasoning')}")
            print(f"  Matching: {result.get('matching_properties')}")
            print(f"  Different: {result.get('different_properties')}")

            return similarity_score

        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0

    def find_matching_object(
        self,
        target_properties: Dict,
        candidate_objects: List[Dict],
        target_class: str
    ) -> Optional[Tuple[str, float]]:
        """
        Find the best matching object from a list of candidates

        Args:
            target_properties: Properties of the object to match
            candidate_objects: List of candidate objects with their UIDs and properties
            target_class: Class of the object being matched

        Returns:
            Tuple of (matching_uid, similarity_score) if match found, None otherwise
        """
        best_match_uid = None
        best_match_score = 0.0

        print(f"\nSearching for matching object...")
        print(f"Target class: {target_class}")
        print(f"Number of candidates: {len(candidate_objects)}")

        for candidate in candidate_objects:
            candidate_uid = candidate.get("uid")
            candidate_properties = candidate.get("properties", {})

            if not candidate_properties:
                continue

            print(f"\nComparing with candidate: {candidate_uid}")
            similarity = self.calculate_similarity(target_properties, candidate_properties)

            if similarity > best_match_score:
                best_match_score = similarity
                best_match_uid = candidate_uid

        if best_match_score >= self.similarity_threshold:
            print(f"\n✓ Match found: {best_match_uid} (score: {best_match_score:.2f})")
            return (best_match_uid, best_match_score)
        else:
            print(f"\n✗ No match found (best score: {best_match_score:.2f}, threshold: {self.similarity_threshold})")
            return None

    def set_similarity_threshold(self, threshold: float):
        """Set custom similarity threshold (0.0 to 1.0)"""
        if 0.0 <= threshold <= 1.0:
            self.similarity_threshold = threshold
            print(f"Similarity threshold set to {threshold:.2f}")
        else:
            print(f"Invalid threshold. Must be between 0.0 and 1.0")
