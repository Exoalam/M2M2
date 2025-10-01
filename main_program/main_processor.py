"""
Main Program for M2M2 System
Processes object descriptions using LLM to extract properties and relationships
"""

import os
import json
from typing import Dict, List, Optional, Any
from openai import OpenAI
from dotenv import load_dotenv
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import DatabaseManager

load_dotenv()


class MainProcessor:
    """
    Main program that processes object descriptions using LLM
    Extracts properties and relationships, updates database
    """

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        self.db = DatabaseManager()
        self.model = "gpt-4o-mini"  # Using gpt-4o-mini (similar to what you mentioned as gpt5-nano)

    def extract_properties_and_relations(self, description: str, uid: str, obj_class: str) -> Dict[str, Any]:
        """
        Use LLM to extract properties and relationships from object description

        Args:
            description: Natural language description of the object
            uid: Unique identifier of the object
            obj_class: Class/category of the object

        Returns:
            Dictionary with 'properties' and 'relations' keys
        """
        system_prompt = """You are an object property and relationship analyzer.
Your task is to extract specific properties and relationships from object descriptions.

Extract:
1. Properties: Physical attributes like color, brand, size, material, condition, etc.
2. Relations: Interactions with other objects (reference their UIDs if mentioned)

Return a JSON object with this structure:
{
    "properties": {
        "color": "value",
        "brand": "value",
        "size": "value",
        ...
    },
    "relations": [
        {
            "target_uid": "uid_of_related_object",
            "relationship_type": "picked_by/used_by/placed_on/contains/etc",
            "description": "brief description of the relationship"
        }
    ]
}

If no relations are mentioned, return an empty array for relations.
Be specific and extract as many relevant properties as possible."""

        user_prompt = f"""Object Class: {obj_class}
Object UID: {uid}
Description: {description}

Extract all properties and relationships from this description."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.3
            )

            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            print(f"Error extracting properties and relations: {e}")
            return {"properties": {}, "relations": []}

    def process_object_update(self, uid: str, obj_class: str, description: str) -> bool:
        """
        Process an object update from the interfacing program

        Args:
            uid: Unique identifier
            obj_class: Object class
            description: Natural language description

        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if object already exists in dynamic database
            existing = self.db.get_dynamic_object(uid)

            # Extract properties and relations using LLM
            extracted = self.extract_properties_and_relations(description, uid, obj_class)
            properties = extracted.get("properties", {})
            relations = extracted.get("relations", [])

            # Convert relations to list of UIDs
            relation_uids = [rel.get("target_uid") for rel in relations if rel.get("target_uid")]

            if existing:
                # Append to existing object
                print(f"Updating existing object: {uid}")
                self.db.append_properties(uid, properties)
                if relation_uids:
                    self.db.append_relations(uid, relation_uids)
            else:
                # Create new entry
                print(f"Creating new object: {uid}")
                self.db.insert_dynamic_object(uid, properties, relation_uids)

            # Print extracted information
            print(f"\nExtracted Properties: {json.dumps(properties, indent=2)}")
            if relations:
                print(f"Extracted Relations: {json.dumps(relations, indent=2)}")

            return True

        except Exception as e:
            print(f"Error processing object update: {e}")
            return False

    def get_object_full_info(self, uid: str) -> Optional[Dict[str, Any]]:
        """Get complete information about an object (static + dynamic)"""
        static = self.db.get_static_object(uid)
        dynamic = self.db.get_dynamic_object(uid)

        if not static and not dynamic:
            return None

        return {
            "static": static,
            "dynamic": dynamic
        }

    def print_object_info(self, uid: str):
        """Print complete information about an object"""
        info = self.get_object_full_info(uid)
        if not info:
            print(f"Object {uid} not found")
            return

        print(f"\n{'='*50}")
        print(f"Object UID: {uid}")
        print(f"{'='*50}")

        if info.get("static"):
            static = info["static"]
            print(f"\n[Static Properties]")
            print(f"  Class: {static.get('class')}")
            print(f"  Location: {static.get('location')}")

        if info.get("dynamic"):
            dynamic = info["dynamic"]
            print(f"\n[Dynamic Properties]")
            properties = dynamic.get("properties", {})
            for key, value in properties.items():
                print(f"  {key}: {value}")

            relations = dynamic.get("relations", [])
            if relations:
                print(f"\n[Relations]")
                for rel_uid in relations:
                    print(f"  -> {rel_uid}")

        print(f"{'='*50}\n")

    def list_all_objects(self):
        """List all objects in the system"""
        static_objects = self.db.get_all_static_objects()

        print(f"\n{'='*50}")
        print(f"All Objects in System: {len(static_objects)} objects")
        print(f"{'='*50}\n")

        for obj in static_objects:
            uid = obj.get("uid")
            self.print_object_info(uid)

    def close(self):
        """Close database connection"""
        self.db.close()


def main():
    """Test the main processor"""
    processor = MainProcessor()

    # Example usage
    test_uid = "bottle_001"
    test_class = "Bottle"
    test_description = """I see a bottle at location. It looks like a blue bottle with a white cap.
    'Sprite' is written on the side of the bottle. Human A (UID: human_a_001) is picking up the bottle
    and drinking water from it."""

    print("Processing test object...")
    processor.process_object_update(test_uid, test_class, test_description)

    print("\n\nRetrieving object information...")
    processor.print_object_info(test_uid)

    processor.close()


if __name__ == "__main__":
    main()
