"""
Interfacing Program for M2M2 System
Handles manual scenario input, processes object detection data
Manages static database and communicates with main program
"""

import os
import sys
import json
import uuid
from typing import Dict, List, Optional, Any
from openai import OpenAI
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import DatabaseManager
from main_program import MainProcessor
from .object_matcher import ObjectMatcher

load_dotenv()


class InterfacingProcessor:
    """
    Interfacing program that processes scenarios and manages static database
    For demo: manually input scenarios
    For production: would receive data from YOLO, image processing, Vision LLM
    """

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        self.db = DatabaseManager()
        self.main_processor = MainProcessor()
        self.matcher = ObjectMatcher()
        self.model = "gpt-4o-mini"

    def parse_scenario(self, scenario_text: str) -> List[Dict[str, Any]]:
        """
        Parse a natural language scenario into structured object data

        Args:
            scenario_text: Natural language description of the scene

        Returns:
            List of detected objects with location, class, and description
        """
        system_prompt = """You are an object detection and scene understanding system.
Parse the given scenario and extract information about all objects mentioned.

For each object, extract:
1. Object class/category (e.g., bottle, person, table, chair)
2. Location (x, y, z coordinates if mentioned, or estimate relative positions)
3. Detailed description including visual properties and interactions

Return a JSON array of objects:
[
    {
        "class": "object_class",
        "location": {"x": 0.0, "y": 0.0, "z": 0.0},
        "description": "detailed description including visual properties and interactions with other objects"
    }
]

If exact coordinates aren't given, estimate reasonable positions based on the scene description.
Include all objects mentioned, even humans or other entities."""

        user_prompt = f"""Scenario: {scenario_text}

Parse this scenario and extract all objects with their details."""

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
            objects = result.get("objects", [])

            print(f"\n{'='*60}")
            print(f"Parsed {len(objects)} objects from scenario")
            print(f"{'='*60}")

            return objects

        except Exception as e:
            print(f"Error parsing scenario: {e}")
            return []

    def generate_uid(self, obj_class: str) -> str:
        """Generate a unique identifier for an object"""
        short_uuid = str(uuid.uuid4())[:8]
        return f"{obj_class.lower()}_{short_uuid}"

    def process_scenario(self, scenario_text: str, scenario_name: str = "", location_to_scan: Optional[Dict[str, float]] = None):
        """
        Process a complete scenario

        Args:
            scenario_text: Natural language description of the scene
            scenario_name: Optional name for the scenario
            location_to_scan: Specific location being scanned/revisited (for detecting missing objects)
        """
        print(f"\n{'#'*60}")
        print(f"# Processing Scenario: {scenario_name if scenario_name else 'Unnamed'}")
        print(f"{'#'*60}\n")

        # If a specific location is being scanned, check for missing objects first
        if location_to_scan:
            self._check_missing_objects_at_location(location_to_scan)

        # Parse scenario into structured object data
        detected_objects = self.parse_scenario(scenario_text)

        if not detected_objects:
            print("No objects detected in scenario")
            return

        # Process each detected object
        for obj_data in detected_objects:
            obj_class = obj_data.get("class", "Unknown")
            location = obj_data.get("location", {"x": 0, "y": 0, "z": 0})
            description = obj_data.get("description", "")

            print(f"\n--- Processing {obj_class} ---")

            # Check if object already exists at this location
            existing_at_location = self.db.get_objects_at_location(location, tolerance=0.5)

            if existing_at_location:
                # Object exists at location, update it
                existing_obj = existing_at_location[0]
                uid = existing_obj["uid"]
                print(f"Found existing object at location: {uid}")

                # Update main program with new description
                self.main_processor.process_object_update(uid, obj_class, description)

            else:
                # No object found at this location - create new entry
                # (It might be relocated object, but we don't know yet)
                uid = self.generate_uid(obj_class)
                print(f"New object detected: {uid}")

                # Add to static database
                self.db.insert_static_object(uid, location, obj_class)

                # Send to main program for processing
                self.main_processor.process_object_update(uid, obj_class, description)

        print(f"\n{'='*60}")
        print(f"Scenario processing complete")
        print(f"{'='*60}\n")

    def _check_missing_objects_at_location(self, location: Dict[str, float]):
        """
        Check which objects were previously at this location but are now missing
        This triggers relocation detection

        Args:
            location: The location being rescanned
        """
        print(f"\n[Scanning location: {location}]")

        # Get all objects in the database
        all_static = self.db.get_all_static_objects()

        # Find objects that were at this location
        objects_at_location = [
            obj for obj in all_static
            if self._is_same_location(obj["location"], location, tolerance=0.5)
        ]

        if not objects_at_location:
            print("No objects were previously recorded at this location")
            return

        print(f"Found {len(objects_at_location)} object(s) previously at this location")

        # These objects are expected but we'll see if they're still there
        # when processing the scenario. This is just for logging.
        for obj in objects_at_location:
            print(f"  - {obj['uid']} ({obj['class']})")

    def revisit_location(self, scenario_text: str, location: Dict[str, float], scenario_name: str = ""):
        """
        Revisit a specific location and detect missing objects

        Args:
            scenario_text: What the robot sees at this location
            location: The location being revisited
            scenario_name: Optional name for the scenario
        """
        print(f"\n{'#'*60}")
        print(f"# Revisiting Location: {scenario_name if scenario_name else 'Unnamed'}")
        print(f"# Location: {location}")
        print(f"{'#'*60}\n")

        # Get objects that were at this location
        objects_previously_at_location = self.db.get_objects_at_location(location, tolerance=0.5)
        previous_uids = {obj["uid"] for obj in objects_previously_at_location}

        print(f"Previously at location: {len(previous_uids)} objects")
        for uid in previous_uids:
            obj = self.db.get_static_object(uid)
            print(f"  - {uid} ({obj['class']})")

        # Parse what we see now
        detected_objects = self.parse_scenario(scenario_text)
        currently_detected_uids = set()

        # Process currently visible objects
        for obj_data in detected_objects:
            obj_class = obj_data.get("class", "Unknown")
            obj_location = obj_data.get("location", {"x": 0, "y": 0, "z": 0})
            description = obj_data.get("description", "")

            # Check if this is an existing object at this location
            existing_at_location = self.db.get_objects_at_location(obj_location, tolerance=0.5)

            if existing_at_location:
                existing_obj = existing_at_location[0]
                uid = existing_obj["uid"]
                currently_detected_uids.add(uid)
                print(f"\n✓ Still present: {uid} ({obj_class})")
                self.main_processor.process_object_update(uid, obj_class, description)
            else:
                # New object at this location
                uid = self.generate_uid(obj_class)
                currently_detected_uids.add(uid)
                print(f"\n+ New object: {uid} ({obj_class})")
                self.db.insert_static_object(uid, obj_location, obj_class)
                self.main_processor.process_object_update(uid, obj_class, description)

        # Find missing objects
        missing_uids = previous_uids - currently_detected_uids

        if missing_uids:
            print(f"\n{'!'*60}")
            print(f"! MISSING OBJECTS DETECTED: {len(missing_uids)} object(s)")
            print(f"{'!'*60}\n")

            for missing_uid in missing_uids:
                self._handle_missing_object(missing_uid)
        else:
            print(f"\n✓ All previously detected objects are still present")

        print(f"\n{'='*60}")
        print(f"Revisit complete")
        print(f"{'='*60}\n")

    def _handle_missing_object(self, missing_uid: str):
        """
        Handle an object that has gone missing from its location
        Search for potential matches (relocated objects)

        Args:
            missing_uid: UID of the missing object
        """
        missing_obj = self.db.get_static_object(missing_uid)
        if not missing_obj:
            return

        obj_class = missing_obj["class"]
        old_location = missing_obj["location"]

        print(f"\n--- Searching for missing object: {missing_uid} ({obj_class}) ---")
        print(f"    Last known location: {old_location}")

        # Get dynamic properties of missing object
        missing_dynamic = self.db.get_dynamic_object(missing_uid)
        if not missing_dynamic or not missing_dynamic.get("properties"):
            print(f"    No properties recorded, cannot search for relocation")
            return

        missing_properties = missing_dynamic["properties"]
        print(f"    Properties: {missing_properties}")

        # Get all objects of same class at different locations
        same_class_objects = self.db.get_objects_by_class(obj_class)
        candidates = [
            obj for obj in same_class_objects
            if obj["uid"] != missing_uid and
            not self._is_same_location(obj["location"], old_location, tolerance=0.5)
        ]

        if not candidates:
            print(f"    No candidate objects found for matching")
            return

        print(f"    Found {len(candidates)} candidate(s) at different locations")

        # Get properties for candidates
        candidates_with_properties = []
        for candidate in candidates:
            uid = candidate["uid"]
            dynamic = self.db.get_dynamic_object(uid)
            if dynamic and dynamic.get("properties"):
                candidates_with_properties.append({
                    "uid": uid,
                    "location": candidate["location"],
                    "properties": dynamic["properties"]
                })

        if not candidates_with_properties:
            print(f"    No candidates have properties for comparison")
            return

        # Find best match
        match_result = self.matcher.find_matching_object(
            missing_properties,
            candidates_with_properties,
            obj_class
        )

        if match_result:
            matched_uid, score = match_result
            matched_candidate = next(c for c in candidates_with_properties if c["uid"] == matched_uid)
            new_location = matched_candidate["location"]

            print(f"\n    ✓ RELOCATION DETECTED!")
            print(f"      {missing_uid} -> {matched_uid}")
            print(f"      Similarity: {score:.2%}")
            print(f"      New location: {new_location}")

            # Merge the objects
            self._merge_relocated_objects(missing_uid, matched_uid, new_location)
        else:
            print(f"    ✗ No matching object found (object may have been removed)")

    def _merge_relocated_objects(self, old_uid: str, new_uid: str, new_location: Dict[str, float]):
        """
        Merge two objects that are determined to be the same object

        Args:
            old_uid: Original UID (missing from old location)
            new_uid: New UID (found at new location)
            new_location: Current location
        """
        # We keep the old_uid and delete new_uid
        print(f"\n    Merging {new_uid} into {old_uid}...")

        # Get both dynamic objects
        old_dynamic = self.db.get_dynamic_object(old_uid)
        new_dynamic = self.db.get_dynamic_object(new_uid)

        # Merge properties
        merged_properties = {**old_dynamic.get("properties", {}), **new_dynamic.get("properties", {})}

        # Merge relations
        merged_relations = list(set(
            old_dynamic.get("relations", []) + new_dynamic.get("relations", [])
        ))

        # Update old object with merged data
        self.db.insert_dynamic_object(old_uid, merged_properties, merged_relations)

        # Update location
        self.db.update_object_location(old_uid, new_location)

        # Delete the new object
        self.db.delete_static_object(new_uid)
        self.db.dynamic_collection.delete_one({"uid": new_uid})

        print(f"    ✓ Merge complete: {old_uid} now at {new_location}")
        print(f"    ✓ Deleted duplicate entry: {new_uid}")

    def _is_same_location(
        self,
        loc1: Dict[str, float],
        loc2: Dict[str, float],
        tolerance: float = 0.1
    ) -> bool:
        """Check if two locations are approximately the same"""
        return (
            abs(loc1["x"] - loc2["x"]) <= tolerance and
            abs(loc1["y"] - loc2["y"]) <= tolerance and
            abs(loc1["z"] - loc2["z"]) <= tolerance
        )


    def list_all_objects(self):
        """List all objects in the system"""
        self.main_processor.list_all_objects()

    def close(self):
        """Close all connections"""
        self.db.close()
        self.main_processor.close()


def main():
    """Test the interfacing processor with demo scenarios"""
    processor = InterfacingProcessor()

    # Demo Scenario 1
    scenario1 = """
    There is a blue Sprite bottle with a white cap on the kitchen table at coordinates (2.5, 1.0, 0.8).
    A person named John (human A) is standing next to the table at (2.0, 0.5, 0.0).
    John picks up the bottle and drinks from it.
    """

    processor.process_scenario(scenario1, "Scenario 1: Kitchen Scene")

    # Demo Scenario 2 - Same location update
    scenario2 = """
    The blue Sprite bottle is still on the kitchen table at (2.5, 1.0, 0.8).
    Now it's half empty. The cap is lying next to the bottle.
    """

    processor.process_scenario(scenario2, "Scenario 2: Kitchen Scene Update")

    # List all objects
    processor.list_all_objects()

    processor.close()


if __name__ == "__main__":
    main()
