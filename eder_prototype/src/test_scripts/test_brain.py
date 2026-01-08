# src/test_scripts/test_brain.py
import sys
from pathlib import Path

# Ensure the `src` package folder is on sys.path so we can import modules directly
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rag_engine import EderBrain


def run_test():
	print("Initializing Brain...")
	brain = EderBrain()

	question = "What does Michel like to eat?"
	print(f"Asking: {question}")

	answer = brain.query(question)
	print("------------------------------------------------")
	print(f"Answer: {answer}")
	print("------------------------------------------------")


if __name__ == "__main__":
	run_test()
