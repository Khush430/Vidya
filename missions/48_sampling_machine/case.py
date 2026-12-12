META = {
    "title": "The Sampling Machine",
    "chapter": 11,
    "kind": "case",
    "needs": ["numpy", "scipy"],
    "concepts": ["population", "sample", "sampling distribution", "standard error",
                 "central limit theorem"],
    "story": (
        "The Commissioner asks: 'What is our average response time?' You cannot time "
        "every call ever made. You have a sample of 30. So the real questions are: how "
        "far might a sample's average wander from the truth, and why does a bigger sample "
        "help? Build a machine that draws thousands of samples, and watch the answer appear."
    ),
    "predict": {
        "code": "# One sample of 25 calls has a standard error of 4 minutes.\n# If you take a sample of 100 calls instead (4 times bigger),\n# what is the new standard error?",
        "answer": "2",
        "explain": (
            "Standard error = std / sqrt(n). Four times the data divides the error by "
            "sqrt(4) = 2, not by 4. Precision is EXPENSIVE: to halve your uncertainty you need "
            "four times the data, and to cut it by ten you need a hundred times the data."
        ),
    },
    "hints": [
        "sample_means: rng = np.random.default_rng(seed); draws = rng.choice(population, "
        "size=(n_samples, sample_size), replace=True); return draws.mean(axis=1). Each ROW is "
        "one sample. standard_error: np.std(values, ddof=1) / np.sqrt(len(values)).",
        "clt_check: means = sample_means(...); simulated = means.std(ddof=1); theoretical = "
        "np.std(population) / np.sqrt(sample_size). Return (simulated, theoretical). "
        "se_ratio(n_small, n_big) = np.sqrt(n_small / n_big).",
    ],
    "variants": [
        {"id": "scipy_sem", "label": "Compute the standard error with scipy.stats.sem",
         "require": ["sem("], "bonus": 10,
         "hint": "from scipy import stats; stats.sem(values). It uses ddof=1, exactly like yours.",
         "example": '''
import numpy as np
from scipy import stats


def sample_means(population, sample_size, n_samples, seed):
    rng = np.random.default_rng(seed)
    draws = rng.choice(population, size=(n_samples, sample_size), replace=True)
    return draws.mean(axis=1)


def standard_error(values):
    return float(stats.sem(values))


def clt_check(population, sample_size, n_samples, seed):
    means = sample_means(population, sample_size, n_samples, seed)
    simulated = float(means.std(ddof=1))
    theoretical = float(np.std(population) / np.sqrt(sample_size))
    return simulated, theoretical


def se_ratio(n_small, n_big):
    return float(np.sqrt(n_small / n_big))
'''},
        {"id": "integers", "label": "Draw the samples by random POSITIONS with rng.integers, no choice()",
         "require": ["integers("], "forbid": ["choice("], "bonus": 15,
         "hint": "idx = rng.integers(0, len(population), size=(n_samples, sample_size)); "
                 "population[idx]. That is exactly what choice() does underneath.",
         "example": '''
import numpy as np


def sample_means(population, sample_size, n_samples, seed):
    rng = np.random.default_rng(seed)
    population = np.asarray(population)
    idx = rng.integers(0, len(population), size=(n_samples, sample_size))
    return population[idx].mean(axis=1)


def standard_error(values):
    return float(np.std(values, ddof=1) / np.sqrt(len(values)))


def clt_check(population, sample_size, n_samples, seed):
    means = sample_means(population, sample_size, n_samples, seed)
    simulated = float(means.std(ddof=1))
    theoretical = float(np.std(population) / np.sqrt(sample_size))
    return simulated, theoretical


def se_ratio(n_small, n_big):
    return float(np.sqrt(n_small / n_big))
'''},
    ],
    "review": [
        {"q": "What is the standard error of the mean, in plain words?",
         "a": "How much a sample's average typically wanders from the true average. It is std / sqrt(n)."},
        {"q": "What does the Central Limit Theorem say?",
         "a": "Averages of reasonably large samples are roughly normally (bell-curve) distributed around the true mean, even when the data itself is skewed."},
        {"q": "To halve the standard error, how much more data do you need?",
         "a": "Four times as much, because the error shrinks with the SQUARE ROOT of n."},
        {"q": "What is the difference between the standard deviation and the standard error?",
         "a": "The std describes how spread out individual values are. The standard error describes how uncertain an AVERAGE of n values is."},
    ],
}

