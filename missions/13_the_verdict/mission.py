# CASE 13: The Verdict
# A suspect looks like:
#   {"checked": True, "armed": False, "motive": 8, "alibi": False,
#    "near_scene": True, "has_key": False}


def all_checked(suspects):
    # True if EVERY suspect has "checked" True.
    pass   # YOUR CODE HERE


def anyone_armed(suspects):
    # True if AT LEAST ONE suspect has "armed" True.
    pass   # YOUR CODE HERE


def prime_suspect(s):
    # True if: motive is 7 or more, AND no alibi, AND (near_scene OR has_key).
    pass   # YOUR CODE HERE


def drop_missing(values):
    # Remove None and empty text "". KEEP 0 and False: they are real values.
    # [0, None, "", "rao", False]  ->  [0, "rao", False]
    pass   # YOUR CODE HERE
