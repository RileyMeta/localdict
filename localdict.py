# -*- coding: utf-8 -*-
"""
localdict
==============

A localized command line dictionary

A local command line dictionary for quick look ups of words.

Author: Riley Ava
Created: 07/07/2026
Last Modified: 07/07/2026
Version: 1.0.0
License: MPL 2.0
Repository: https://github.com/RileyMeta/localdict

Requirements:
    - Python 3.10 (or newer)

Usage:
    localdict [option] FILE...

Copyright (c) 2026 Riley Ava
"""
from autocorrect import Speller
from dotenv import load_dotenv
from pathlib import Path
import requests
import sys, os
import json

class LocalDict:
    def __init__(self, word: str):
        self.word: str = word
        self.cache_dir: str = "/var/cache/localdict/"
        self.json_file = Path(f"{self.cache_dir}/{self.word}.json")

        load_dotenv()
        self.api_key: str = os.getenv("API_KEY")
        self.url = f"https://dictionaryapi.com/api/v3/references/collegiate/json/{self.word}?key={self.api_key}"

        # Check if the file is already cached
        if self.definition_exists():
            self.json_data = self.parse_local_json()[0] if isinstance(self.parse_local_json(), list) else self.parse_local_json()
        else:
            self.json_data = self.pull_from_api()[0] if isinstance(self.pull_from_api(), list) else self.pull_from_api()
            self.save_to_file()

        self.print_definition()

    def definition_exists(self) -> bool:
        json_file = Path(f"{self.cache_dir}/{self.word}.json")

        if json_file.is_file():
            return True
        else:
            return False

    def save_to_file(self):
        with open(self.json_file, 'w') as jfile:
            json.dump(self.json_data, jfile)

    def pull_from_api(self):
        response = requests.get(self.url)
        data = response.json()
        return data

    def parse_local_json(self):
        with open(self.json_file, mode="r", encoding="utf-8") as f:
            data = json.load(f)
            return data

    def print_definition(self):
        word = self.json_data.get("meta", "Word is unknown.").get("id", "00000")
        pronunciation = self.json_data.get("hwi", None).get("prs", None)[0].get("mw", None)
        definition = self.json_data.get("shortdef", None)
        function = self.json_data.get("fl", None)

        print(f"{"\033[1m"}{word}{"\033[0m"}", end="")
        print(f" - {"\033[4m"}{"\033[2m"}{pronunciation}{"\033[0m"}", end="")
        print(f" - {"\033[2m"}{"\033[3m"}{function}{"\033[0m"}")
        print("Definition(s): ")

        for idx, word_def in enumerate(definition, 1):
            print(f"{"\033[2m"}({idx}){"\033[0m"}  {word_def}")

        alt_types: list = self.json_data.get("ins", None)
        if alt_types is not None:
            print()
            for types in alt_types:
                alt_word = types["if"]
                alt_word.replace("*", "")
                print(f"{"\033[2m"}{alt_word}{"\033[0m"}")

        uros: list = self.json_data.get("uros", None)
        if uros is not None:
            print()
            for variation in uros:
                ure: str = variation.get("ure")
                ure = ure.replace("*", "")
                fl: str = variation.get("fl")
                spaces: int = len("adjective") - len(fl)
                print(f"{"\033[2m"}{fl}{f"{" " * spaces}"}: {ure}{"\033[0m"}")

################################################################################
# CLI Arg Stuff
################################################################################
def usage():
    print("Usage: localdict [option] WORD...")

def help_info():
    usage()
    print("""Print the definition and simple information of a word

      --help     display this help and exit
      --version  output version information and exit

Report bugs to: <https://github.com/RileyMeta/localdict/pulls>""")

def version_info():
    print("""localdict (Local Dictionary) 0.0.1
Copyright (C) 2026 Riley Ava.
License GPLv3+: GNU GPL version 3 or later <https://gnu.org/licenses/gpl.html>.
This is free software: you are free to change and redistribute it.
There is NO WARRANTY, to the extent permitted by law.

Written by Riley Ava.""")

def input_candidates(candidates):
    limit: dict = {"1", "2", "3", "4", ""}
    top_four: list = candidates[-4:]
    top_four.reverse()
    candidate_str: list = []

    for idx, candidate in enumerate(reversed(top_four)):
        word: str = candidate[1]
        candidate_str.append(f"{"\033[2m"}({idx + 1}) {"\033[4m"}{word}{"\033[0m"}")

    print(f"Did you mean: ", end="")
    print(" ".join(candidate_str))

    response: str = input("[Enter] to search as-is, or: ")
    if response not in limit:
        raise ValueError(f"'{response}' is unknown.\n\tInput can only be an integer or empty string")

    if response in limit and response:
        return top_four[int(response) - 1][1]

    return response

if __name__ == "__main__":
    autocorrect: bool = False
    args: list = sys.argv[1:]
    candidates: list = []

    spell = Speller()

    for arg in args:
        if arg.startswith("-") or arg.startswith("--"):
            match arg:
                case "--help":
                    help_info()
                    sys.exit(0)
                case "-V" | "--version":
                    version_info()
                    sys.exit(0)
                case _:
                    print(f"'{arg}' is unknown.")
                    usage()
                    sys.exit(1)
        else:
            candidates = spell.get_candidates(arg)

    if not candidates:
        print(f"There was no word provided.")
        sys.exit(1)

    word: str = ""
    if len(candidates) > 1:
        candidates.sort()

        selection = input_candidates(candidates)
        if not selection:
            word = arg

    else:
        # Only 1 candidate, first is weight
        word = candidates[0][1]

    LD = LocalDict(word=word)