LESSON = """
LESSON 48 - Samples, and how wrong they can be
==============================================

The POPULATION is everything: every call the police will ever answer. You never
see it all. A SAMPLE is the handful you measured. A statistic computed from a
sample, like an average, is an ESTIMATE of the population's true value.

The big question: if I took a different sample, how different would my
estimate be?

The sampling machine
--------------------
Pretend you DO know the population (10,000 response times), and draw thousands
of samples from it, one row per sample:

    rng = np.random.default_rng(seed)
    draws = rng.choice(population, size=(2000, 30), replace=True)
    means = draws.mean(axis=1)        2000 sample averages, one per row

The 2000 averages pile up into the SAMPLING DISTRIBUTION: the range of answers
a 30-call study could give you.

What you will find
------------------
1. The averages centre on the true mean. Sampling is not biased, just noisy.
2. Their spread is much SMALLER than the spread of individual calls.
   Averaging cancels out the extremes.
3. Their shape is roughly a bell curve, EVEN THOUGH the response times
   themselves are badly skewed (lots of quick calls, a few very slow ones).
   That is the CENTRAL LIMIT THEOREM, and it is why so much of statistics
   works: averages behave nicely even when the raw data does not.

Standard error: the spread of those averages
--------------------------------------------
    standard error = std / sqrt(n)

You do not need the machine to get it. ONE sample is enough:

    np.std(sample, ddof=1) / np.sqrt(len(sample))

ddof=1 because a sample slightly underestimates the spread (Lesson 24).

The square-root law (worth tattooing somewhere)
-----------------------------------------------
    n = 25    SE = std / 5
    n = 100   SE = std / 10       4x the data, HALF the error
    n = 2500  SE = std / 50       100x the data, a tenth of the error

Precision costs data quadratically. That one fact drives every sample-size
decision in Lesson 51.

YOUR CASE
---------
    sample_means(population, sample_size, n_samples, seed)
                                -> an array of n_samples averages, each from a sample
                                   of sample_size values drawn WITH replacement, using
                                   np.random.default_rng(seed)
    standard_error(values)      -> std (ddof=1) / sqrt(n), from one sample
    clt_check(population, sample_size, n_samples, seed)
                                -> (simulated_se, theoretical_se): the spread (ddof=1)
                                   of the simulated averages, and the population std
                                   (ddof=0) divided by sqrt(sample_size)
    se_ratio(n_small, n_big)    -> how much the SE shrinks: sqrt(n_small / n_big)
"""

SOLUTION = '''import numpy as np


def sample_means(population, sample_size, n_samples, seed):
    rng = np.random.default_rng(seed)
    draws = rng.choice(population, size=(n_samples, sample_size), replace=True)
    return draws.mean(axis=1)


def standard_error(values):
    return float(np.std(values, ddof=1) / np.sqrt(len(values)))


def clt_check(population, sample_size, n_samples, seed):
    means = sample_means(population, sample_size, n_samples, seed)
    simulated = float(means.std(ddof=1))
    theoretical = float(np.std(population) / np.sqrt(sample_size))
    return simulated, theoretical


def se_ratio(n_small, n_big):
    return float(np.sqrt(n_small / n_big))
'''


def check(m, t):
    import numpy as np
    from scipy import stats

    population = np.random.default_rng(1).exponential(scale=20, size=10_000).round(2)

    sm = t.has(m, "sample_means")
    means = sm(population, 30, 2000, 5)
    t.ok("sample_means must return an array", isinstance(means, np.ndarray), "draws.mean(axis=1)")
    t.eq("sample_means count", len(means), 2000, "One average per sample: size=(n_samples, sample_size).")
    t.near("the averages centre on the true mean", float(np.mean(means)), float(population.mean()),
           tol=1.0, tip="Sampling with replacement is not biased: the averages centre on the truth.")
    t.allclose("sample_means is reproducible", sm(population, 30, 2000, 5), means,
               tip="Make np.random.default_rng(seed) inside the function.")
    pop_skew, mean_skew = float(stats.skew(population)), float(stats.skew(means))
    t.ok(f"the averages are far less skewed than the raw data "
         f"(raw {pop_skew:.2f}, averages {mean_skew:.2f})", mean_skew < pop_skew / 3,
         "Each row must be ONE sample: average along axis=1.")

    se = t.has(m, "standard_error")
    sample = population[:30]
    t.near("standard_error", se(sample), float(stats.sem(sample)),
           tip="np.std(values, ddof=1) / np.sqrt(len(values))")

    res = t.has(m, "clt_check")(population, 30, 2000, 5)
    t.ok("clt_check must return (simulated, theoretical)", isinstance(res, tuple) and len(res) == 2, "")
    simulated, theoretical = res
    t.near("theoretical standard error", theoretical, float(np.std(population) / np.sqrt(30)),
           tip="np.std(population) / np.sqrt(sample_size): the WHOLE population, so ddof=0.")
    t.ok(f"the simulation agrees with the formula (simulated {simulated:.3f}, "
         f"formula {theoretical:.3f})", abs(simulated - theoretical) / theoretical < 0.07,
         "simulated = std (ddof=1) of the sample averages.")

    ratio = t.has(m, "se_ratio")
    t.near("se_ratio(25, 100)", ratio(25, 100), 0.5, tip="4x the data halves the error: sqrt(25 / 100).")
    t.near("se_ratio(30, 3000)", ratio(30, 3000), 0.1, tip="100x the data, a tenth of the error.")
