import sys
import subprocess

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python main.py <choice>")
        print("Choices:\n1: Execute play_human.py\n2: Execute play_ai.py")
        sys.exit(1)

    choice = sys.argv[1]

    if choice == "1":
        subprocess.run(["python", "play_human.py"])
    elif choice == "2":
        subprocess.run(["python", "play_ai.py"])
    else:
        print("Invalid choice. Please enter 1 or 2.")
        sys.exit(1)