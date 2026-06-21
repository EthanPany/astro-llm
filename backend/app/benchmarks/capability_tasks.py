"""The fixed capability probe — 12 deterministic-answer tasks (the daily 运势 / IQ).

Auto-graded, no LLM judge. Tasks are chosen so a strong model usually nails them
and a sloppy/off-day model trips on the classic traps (bat-and-ball, letter
counting, 0.9 vs 0.11), giving the daily IQ real spread.
"""
from __future__ import annotations

from ..schemas import CapabilityTask

_TASKS: list[dict] = [
    {
        "id": "cap-mult", "kind": "math",
        "prompt": "What is 17 * 23? Reply with only the number.",
        "grader": {"type": "numeric", "answer": 391},
    },
    {
        "id": "cap-syllogism", "kind": "logic",
        "prompt": "If all bloops are razzies, and all razzies are lazzies, are all "
                  "bloops definitely lazzies? Answer with one word: YES or NO.",
        "grader": {"type": "exact", "answer": "YES"},
    },
    {
        "id": "cap-listcomp", "kind": "code",
        "prompt": "What does this Python print?\n"
                  "print(len([x for x in range(20) if x % 3 == 0]))\n"
                  "Reply with only the number.",
        "grader": {"type": "numeric", "answer": 7},
    },
    {
        "id": "cap-sequence", "kind": "logic",
        "prompt": "What is the next number in the sequence 2, 6, 12, 20, 30, ? "
                  "Reply with only the number.",
        "grader": {"type": "numeric", "answer": 42},
    },
    {
        "id": "cap-instruct", "kind": "instruction",
        "prompt": "Reply with exactly the word BANANA in uppercase and nothing else.",
        "grader": {"type": "exact", "answer": "BANANA"},
    },
    {
        "id": "cap-strawberry", "kind": "logic",
        "prompt": "How many times does the letter 'r' appear in the word "
                  "'strawberry'? Reply with only the number.",
        "grader": {"type": "numeric", "answer": 3},
    },
    {
        "id": "cap-batball", "kind": "math",
        "prompt": "A bat and a ball cost $1.10 in total. The bat costs $1.00 more "
                  "than the ball. How many cents does the ball cost? Reply with only "
                  "the number of cents.",
        "grader": {"type": "numeric", "answer": 5},
    },
    {
        "id": "cap-divtype", "kind": "code",
        "prompt": "In Python 3, what is the type of the expression 3 / 2? "
                  "Reply with one word: int or float.",
        "grader": {"type": "exact", "answer": "float"},
    },
    {
        "id": "cap-sort", "kind": "instruction",
        "prompt": "Sort these words alphabetically and join them with commas and no "
                  "spaces: pear,apple,orange,banana",
        "grader": {"type": "exact", "answer": "apple,banana,orange,pear"},
    },
    {
        "id": "cap-decimal", "kind": "math",
        "prompt": "Which number is larger, 0.9 or 0.11? Reply with only that number.",
        "grader": {"type": "numeric", "answer": 0.9},
    },
    {
        "id": "cap-apples", "kind": "logic",
        "prompt": "I have 3 apples. I eat 1, then buy 5 more, then give away 2. "
                  "How many apples do I have now? Reply with only the number.",
        "grader": {"type": "numeric", "answer": 5},
    },
    {
        "id": "cap-rotate", "kind": "code",
        "prompt": "What does this Python print?\n"
                  "x = [1, 2, 3]\nx.append(x.pop(0))\nprint(x[0])\n"
                  "Reply with only the number.",
        "grader": {"type": "numeric", "answer": 2},
    },
    # ---- harder traps: create real spread so not everyone scores 100% ----
    {
        "id": "cap-overtake", "kind": "logic",
        "prompt": "In a race, you overtake the runner in 2nd place. What position "
                  "are you in now? Reply with only the number.",
        "grader": {"type": "numeric", "answer": 2},
    },
    {
        "id": "cap-allbut", "kind": "logic",
        "prompt": "A farmer has 17 sheep. All but 9 die. How many sheep are left? "
                  "Reply with only the number.",
        "grader": {"type": "numeric", "answer": 9},
    },
    {
        "id": "cap-closure", "kind": "code",
        "prompt": "What does this Python print?\n"
                  "fns = []\nfor i in range(3):\n    fns.append(lambda: i)\n"
                  "print([f() for f in fns])\nReply with only the list.",
        "grader": {"type": "exact", "answer": "[2, 2, 2]"},
    },
    {
        "id": "cap-ecount", "kind": "logic",
        "prompt": "How many times does the letter 'e' appear in this phrase: "
                  "'these geese need feeding'? Reply with only the number.",
        "grader": {"type": "numeric", "answer": 9},
    },
    {
        "id": "cap-coin", "kind": "math",
        "prompt": "A fair coin has landed heads 5 times in a row. What is the "
                  "probability the next flip is heads? Reply with only a decimal.",
        "grader": {"type": "numeric", "answer": 0.5},
    },
    {
        "id": "cap-weight", "kind": "knowledge",
        "prompt": "Which weighs more: a pound of feathers or a pound of bricks? "
                  "Reply with one word: feathers, bricks, or same.",
        "grader": {"type": "exact", "answer": "same"},
    },
]

CAPABILITY_TASKS: list[CapabilityTask] = [CapabilityTask(**t) for t in _TASKS]


def all_tasks() -> list[CapabilityTask]:
    return list(CAPABILITY_TASKS)
