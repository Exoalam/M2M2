"""
Database Manager for M2M2 System
Handles MongoDB connections and operations for both static and dynamic properties
"""

from pymongo import MongoClient
from typing import Dict, List, Optional, Any
import os
from dotenv import load_dotenv

load_dotenv()


class DatabaseManager:
    """Manages MongoDB connections and operations"""

    def __init__(self):
        self.mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.db_name = os.getenv("DATABASE_NAME", "m2m2_db")
        self.client = MongoClient(self.mongo_uri)
        self.db = self.client[self.db_name]

        # Collections
        self.static_collection = self.db["static_properties"]  # Location, Class, UID
        self.dynamic_collection = self.db["dynamic_properties"]  # UID, Properties, Relations

        # Create indexes
        self._create_indexes()

    def _create_indexes(self):
        """Create indexes for faster queries"""
        self.static_collection.create_index("uid", unique=True)
        self.dynamic_collection.create_index("uid", unique=True)
        self.static_collection.create_index("class")

    # ========== Static Properties (Interfacing Program) ==========

    def insert_static_object(self, uid: str, location: Dict[str, float], obj_class: str) -> bool:
        """Insert or update static properties of an object"""
        try:
            self.static_collection.update_one(
                {"uid": uid},
                {"$set": {
                    "location": location,
                    "class": obj_class,
                    "uid": uid
                }},
                upsert=True
            )
            return True
        except Exception as e:
            print(f"Error inserting static object: {e}")
            return False

    def get_static_object(self, uid: str) -> Optional[Dict]:
        """Get static properties by UID"""
        return self.static_collection.find_one({"uid": uid}, {"_id": 0})

    def get_objects_by_class(self, obj_class: str) -> List[Dict]:
        """Get all objects of a specific class"""
        return list(self.static_collection.find({"class": obj_class}, {"_id": 0}))

    def get_objects_at_location(self, location: Dict[str, float], tolerance: float = 0.1) -> List[Dict]:
        """Get objects at approximately the same location"""
        x, y, z = location["x"], location["y"], location["z"]
        results = []

        for obj in self.static_collection.find({}, {"_id": 0}):
            obj_loc = obj["location"]
            if (abs(obj_loc["x"] - x) <= tolerance and
                abs(obj_loc["y"] - y) <= tolerance and
                abs(obj_loc["z"] - z) <= tolerance):
                results.append(obj)

        return results

    def update_object_location(self, uid: str, new_location: Dict[str, float]) -> bool:
        """Update location of an existing object"""
        try:
            result = self.static_collection.update_one(
                {"uid": uid},
                {"$set": {"location": new_location}}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating location: {e}")
            return False

    def delete_static_object(self, uid: str) -> bool:
        """Delete static object entry"""
        try:
            result = self.static_collection.delete_one({"uid": uid})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting static object: {e}")
            return False

    # ========== Dynamic Properties (Main Program) ==========

    def insert_dynamic_object(self, uid: str, properties: Dict[str, Any], relations: List[str]) -> bool:
        """Insert or update dynamic properties of an object"""
        try:
            self.dynamic_collection.update_one(
                {"uid": uid},
                {"$set": {
                    "uid": uid,
                    "properties": properties,
                    "relations": relations
                }},
                upsert=True
            )
            return True
        except Exception as e:
            print(f"Error inserting dynamic object: {e}")
            return False

    def get_dynamic_object(self, uid: str) -> Optional[Dict]:
        """Get dynamic properties by UID"""
        return self.dynamic_collection.find_one({"uid": uid}, {"_id": 0})

    def append_properties(self, uid: str, new_properties: Dict[str, Any]) -> bool:
        """Append/update properties for existing object"""
        try:
            existing = self.get_dynamic_object(uid)
            if existing:
                merged_properties = {**existing.get("properties", {}), **new_properties}
                result = self.dynamic_collection.update_one(
                    {"uid": uid},
                    {"$set": {"properties": merged_properties}}
                )
                return result.modified_count > 0
            else:
                return self.insert_dynamic_object(uid, new_properties, [])
        except Exception as e:
            print(f"Error appending properties: {e}")
            return False

    def append_relations(self, uid: str, new_relations: List[str]) -> bool:
        """Append new relations to existing object"""
        try:
            result = self.dynamic_collection.update_one(
                {"uid": uid},
                {"$addToSet": {"relations": {"$each": new_relations}}}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error appending relations: {e}")
            return False

    def merge_objects(self, old_uid: str, new_uid: str, keep_uid: str, new_location: Dict[str, float]) -> bool:
        """Merge two objects (same object found at different location)"""
        try:
            # Get both dynamic objects
            old_dynamic = self.get_dynamic_object(old_uid)
            new_dynamic = self.get_dynamic_object(new_uid)

            if not old_dynamic or not new_dynamic:
                print("One or both objects not found for merging")
                return False

            # Merge properties
            merged_properties = {**old_dynamic.get("properties", {}), **new_dynamic.get("properties", {})}

            # Merge relations (unique)
            merged_relations = list(set(old_dynamic.get("relations", []) + new_dynamic.get("relations", [])))

            # Update the object we're keeping
            self.dynamic_collection.update_one(
                {"uid": keep_uid},
                {"$set": {
                    "properties": merged_properties,
                    "relations": merged_relations
                }}
            )

            # Update static location
            self.update_object_location(keep_uid, new_location)

            # Delete the other object
            uid_to_delete = new_uid if keep_uid == old_uid else old_uid
            self.delete_static_object(uid_to_delete)
            self.dynamic_collection.delete_one({"uid": uid_to_delete})

            return True
        except Exception as e:
            print(f"Error merging objects: {e}")
            return False

    def get_all_dynamic_objects(self) -> List[Dict]:
        """Get all dynamic objects"""
        return list(self.dynamic_collection.find({}, {"_id": 0}))

    def get_all_static_objects(self) -> List[Dict]:
        """Get all static objects"""
        return list(self.static_collection.find({}, {"_id": 0}))

    def close(self):
        """Close database connection"""
        self.client.close()
