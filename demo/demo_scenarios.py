"""
Demo Scenarios for M2M2 System
Test various scenarios including object updates, relocations, and relationships
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from interfacing_program import InterfacingProcessor


def demo_1_basic_detection(processor: InterfacingProcessor):
    """Demo 1: Basic object detection"""
    print("\n" + "="*70)
    print("DEMO 1: Basic Object Detection")
    print("="*70)

    scenario = """
    There is a blue Sprite bottle with a white cap sitting on a wooden table.
    The table is located at coordinates (5.0, 3.0, 0.0).
    The bottle is at position (5.2, 3.2, 0.75) on top of the table.
    The bottle appears to be full and unopened.
    """

    processor.process_scenario(scenario, "Kitchen - Initial Scan")
    input("\nPress Enter to continue...")


def demo_2_update_same_location(processor: InterfacingProcessor):
    """Demo 2: Update existing object at same location"""
    print("\n" + "="*70)
    print("DEMO 2: Object Update (Same Location)")
    print("="*70)

    scenario = """
    The Sprite bottle is still on the wooden table at position (5.2, 3.2, 0.75).
    Now the bottle is open and appears to be half empty.
    A person named Alice is sitting next to the table at position (4.5, 3.0, 0.0).
    She just drank from the bottle.
    """

    processor.process_scenario(scenario, "Kitchen - Alice Drinks")
    input("\nPress Enter to continue...")


def demo_3_object_relocation(processor: InterfacingProcessor):
    """Demo 3: Object moved to new location (detected as new initially)"""
    print("\n" + "="*70)
    print("DEMO 3: Object Appears at New Location")
    print("="*70)
    print("The robot explores the bedroom and finds a blue Sprite bottle...")

    scenario = """
    In the bedroom at a nightstand:
    - A blue Sprite bottle with a white cap is on the nightstand at position (15.0, 10.0, 0.6).
    - The bottle is half empty and the label shows 'Sprite'.
    - The cap is screwed on tightly.
    """

    # This will create a NEW entry because we don't know if it's the same bottle yet
    processor.process_scenario(scenario, "Bedroom - New Bottle Found")
    input("\nPress Enter to continue...")


def demo_4_revisit_original_location(processor: InterfacingProcessor):
    """Demo 4: Robot goes back to kitchen and notices bottle is missing"""
    print("\n" + "="*70)
    print("DEMO 4: Revisit Kitchen - Detect Missing Bottle")
    print("="*70)
    print("The robot returns to the kitchen to check on things...")

    kitchen_location = {"x": 5.0, "y": 3.0, "z": 0.0}

    scenario = """
    The wooden table is at position (5.0, 3.0, 0.0).
    The table is now empty. There's nothing on it.
    Alice is no longer in the kitchen.
    """

    # This will detect the missing bottle and search for it
    processor.revisit_location(scenario, kitchen_location, "Kitchen - Revisit")
    input("\nPress Enter to continue...")


def demo_5_multiple_objects(processor: InterfacingProcessor):
    """Demo 5: Multiple objects with relationships"""
    print("\n" + "="*70)
    print("DEMO 5: Living Room - Multiple Objects")
    print("="*70)

    scenario = """
    In the living room:
    - A red coffee mug is on a glass coffee table at position (20.0, 15.0, 0.5).
    - The mug has 'World's Best Dad' written on it and is filled with hot coffee.
    - A smartphone (iPhone) with a blue case is lying next to the mug at position (20.3, 15.0, 0.5).
    - A person named Bob is sitting on a couch at position (19.0, 14.0, 0.4).
    - Bob is reading a newspaper while his coffee cools down.
    - The coffee table is at position (20.0, 15.0, 0.0).
    """

    processor.process_scenario(scenario, "Living Room - Initial Scan")
    input("\nPress Enter to continue...")


def demo_6_complex_relocation(processor: InterfacingProcessor):
    """Demo 6: Coffee mug moved to kitchen"""
    print("\n" + "="*70)
    print("DEMO 6: Mug Found in Kitchen")
    print("="*70)

    scenario = """
    In the kitchen:
    - A red coffee mug with 'World's Best Dad' text is on the kitchen counter at (5.5, 3.5, 0.9).
    - The mug is now empty and has coffee stains inside.
    - The kitchen sink is at position (5.0, 4.0, 0.9).
    """

    # Creates new entry for the mug in kitchen
    processor.process_scenario(scenario, "Kitchen - Mug Found")
    input("\nPress Enter to continue...")


def demo_7_revisit_living_room(processor: InterfacingProcessor):
    """Demo 7: Revisit living room - detect missing mug"""
    print("\n" + "="*70)
    print("DEMO 7: Revisit Living Room - Detect Missing Mug")
    print("="*70)

    living_room_location = {"x": 20.0, "y": 15.0, "z": 0.0}

    scenario = """
    The glass coffee table is at position (20.0, 15.0, 0.0).
    The iPhone with blue case is still on the table at position (20.3, 15.0, 0.5).
    The coffee mug is no longer here.
    Bob is not in the living room anymore.
    """

    # This will detect missing mug and match it with the one in kitchen
    processor.revisit_location(scenario, living_room_location, "Living Room - Revisit")
    input("\nPress Enter to continue...")


def demo_8_office_scene(processor: InterfacingProcessor):
    """Demo 8: Complex office scene"""
    print("\n" + "="*70)
    print("DEMO 8: Office - Complex Scene")
    print("="*70)

    scenario = """
    In the office room:
    - A silver laptop (MacBook Pro) is open on a desk at position (30.0, 20.0, 0.7).
    - A wireless mouse (Logitech MX Master, black color) is to the right of the laptop at (30.5, 20.0, 0.7).
    - The desk is a brown wooden desk at position (30.0, 20.0, 0.0).
    - A person named Carol is sitting at the desk at (30.0, 19.5, 0.45).
    - Carol is typing on the laptop while using the mouse.
    - A green water bottle (Hydro Flask brand) is on the desk at (29.5, 20.0, 0.7).
    - Carol occasionally drinks water from the Hydro Flask while working.
    - There's a desk lamp (LED lamp) positioned at (30.5, 20.5, 0.7), illuminating the workspace.
    """

    processor.process_scenario(scenario, "Office - Carol Working")
    input("\nPress Enter to continue...")


def demo_9_office_cleanup(processor: InterfacingProcessor):
    """Demo 9: Update office state"""
    print("\n" + "="*70)
    print("DEMO 9: Office - End of Work Day")
    print("="*70)

    office_location = {"x": 30.0, "y": 20.0, "z": 0.0}

    scenario = """
    The brown wooden desk is at position (30.0, 20.0, 0.0).
    The MacBook Pro on the desk at position (30.0, 20.0, 0.7) is now closed.
    The Logitech MX Master mouse is still at (30.5, 20.0, 0.7).
    The LED desk lamp at (30.5, 20.5, 0.7) has been turned off.
    The Hydro Flask water bottle is gone from the desk.
    Carol has finished working and left the room.
    """

    processor.revisit_location(scenario, office_location, "Office - End of Day")
    input("\nPress Enter to continue...")


def main():
    """Run all demo scenarios"""
    processor = InterfacingProcessor()

    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║          M2M2 Object Relocation Detection Demo               ║
    ╚══════════════════════════════════════════════════════════════╝

    This demo demonstrates the CORRECT relocation detection flow:

    1. Robot sees objects at Location A (creates entries)
    2. Robot finds similar objects at Location B (creates NEW entries)
    3. Robot REVISITS Location A and notices objects are MISSING
    4. System compares missing objects with new objects of same class
    5. If 90%+ similarity, objects are MERGED (keeps original UID)

    This simulates how a real robot would detect object movement!
    """)

    input("Press Enter to start demo...")

    try:
        # Kitchen scenarios with bottle
        demo_1_basic_detection(processor)
        demo_2_update_same_location(processor)
        demo_3_object_relocation(processor)
        demo_4_revisit_original_location(processor)  # KEY: Detects missing bottle

        # Living room scenarios with mug
        demo_5_multiple_objects(processor)
        demo_6_complex_relocation(processor)
        demo_7_revisit_living_room(processor)  # KEY: Detects missing mug

        # Office scenarios
        demo_8_office_scene(processor)
        demo_9_office_cleanup(processor)  # KEY: Detects missing water bottle

        # Final summary
        print("\n" + "="*70)
        print("FINAL SYSTEM STATE - ALL OBJECTS")
        print("="*70)
        processor.list_all_objects()

        print("\n" + "="*70)
        print("Demo Complete!")
        print("="*70)
        print("""
Key Observations:
- Objects initially at different locations got separate UIDs
- When robot revisited old locations, it detected missing objects
- System matched missing objects with new ones using 90% similarity
- Original UIDs were preserved, duplicate entries were merged
- This accurately simulates real-world object tracking by a robot!
        """)

    finally:
        processor.close()


if __name__ == "__main__":
    main()
