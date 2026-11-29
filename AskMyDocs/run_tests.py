from .questions import QUESTIONS
from .pipeline import search

def run_test():
    passed = 0
    for item in QUESTIONS:
        chunks = search(item['question'])
        if any(c['file'] == item['file'] for c in chunks):
            passed += 1
            print(f"PASSED: {item['question']}")
        else:
            print(f"FAIL: {item['question']} -> {chunks[0]['file']}")
    print(f"SCORE: {passed}/{len(QUESTIONS)}")


if __name__ == "__main__":
    run_test()