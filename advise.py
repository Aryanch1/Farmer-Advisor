#!/usr/bin/env python3
"""Farmer Advisor command line.

Usage:
    python advise.py "your farming question in plain words"
    python advise.py season tomato 6

Works fully offline from knowledge.json.
"""

import sys

import advisor


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip())
        return 1
    if argv[1].lower() == "season":
        if len(argv) != 4:
            print("Usage: python advise.py season <crop> <month 1-12>")
            return 1
        print(advisor.format_season(argv[2], argv[3]))
        return 0
    question = " ".join(argv[1:])
    print(advisor.answer_question(question))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
