META = {
    "title": "Rows, Columns and Axes",
    "chapter": 8,
    "kind": "case",
    "needs": ["numpy"],
    "concepts": ["2D array", "shape", "axis", "broadcasting", "reshape", "argmax"],
    "story": (
        "The weekly report is a grid: one row per district, one column per week, "
        "incidents in every cell. The Superintendent wants totals per district, totals "
        "per week, the busiest week, and each district compared with its OWN average. "
        "Every one of those is a single line, once you know which way the axes run."
    ),
    "predict": {
        "code": "import numpy as np\ngrid = np.array([[1, 2, 3],\n                 [4, 5, 6]])\nprint(grid.sum(axis=0))",
        "answer": "[5 7 9]",
        "explain": (
            "axis=0 collapses the ROWS: it adds DOWN each column, giving 1+4, 2+5, 3+6. "
            "axis=1 would add ACROSS each row instead, giving [6 15]. The axis you name "
            "is the one that disappears."
        ),
    },
    "hints": [
        "grid.shape is already a tuple (rows, columns). Totals per district add ACROSS each "
        "row: grid.sum(axis=1). Totals per week add DOWN each column: grid.sum(axis=0). "
        "The busiest week NUMBER is the argmax of the weekly totals, plus 1.",
        "centred: grid - grid.mean(axis=1, keepdims=True). keepdims keeps the row means as "
        "a column of shape (rows, 1), so they broadcast across every week. to_grid: "
        "np.asarray(flat).reshape(-1, weeks): the -1 means 'work out the rows for me'.",
    ],
    "variants": [
        {"id": "matmul", "label": "Compute both totals with matrix multiplication (@) and a vector of ones",
         "require": ["@"], "bonus": 15,
         "hint": "grid @ np.ones(columns) adds across each row; np.ones(rows) @ grid adds down "
                 "each column. A dot product with ones IS a sum: this is the linear algebra "
                 "underneath every ML model.",
         "example": '''
import numpy as np


def shape_of(grid):
    return grid.shape


def per_district(grid):
    return grid @ np.ones(grid.shape[1])


def per_week(grid):
    return np.ones(grid.shape[0]) @ grid


def busiest_week(grid):
    return int(per_week(grid).argmax()) + 1


def centred(grid):
    return grid - grid.mean(axis=1, keepdims=True)


def to_grid(flat, weeks):
    return np.asarray(flat).reshape(-1, weeks)
'''},
        {"id": "newaxis", "label": "Broadcast the row means with [:, None] instead of keepdims",
         "require_re": [r"\[\s*:\s*,\s*(None|np\.newaxis)\s*\]"], "forbid": ["keepdims"], "bonus": 10,
         "hint": "grid.mean(axis=1)[:, None] turns a flat (rows,) array into a (rows, 1) column. "
                 "Same shape as keepdims=True gives you, made by hand.",
         "example": '''
import numpy as np


def shape_of(grid):
    return grid.shape


def per_district(grid):
    return grid.sum(axis=1)


def per_week(grid):
    return grid.sum(axis=0)


def busiest_week(grid):
    return int(per_week(grid).argmax()) + 1


def centred(grid):
    return grid - grid.mean(axis=1)[:, None]


def to_grid(flat, weeks):
    return np.asarray(flat).reshape(-1, weeks)
'''},
    ],
    "review": [
        {"q": "In a 2D array, what do axis=0 and axis=1 mean?",
         "a": "axis=0 runs down the rows (a result per COLUMN); axis=1 runs across the columns (a result per ROW). The axis you name is the one that collapses."},
        {"q": "What is broadcasting?",
         "a": "NumPy stretching a smaller array to match a bigger one in an operation, for example subtracting a (rows, 1) column of means from a (rows, weeks) grid."},
        {"q": "What does reshape(-1, 4) do?",
         "a": "Rearranges the values into 4 columns and works out the number of rows itself. It fails if the count is not divisible by 4."},
        {"q": "What does argmax return?",
         "a": "The POSITION (index) of the largest value, not the value itself."},
    ],
}

