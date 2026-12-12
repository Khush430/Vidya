META = {
    "title": "Trees, Forests and Overfitting",
    "chapter": 12,
    "kind": "case",
    "needs": ["numpy", "sklearn"],
    "concepts": ["decision tree", "overfitting", "underfitting", "max_depth",
                 "random forest", "ensemble", "feature importance"],
    "story": (
        "A decision tree is a flowchart of yes/no questions, like a detective's checklist. "
        "Let it grow deep enough and it can memorise every single training case, including "
        "the noise. Your job: find the depth where it LEARNS rather than MEMORISES, and "
        "then see why a whole forest of trees beats any single one."
    ),
    "predict": {
        "code": "# A tree with NO depth limit scores 100% on its training data\n# and 82% on test data. A depth-4 tree scores 89% and 88%.\n# Which one should you deploy? (deep / depth-4)",
        "answer": "depth-4",
        "explain": (
            "The deep tree memorised the training set, noise included: 100% versus 82% is "
            "classic overfitting. The depth-4 tree performs almost identically on seen and "
            "unseen data, and it is BETTER on the data that matters. Pick models by their "
            "test score, and be suspicious of a perfect training score."
        ),
    },
    "hints": [
        "depth_curve: for each depth, tree = DecisionTreeClassifier(max_depth=depth, "
        "random_state=seed).fit(X_train, y_train); record (depth, tree.score(X_train, y_train), "
        "tree.score(X_test, y_test)). best_depth: the depth with the highest TEST score; on a "
        "tie, keep the earlier one (max with a key does that).",
        "train_forest: RandomForestClassifier(n_estimators=200, random_state=seed).fit(...). "
        "top_features: order = np.argsort(model.feature_importances_)[::-1]; return "
        "[names[i] for i in order[:k]].",
    ],
    "variants": [
        {"id": "gradient_boosting", "label": "Use gradient boosting instead of a random forest",
         "require": ["GradientBoostingClassifier"], "bonus": 15,
         "hint": "GradientBoostingClassifier(random_state=seed). A forest averages many deep trees "
                 "built independently; boosting builds small trees ONE AFTER ANOTHER, each fixing the "
                 "last one's mistakes. It is often the strongest choice for tabular data.",
         "example": '''
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_train, y_train, X_test, y_test, depths, seed=0):
    out = []
    for depth in depths:
        tree = DecisionTreeClassifier(max_depth=depth, random_state=seed).fit(X_train, y_train)
        out.append((depth, tree.score(X_train, y_train), tree.score(X_test, y_test)))
    return out


def best_depth(curve):
    return max(curve, key=lambda row: row[2])[0]


def overfit_gap(curve):
    depth, train_acc, test_acc = curve[-1]
    return train_acc - test_acc


def train_forest(X_train, y_train, seed=0):
    return GradientBoostingClassifier(random_state=seed).fit(X_train, y_train)


def top_features(model, names, k):
    order = np.argsort(model.feature_importances_)[::-1]
    return [names[i] for i in order[:k]]
'''},
        {"id": "extra_trees", "label": "Try an ExtraTreesClassifier: an even more random forest",
         "require": ["ExtraTrees"], "bonus": 10,
         "hint": "ExtraTreesClassifier(n_estimators=200, random_state=seed) picks split points at "
                 "random too. More randomness, less overfitting, faster to train.",
         "example": '''
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_train, y_train, X_test, y_test, depths, seed=0):
    out = []
    for depth in depths:
        tree = DecisionTreeClassifier(max_depth=depth, random_state=seed).fit(X_train, y_train)
        out.append((depth, tree.score(X_train, y_train), tree.score(X_test, y_test)))
    return out


def best_depth(curve):
    return max(curve, key=lambda row: row[2])[0]


def overfit_gap(curve):
    depth, train_acc, test_acc = curve[-1]
    return train_acc - test_acc


def train_forest(X_train, y_train, seed=0):
    return ExtraTreesClassifier(n_estimators=200, random_state=seed).fit(X_train, y_train)


def top_features(model, names, k):
    order = np.argsort(model.feature_importances_)[::-1]
    return [names[i] for i in order[:k]]
'''},
    ],
    "review": [
        {"q": "What is overfitting?",
         "a": "A model learning the noise and quirks of its training data so well that it does worse on new data. Sign: a big gap between training and test scores."},
        {"q": "How does max_depth control a decision tree?",
         "a": "It limits how many questions deep the tree can go. Too shallow underfits (too simple); too deep overfits (memorises)."},
        {"q": "Why does a random forest usually beat a single tree?",
         "a": "It averages hundreds of trees, each trained on a random sample of rows and features. Their individual mistakes cancel out."},
        {"q": "What does feature importance tell you, and what does it NOT?",
         "a": "Which features the model relied on most for its splits. It does not prove that a feature CAUSES the outcome."},
    ],
}

