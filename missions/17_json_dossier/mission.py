# CASE 17: The JSON Dossier
# A case looks like:
#   {"id": "C-1042",
#    "location": {"city": "Leeds", "zip": "LS1"},
#    "people": [{"name": "rao", "role": "suspect"}, {"name": "mia", "role": "witness"}],
#    "solved": False}

import json


def save(path, data):
    # Write `data` to the file as JSON, indented with indent=2.
    pass   # YOUR CODE HERE


def load(path):
    # Read the JSON file back and return it as Python data.
    pass   # YOUR CODE HERE


def suspects_in(case):
    # Names of everyone in case["people"] whose role is "suspect".
    pass   # YOUR CODE HERE


def deep_get(data, keys, default=None):
    # Walk into nested data one key at a time.
    #   deep_get(case, ["location", "city"])      -> "Leeds"
    #   deep_get(case, ["people", 0, "name"])     -> "rao"
    #   deep_get(case, ["location", "country"])   -> None (the default)
    # If ANY step is impossible, return default. A real value of False or 0
    # is NOT missing.
    pass   # YOUR CODE HERE
