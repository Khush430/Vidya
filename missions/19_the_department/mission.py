# CASE 19: The Department  (this case uses THREE files in this folder)
#
#   mission.py      <- THIS file: the main program that wires everything together
#   cleaning.py     <- STEP 1: write clean() in there
#   stats_tools.py  <- GIVEN to you. Open it and read it. Do not change it.
#
# STEP 2: import what you need at the top of this file.
# STEP 3: write summarise() using ONLY imported functions. Do not copy
#         clean(), mean() or spread() into this file.

# your imports go here


def summarise(raw):
    # Clean the raw values, then return:
    #   {"count": how many clean values,
    #    "mean": their mean rounded to 2 dp,
    #    "spread": their spread}
    # If nothing survives cleaning: {"count": 0, "mean": None, "spread": None}
    pass   # YOUR CODE HERE


# What is the value of __name__ INSIDE stats_tools.py ...
IMPORTED_NAME = None   # ...when another file IMPORTS it?
RUN_NAME = None        # ...when you RUN it directly:  python3 stats_tools.py