LESSON = """
LESSON 55 - Trees, forests and overfitting
==========================================

A decision tree is a flowchart of yes/no questions:

    is x1 > 0.4?
     |-- yes: is x2 > -0.1?
     |         |-- yes: class 1
     |         |-- no:  class 0
     |-- no:  class 0

scikit-learn finds the questions that best split the training data. Trees need
no scaling, handle curved boundaries, and you can read them. That makes them
loved.

The depth dial: from too simple to memorising
---------------------------------------------
    DecisionTreeClassifier(max_depth=1)       one question: too simple (UNDERFITS)
    DecisionTreeClassifier(max_depth=4)       a handful of questions: learns the pattern
    DecisionTreeClassifier(max_depth=None)    keeps splitting until every training
                                              point is right: MEMORISES (OVERFITS)

Plot training and test accuracy against depth and you see the most important
picture in machine learning:

    training accuracy  climbs steadily to 100%
    test accuracy      rises, peaks, then FALLS as the tree starts fitting noise

The best model sits at the peak of the TEST curve. The gap between training and
test at the deep end measures how badly memorisation hurts.

    tree.score(X, y)     accuracy on those rows

Forests: wisdom of crowds
-------------------------
A random forest trains hundreds of deep trees, each on a random bootstrap
sample of the rows (Lesson 49), choosing from a random subset of features at
every split, and lets them VOTE. Each tree overfits in its own different way,
and the errors mostly cancel out:

    RandomForestClassifier(n_estimators=200, random_state=0).fit(X_train, y_train)

Random forests and gradient boosting are the workhorses of real-world tabular
machine learning. Learn these before you reach for neural networks.

Feature importance
------------------
    model.feature_importances_       one number per feature; they add up to 1

That is how much each feature helped the trees split. It is great for
explaining a model and spotting bugs (if "patient_id" is the most important
feature, something leaked). It does NOT prove cause, and it can favour
features with many distinct values. Treat it as a clue, not a verdict.

YOUR CASE
---------
    depth_curve(X_train, y_train, X_test, y_test, depths, seed=0)
                            -> [(depth, train_accuracy, test_accuracy), ...] in the
                               order given (depth None means no limit)
    best_depth(curve)       -> the depth with the highest TEST accuracy (first one on a tie)
    overfit_gap(curve)      -> train minus test accuracy for the LAST entry in the curve
    train_forest(X_train, y_train, seed=0)
                            -> a fitted RandomForestClassifier(n_estimators=200)
    top_features(model, names, k)
                            -> the names of the k most important features, most important first
"""

SOLUTION = '''import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_train, y_train, X_test, y_test, depths, seed=0):
    out = []
    for depth in depths:
        tree = DecisionTreeClassifier(max_depth=depth, random_state=seed).fit(X_train, y_train)
        out.append((depth, tree.score(X_train, y_train), tree.score(X_test, y_test)))
    return out


def best_depth(curve):
    return max(curve, key=lambda row: row[2])[0]


def overfit_gap(curve):
    depth, train_acc, test_acc = curve[-1]
    return train_acc - test_acc


def train_forest(X_train, y_train, seed=0):
    return RandomForestClassifier(n_estimators=200, random_state=seed).fit(X_train, y_train)


def top_features(model, names, k):
    order = np.argsort(model.feature_importances_)[::-1]
    return [names[i] for i in order[:k]]
'''

DEPTHS = [1, 2, 3, 4, 6, 8, None]


def check(m, t):
    import numpy as np
    from sklearn.datasets import load_breast_cancer, make_moons
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    X, y = make_moons(n_samples=600, noise=0.35, random_state=0)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=0, stratify=y)

    curve = t.has(m, "depth_curve")(Xtr, ytr, Xte, yte, DEPTHS)
    t.ok("depth_curve must return one row per depth", isinstance(curve, list) and len(curve) == len(DEPTHS),
         "Append (depth, train_accuracy, test_accuracy) for each depth.")
    for (d, tr, te), depth in zip(curve, DEPTHS):
        ref = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(Xtr, ytr)
        t.eq(f"depth_curve depth {depth}", d, depth, "Keep the depths in the order given.")
        t.near(f"train accuracy at depth {depth}", tr, ref.score(Xtr, ytr),
               tip="tree.score(X_train, y_train), with random_state=seed.")
        t.near(f"test accuracy at depth {depth}", te, ref.score(Xte, yte))
    t.near("an unlimited tree memorises its training data", curve[-1][1], 1.0,
           tip="max_depth=None keeps splitting until every training row is right.")

    best = t.has(m, "best_depth")(curve)
    want = max(curve, key=lambda row: row[2])[0]
    t.eq("best_depth", best, want, "Pick by the TEST accuracy, never the training accuracy.")
    t.ok("the best depth is not the unlimited one", best is not None, "The deepest tree overfits.")
    t.eq("best_depth on a tie keeps the first", m.best_depth([(2, 0.9, 0.8), (5, 1.0, 0.8)]), 2,
         "When test scores tie, prefer the simpler (earlier) model.")

    gap = t.has(m, "overfit_gap")(curve)
    t.near("overfit_gap", gap, curve[-1][1] - curve[-1][2], tip="Train minus test, for the LAST row.")
    t.ok(f"the unlimited tree really overfits (gap {gap:.3f})", gap > 0.05, "")

    forest = t.has(m, "train_forest")(Xtr, ytr)
    t.ok("train_forest must return a fitted model", hasattr(forest, "predict"), "")
    forest_acc = forest.score(Xte, yte)
    best_tree_acc = max(row[2] for row in curve)
    t.ok(f"the forest should match or beat the single deep tree (forest {forest_acc:.3f}, "
         f"deep tree {curve[-1][2]:.3f})", forest_acc > curve[-1][2], "")
    t.ok(f"the forest should be close to the best single tree (forest {forest_acc:.3f}, "
         f"best tree {best_tree_acc:.3f})", forest_acc >= best_tree_acc - 0.03, "")

    data = load_breast_cancer()
    rf = RandomForestClassifier(n_estimators=100, random_state=0).fit(data.data, data.target)
    names = list(data.feature_names)
    got = t.has(m, "top_features")(rf, names, 3)
    order = np.argsort(rf.feature_importances_)[::-1]
    t.eq("top_features", list(got), [names[i] for i in order[:3]],
         "Sort feature_importances_ from biggest to smallest and return the NAMES.")
