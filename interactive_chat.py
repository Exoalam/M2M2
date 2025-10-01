"""
Interactive Chat Interface for M2M2 System
Allows manual scenario input and object updates through conversation
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from interfacing_program import InterfacingProcessor


class InteractiveChat:
    """Interactive chat interface for M2M2 system"""

    def __init__(self):
        self.processor = InterfacingProcessor()
        self.scenario_count = 0

    def display_welcome(self):
        """Display welcome message"""
        print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║          M2M2 Interactive Object Tracking System             ║
    ╚══════════════════════════════════════════════════════════════╝

    Welcome! You can interact with the M2M2 system through natural language.

    COMMANDS:
    - Describe scenarios naturally (e.g., "I see a blue bottle on the table")
    - 'revisit <x> <y> <z>' - Revisit a specific location
    - 'list' - Show all tracked objects
    - 'show <uid>' - Show details of a specific object
    - 'help' - Show this help message
    - 'exit' - Exit the program

    EXAMPLES:
    > I see a red coffee mug on the desk at position 5.0, 3.0, 0.8
    > The coffee mug is now empty and has coffee stains
    > revisit 5.0 3.0 0.0
    > list

    Just describe what you see, and the system will track it!
        """)

    def process_command(self, user_input: str) -> bool:
        """
        Process user command

        Args:
            user_input: User's input text

        Returns:
            False if user wants to exit, True otherwise
        """
        user_input = user_input.strip()

        if not user_input:
            return True

        # Handle special commands
        if user_input.lower() in ['exit', 'quit', 'q']:
            print("\nGoodbye! Closing M2M2 system...")
            return False

        elif user_input.lower() == 'help':
            self.display_welcome()
            return True

        elif user_input.lower() == 'list':
            self.processor.list_all_objects()
            return True

        elif user_input.lower().startswith('show '):
            uid = user_input[5:].strip()
            self.processor.main_processor.print_object_info(uid)
            return True

        elif user_input.lower().startswith('revisit '):
            # Parse location
            parts = user_input[8:].strip().split()
            if len(parts) >= 3:
                try:
                    x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                    location = {"x": x, "y": y, "z": z}

                    print(f"\nWhat do you see at location {location}?")
                    description = input("> ")

                    if description.strip():
                        self.processor.revisit_location(
                            description,
                            location,
                            f"Revisit #{self.scenario_count + 1}"
                        )
                        self.scenario_count += 1
                except ValueError:
                    print("Invalid coordinates. Use: revisit <x> <y> <z>")
            else:
                print("Usage: revisit <x> <y> <z>")
            return True

        else:
            # Treat as scenario description
            self.scenario_count += 1
            print(f"\n[Processing your input as Scenario #{self.scenario_count}]")

            self.processor.process_scenario(
                user_input,
                f"User Input #{self.scenario_count}"
            )

            # Show what was saved
            print("\n" + "─" * 60)
            print("📊 DATABASE UPDATE SUMMARY")
            print("─" * 60)

            # Get latest objects
            all_objects = self.processor.db.get_all_static_objects()

            print(f"\nTotal objects tracked: {len(all_objects)}")
            print("\nRecently processed objects:")

            # Show last few objects (most recent)
            recent_objects = sorted(
                all_objects,
                key=lambda x: x.get('uid', ''),
                reverse=True
            )[:3]

            for obj in recent_objects:
                uid = obj['uid']
                obj_class = obj['class']
                location = obj['location']

                static_info = self.processor.db.get_static_object(uid)
                dynamic_info = self.processor.db.get_dynamic_object(uid)

                print(f"\n  UID: {uid}")
                print(f"  Class: {obj_class}")
                print(f"  Location: {location}")

                if dynamic_info:
                    properties = dynamic_info.get('properties', {})
                    relations = dynamic_info.get('relations', [])

                    if properties:
                        print(f"  Properties:")
                        for key, value in properties.items():
                            print(f"    - {key}: {value}")

                    if relations:
                        print(f"  Relations: {relations}")

            print("\n" + "─" * 60)

            return True

    def run(self):
        """Run the interactive chat loop"""
        self.display_welcome()

        try:
            while True:
                print("\n" + "="*60)
                user_input = input("You> ").strip()

                if not self.process_command(user_input):
                    break

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
        finally:
            self.processor.close()
            print("System closed.")


def main():
    """Main entry point"""
    chat = InteractiveChat()
    chat.run()


if __name__ == "__main__":
    main()