LESSON = """
LESSON 34 - Rows, columns and axes
==================================

A 2D array is a grid, just like a spreadsheet:

                 week1 week2 week3 week4
    grid = [[ 3,    5,    2,    8],      north
            [ 7,    1,    4,    6],      south
            [ 2,    2,    9,    3]]      east

    grid.shape     ->  (3, 4)      3 rows, 4 columns
    grid[1, 2]     ->  4           row 1 (south), column 2 (week 3)
    grid[0]        ->  the whole north row
    grid[:, 3]     ->  the whole week-4 column   (":" means "every row")

Axes: which way do you add?
---------------------------
    grid.sum(axis=1)   ->  [18 18 16]      ACROSS each row: one total per district
    grid.sum(axis=0)   ->  [12  8 15 17]   DOWN each column: one total per week

The trick that makes it stick: THE AXIS YOU NAME IS THE ONE THAT DISAPPEARS.
The shape is (3, 4). Summing over axis=1 removes the 4 and leaves 3 numbers.
Summing over axis=0 removes the 3 and leaves 4.

Every summary takes an axis: mean, max, min, std, argmax.

argmax: WHERE is the biggest?
-----------------------------
    weekly = grid.sum(axis=0)     ->  [12  8 15 17]
    weekly.argmax()               ->  3       the POSITION, counting from 0
    weekly.argmax() + 1           ->  4       the human "week 4"

Off-by-one again. Positions are for code; numbers starting at 1 are for people.

Broadcasting: lining up different shapes
----------------------------------------
To compare each district with its OWN average, subtract each row's mean from
that row:

    row_means = grid.mean(axis=1)                  shape (3,)   -> [4.5 4.5 4. ]
    grid - row_means                               ERROR or WRONG: (3,4) vs (3,)

NumPy lines shapes up from the RIGHT. (3, 4) against (3,) compares 4 with 3 and
refuses. You need the means as a COLUMN, shape (3, 1):

    grid.mean(axis=1, keepdims=True)               shape (3, 1)
    grid - grid.mean(axis=1, keepdims=True)        works: each row minus its own mean

A size-1 dimension gets STRETCHED to match. That is broadcasting. It is how
"subtract the mean of each feature" works across an entire dataset in one line.

Reshape: the same numbers, a different grid
-------------------------------------------
    np.arange(8).reshape(2, 4)     ->  2 rows of 4
    np.arange(8).reshape(-1, 4)    ->  -1 means "work out the rows for me"  -> (2, 4)
    np.arange(6).reshape(-1, 4)    ->  ValueError: 6 values do not fill rows of 4

LOOPS ARE STILL BANNED in this chapter.

YOUR CASE
---------
    shape_of(grid)        -> (rows, columns)
    per_district(grid)    -> total of each ROW
    per_week(grid)        -> total of each COLUMN
    busiest_week(grid)    -> the week NUMBER (starting at 1) with the highest total
    centred(grid)         -> every value minus its own row's mean
    to_grid(flat, weeks)  -> a flat list rearranged into rows of `weeks` columns
"""

SOLUTION = '''import numpy as np


def shape_of(grid):
    return grid.shape


def per_district(grid):
    return grid.sum(axis=1)


def per_week(grid):
    return grid.sum(axis=0)


def busiest_week(grid):
    return int(per_week(grid).argmax()) + 1


def centred(grid):
    return grid - grid.mean(axis=1, keepdims=True)


def to_grid(flat, weeks):
    return np.asarray(flat).reshape(-1, weeks)
'''


def check(m, t):
    import numpy as np
    grid = np.array([[3, 5, 2, 8], [7, 1, 4, 6], [2, 2, 9, 3]])

    shape = t.has(m, "shape_of")(grid)
    t.eq("shape_of", tuple(shape) if shape is not None else None, (3, 4),
         "grid.shape is (rows, columns).")

    rows = t.has(m, "per_district")(grid)
    t.allclose("per_district", rows, [18, 18, 16],
               tip="Add ACROSS each row: axis=1. (axis=0 would give one total per week.)")
    cols = t.has(m, "per_week")(grid)
    t.allclose("per_week", cols, [12, 8, 15, 17], tip="Add DOWN each column: axis=0.")

    t.eq("busiest_week", t.has(m, "busiest_week")(grid), 4,
         "argmax gives position 3, counting from 0. People count weeks from 1.")
    t.eq("busiest_week, another grid", m.busiest_week(np.array([[9, 1], [9, 1]])), 1,
         "Week 1 has the highest total here.")

    c = t.has(m, "centred")(grid)
    t.ok("centred must keep the grid's shape", getattr(c, "shape", None) == (3, 4),
         "Use keepdims=True so the row means form a (3, 1) column that broadcasts.")
    t.allclose("centred", c, [[-1.5, 0.5, -2.5, 3.5], [2.5, -3.5, -0.5, 1.5], [-2, -2, 5, -1]],
               tip="Each row minus ITS OWN mean (north 4.5, south 4.5, east 4).")
    t.allclose("every centred row averages zero", np.asarray(c).mean(axis=1), [0, 0, 0])

    to_grid = t.has(m, "to_grid")
    g = to_grid(list(range(8)), 4)
    t.eq("to_grid shape", tuple(np.shape(g)), (2, 4), "reshape(-1, weeks)")
    t.allclose("to_grid values", g, [[0, 1, 2, 3], [4, 5, 6, 7]], tip="Fill row by row.")
    t.raises("to_grid when the numbers do not fit", lambda: to_grid([1, 2, 3, 4, 5, 6], 4),
             ValueError, "6 values cannot fill rows of 4. reshape raises this for you.")

    t.no_loops(m, tip="Use axis=, keepdims=, argmax and reshape. No loops.")
