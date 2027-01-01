/**
 * caseGames — the data-driven registry that turns a case into a playable mission.
 *
 * Adding a case to Play mode means adding an entry here; no component changes.
 * PlayView reads this to decide which stages to build:
 *
 *   intro → predict (if the case has one) → lab? → compare? → build → victory
 *
 * ── On the numbers ───────────────────────────────────────────────────────────
 * Every metric below is a REAL measurement, not a plausible-looking invention.
 * They were produced by fitting the models on the case's own data generator and
 * its own split, so what the player compares on screen is what the mission's
 * hidden tests actually score. The command that produced each set is recorded
 * above its config — re-run it if the case's data generator ever changes.
 */

export interface CompareMetric {
  label: string;
  /** What the player reads, already formatted: "£449", "0.93", "93%". */
  display: string;
  /** Bar width, 0–100. For "lower is better" metrics this is a goodness score. */
  pct: number;
  tone: 'emerald' | 'amber' | 'rose' | 'blue';
}

export interface CompareContender {
  id: string;
  name: string;
  emoji: string;
  blurb: string;
  metrics: CompareMetric[];
  /** The approach a professional would actually deploy. Exactly one is true. */
  ship: boolean;
  /**
   * A defensible runner-up: not the single best call, but not a mistake either.
   * Picking one is graded amber ("also defensible"), never red — real modelling
   * choices are rarely one right answer and three blunders, and pretending
   * otherwise would teach a lie.
   */
  acceptable?: boolean;
  verdict: string;
  /** Optional seductive-looking tag, e.g. "PERFECT ON TRAINING DATA". */
  badge?: string;
}

export interface CompareConfig {
  heading: string;
  sub: string;
  contenders: CompareContender[];
  /** Shown after any choice — the point of the stage, win or lose. */
  lesson: string;
  ctaLabel: string;
}

/** A tappable predict answer. `value` is sent to the backend; `label` is shown. */
export interface PredictChip {
  value: string;
  label: string;
}

export interface CaseGame {
  /** Which interactive lab to run, if any. */
  lab?: 'threshold' | 'depth' | 'leak' | 'cost';
  /** Closing line on the victory screen. Falls back to generic copy. */
  victoryLine?: string;
  /** Tappable answers for the predict round instead of a text box. */
  predictChips?: PredictChip[];
  compare?: CompareConfig;
}

/* ───────────────────────────────────────────────────────────── Case 53 ──── */
/*
  Measured with the case's own store_data(seed=0, n=300) and
  train_test_split(test_size=0.25, random_state=0):

    mean baseline       TRAIN r2= 0.000  | TEST mae=1789.5  r2=-0.017
    LinearRegression    TRAIN r2= 0.930  | TEST mae= 449.3  r2= 0.929
    DecisionTree(deep)  TRAIN r2= 1.000  | TEST mae= 773.8  r2= 0.808   (train mae = £0.0)

  "Beats guessing the average by" = (baseline_mae - model_mae) / baseline_mae,
  which is exactly the improvement_pct the mission's own compare_to_baseline returns.
*/
const CASE_53: CaseGame = {
  victoryLine:
    'You built a model, measured it against a baseline, and saw a flawless 1.00 training score lose to a simpler model on data it had never seen. Judging a model only on unseen data is the one habit this whole chapter rests on.',
  // "Which number tells you how it will do in the real world? (train / test)"
  predictChips: [
    { value: 'train', label: 'Train score' },
    { value: 'test', label: 'Test score' },
  ],
  compare: {
    heading: 'Same data, three different brains',
    sub: 'All three predict weekly sales from the same 300 store-weeks. Head office wants one. Which do you ship?',
    contenders: [
      {
        id: 'baseline',
        name: 'Just Guess the Average',
        emoji: '😴',
        blurb: 'Predicts the mean of the training sales for every single store.',
        metrics: [
          { label: 'R² on training data', display: '0.00', pct: 0, tone: 'rose' },
          { label: 'R² on unseen data', display: '−0.02', pct: 0, tone: 'rose' },
          { label: "Beats 'guess the average' by", display: '0%', pct: 0, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'Typical error £1,790 a week. Useless as a forecast — but priceless as a yardstick: any model that cannot beat this is not worth deploying. Its R² is slightly NEGATIVE on new data, which is what R² below zero means: worse than guessing the mean.',
      },
      {
        id: 'linear',
        name: 'Linear Regression',
        emoji: '📈',
        blurb: 'Fits one straight relationship over size, footfall and promo.',
        metrics: [
          { label: 'R² on training data', display: '0.93', pct: 93, tone: 'emerald' },
          { label: 'R² on unseen data', display: '0.93', pct: 93, tone: 'emerald' },
          { label: "Beats 'guess the average' by", display: '75%', pct: 75, tone: 'emerald' },
        ],
        ship: true,
        verdict:
          'Typical error £449 a week — 75% better than the baseline. The number that matters: training 0.93, unseen 0.93. Almost no gap, so what you measured in the lab is what head office will actually get. Ship this.',
      },
      {
        id: 'tree',
        name: 'Deep Decision Tree',
        emoji: '🌳',
        blurb: 'Splits the data until every training row is in its own leaf.',
        badge: 'PERFECT ON TRAINING DATA',
        metrics: [
          { label: 'R² on training data', display: '1.00', pct: 100, tone: 'amber' },
          { label: 'R² on unseen data', display: '0.81', pct: 81, tone: 'rose' },
          { label: "Beats 'guess the average' by", display: '57%', pct: 57, tone: 'amber' },
        ],
        ship: false,
        verdict:
          'It predicts the training data with £0 error — a flawless 1.00. It memorised all 225 answers. On stores it has never seen, error jumps to £774 and R² falls to 0.81, losing to the simpler model. That 1.00 → 0.81 drop is overfitting, and a training score is how it hides.',
      },
    ],
    lesson:
      'The most impressive-looking model on the screen was the worst bet. A training score measures memory, not skill — only unseen data tells you what a model is worth.',
    ctaLabel: 'Now build it →',
  },
};

/* ───────────────────────────────────────────────────────────── Case 54 ──── */
/*
  Recall/precision from the Threshold Lab roster at thresholds 0.50 and 0.20;
  the lazy baseline is the story's own 10%-prevalence screening puzzle.
*/
const CASE_54: CaseGame = {
  lab: 'threshold',
  victoryLine:
    "You didn't just pass a test — you felt why accuracy lies, tuned a threshold to catch every cancer, and chose the right model to ship. That intuition is the real reward.",
  predictChips: [
    { value: '90', label: '90%' },
    { value: '50', label: '50%' },
    { value: '10', label: '10%' },
    { value: '0', label: '0%' },
  ],
  compare: {
    heading: 'Same case, different brain',
    sub: 'Three approaches to the exact same patients. You decide which one to deploy.',
    contenders: [
      {
        id: 'lazy',
        name: 'The Lazy Baseline',
        emoji: '😴',
        blurb: '"Everyone is healthy." Never flags anything.',
        badge: '90% ACCURATE',
        metrics: [
          { label: 'Recall', display: '0%', pct: 0, tone: 'rose' },
          { label: 'Precision', display: '0%', pct: 0, tone: 'rose' },
          { label: 'Accuracy', display: '90%', pct: 90, tone: 'blue' },
        ],
        ship: false,
        verdict:
          '90% accuracy — and it catches ZERO cancers. The number that fooled you in the predict round. Never ship this.',
      },
      {
        id: 'default',
        name: 'Logistic @ 0.50',
        emoji: '🤖',
        blurb: 'Textbook classifier, default threshold.',
        metrics: [
          { label: 'Recall', display: '75%', pct: 75, tone: 'rose' },
          { label: 'Precision', display: '86%', pct: 86, tone: 'emerald' },
          { label: 'Accuracy', display: '92%', pct: 92, tone: 'blue' },
        ],
        ship: false,
        verdict:
          'Strong precision, but it still misses 1 in 4 cancers. For a screening test, those misses are lives.',
      },
      {
        id: 'tuned',
        name: 'Logistic @ 0.20 (tuned)',
        emoji: '🎯',
        blurb: 'Same model, threshold tuned for recall.',
        metrics: [
          { label: 'Recall', display: '100%', pct: 100, tone: 'emerald' },
          { label: 'Precision', display: '32%', pct: 32, tone: 'amber' },
          { label: 'Accuracy', display: '74%', pct: 74, tone: 'blue' },
        ],
        ship: true,
        verdict:
          'Catches every cancer. Lower precision means more follow-up scans — the right price for a screen. Ship it, then work on precision.',
      },
    ],
    lesson:
      "The takeaway isn't \"always max recall\" — it's that the right metric depends on the cost of each mistake. For cancer screening, a miss is the expensive one.",
    ctaLabel: 'To the code →',
  },
};

/* ───────────────────────────────────────────────────────────── Case 55 ──── */
/*
  Measured by scratchpad/export55.py on the case's own data —
  make_moons(600, noise=0.35, seed 0), split test_size=0.3 stratified, seed 0,
  DecisionTreeClassifier(max_depth=d, random_state=0), RF(n_estimators=200):

    depth  leaves   train   test
        1       2    78.6   70.6     underfit
        2       4    88.8   82.2     best test score
        4      12    89.3   81.7
        8      41    96.0   79.4
     none      57   100.0   78.9     memorises; 21.1-point gap
   forest       -   100.0   81.7

  NOTE: the forest does NOT beat the best hand-tuned tree here (81.7 vs 82.2).
  It beats the DEEP tree, which is what the case's own check asserts. The
  contender copy below says exactly that and no more.
*/
const CASE_55: CaseGame = {
  lab: 'depth',
  victoryLine:
    'You watched a tree climb to a perfect 100% on training data while getting steadily worse at its actual job, and you learned to read the gap instead of the score. Depth is a dial between underfitting and memorising — and a forest spares you from having to find it by hand.',
  // "A deep tree scores 100%/82%, a depth-4 tree 89%/88%. Which do you deploy?"
  predictChips: [
    { value: 'deep', label: 'The deep tree' },
    { value: 'depth-4', label: 'The depth-4 tree' },
  ],
  compare: {
    heading: 'One dial, four outcomes',
    sub: 'The same 600 points, the same split. All that changes is how much the model is allowed to memorise.',
    contenders: [
      {
        id: 'stump',
        name: 'Depth-1 Stump',
        emoji: '🪓',
        blurb: 'A single yes/no question. Two leaves, one straight cut.',
        metrics: [
          { label: 'Accuracy on training', display: '78.6%', pct: 78.6, tone: 'rose' },
          { label: 'Accuracy on unseen', display: '70.6%', pct: 70.6, tone: 'rose' },
          { label: 'Train − test gap', display: '8.0 pts', pct: 27, tone: 'amber' },
        ],
        ship: false,
        verdict:
          'Underfitting. One straight cut cannot describe two interleaved moons, so it is wrong on the training data too — 78.6%. When a model is bad at BOTH, the answer is more capacity, not less.',
      },
      {
        id: 'tuned',
        name: 'Depth-2 Tree',
        emoji: '🌿',
        blurb: 'Four leaves. The depth the lab told you to pick.',
        metrics: [
          { label: 'Accuracy on training', display: '88.8%', pct: 88.8, tone: 'emerald' },
          { label: 'Accuracy on unseen', display: '82.2%', pct: 82.2, tone: 'emerald' },
          { label: 'Train − test gap', display: '6.6 pts', pct: 22, tone: 'emerald' },
        ],
        ship: false,
        acceptable: true,
        verdict:
          'Genuinely defensible — in fact the single best test score on this data, 82.2%, from only four leaves. The catch is that you only know depth 2 is right because you tried every depth and peeked at the test set. Do that too often and the test set stops being unseen.',
      },
      {
        id: 'deep',
        name: 'Unlimited Tree',
        emoji: '🌳',
        blurb: 'Splits until every training point sits in its own leaf.',
        badge: '100% ON TRAINING DATA',
        metrics: [
          { label: 'Accuracy on training', display: '100.0%', pct: 100, tone: 'amber' },
          { label: 'Accuracy on unseen', display: '78.9%', pct: 78.9, tone: 'rose' },
          { label: 'Train − test gap', display: '21.1 pts', pct: 70, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'Flawless on the data it was shown, and the WORST real tree here. 57 leaves carving out little islands around individual noisy points. The 21-point gap is the signature of overfitting.',
      },
      {
        id: 'forest',
        name: 'Random Forest',
        emoji: '🌲',
        blurb: '200 trees, each grown on a different random sample, then voting.',
        metrics: [
          { label: 'Accuracy on training', display: '100.0%', pct: 100, tone: 'amber' },
          { label: 'Accuracy on unseen', display: '81.7%', pct: 81.7, tone: 'emerald' },
          { label: 'Train − test gap', display: '18.3 pts', pct: 61, tone: 'amber' },
        ],
        ship: true,
        verdict:
          'Note what it does NOT do: it scores the same 100% on training as the unlimited tree, yet loses far less on unseen data — 81.7% against 78.9%. Averaging 200 noisy trees cancels out the noise each one memorised. It ties the hand-tuned tree without you having to find the depth, which is why it is the sane default on real data.',
      },
    ],
    lesson:
      'A high training score is not evidence. Every model here was judged on data it had never seen, and the one that looked perfect came last. Note that even the winner has a big train−test gap — the gap alone is not the enemy; what matters is the unseen score.',
    ctaLabel: 'Now build it →',
  },
};

/* ───────────────────────────────────────────────────────────── Case 56 ──── */
/*
  Measured by tools/export_case56_lab.py on the case's own noise dataset —
  default_rng(0).normal(size=(60,2000)), random labels, KFold(5, shuffle, seed 0).
  The data contains NO signal, so the only honest score is chance, 50%.

    consultant's process (SelectKBest on all rows, then CV) : 91.7%
        folds 100.0 / 83.3 / 91.7 / 91.7 / 91.7
    honest pipeline (selection inside each fold)            : 55.0%
        folds  75.0 / 50.0 / 41.7 / 66.7 / 41.7
    one train/test split, 8 seeds                           : 40.0% – 73.3%

  The 91.7% is where the story's "92% accurate model" comes from.
*/
const CASE_56: CaseGame = {
  lab: 'leak',
  victoryLine:
    'You reproduced a consultant\u2019s 92% model out of random numbers, then watched the same data tell the truth — about 50% — the moment feature selection moved inside the folds. Leakage is not exotic; it is the ordinary result of letting any choice see the rows you plan to test on.',
  // "One split scores 0.81, another 0.74, another 0.88. What do you report?"
  predictChips: [
    { value: 'best', label: 'The best one' },
    { value: 'average', label: 'The average' },
  ],
  compare: {
    heading: 'Three ways to score the same nothing',
    sub: '60 customers, 2,000 columns of random numbers, coin-flip labels. No signal exists. Which process would you put your name on?',
    contenders: [
      {
        id: 'split',
        name: 'One Train/Test Split',
        emoji: '🎲',
        blurb: 'Split once, fit, score. The quickest thing you can do.',
        metrics: [
          { label: 'Reported accuracy', display: '53.3%', pct: 53.3, tone: 'amber' },
          { label: 'Range across 8 seeds', display: '40% – 73%', pct: 33, tone: 'rose' },
          { label: 'Invented skill', display: '+3.3 pts', pct: 7, tone: 'amber' },
        ],
        ship: false,
        verdict:
          'Not dishonest, just uninformative. Re-rolling the split seed moves this between 40% and 73% on identical data — a 33-point swing that is pure luck about which rows landed in the test set. Report one of those numbers and you are reporting a coin flip.',
      },
      {
        id: 'leaky',
        name: "The Consultant's Process",
        emoji: '🕴️',
        blurb: 'Pick the 20 best columns using all the data, then cross-validate.',
        badge: 'CLAIMS 92%',
        metrics: [
          { label: 'Reported accuracy', display: '91.7%', pct: 91.7, tone: 'rose' },
          { label: 'Fold spread', display: '83% – 100%', pct: 17, tone: 'amber' },
          { label: 'Invented skill', display: '+41.7 pts', pct: 84, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'Every step here is something people do daily, and together they are a fraud. Choosing the 20 best of 2,000 columns while looking at all 60 rows means the test rows helped build the feature set. The cross-validation that follows looks rigorous and certifies a model with 41.7 points of skill that does not exist — on random numbers.',
      },
      {
        id: 'honest',
        name: 'Selection Inside the Pipeline',
        emoji: '🔒',
        blurb: 'SelectKBest and the model in one pipeline, cross-validated together.',
        metrics: [
          { label: 'Reported accuracy', display: '55.0%', pct: 55, tone: 'emerald' },
          { label: 'Fold spread', display: '42% – 75%', pct: 33, tone: 'amber' },
          { label: 'Invented skill', display: '+5.0 pts', pct: 10, tone: 'emerald' },
        ],
        ship: true,
        verdict:
          'The only one telling the truth: roughly chance, which is exactly right for data with nothing in it. Note it is not a clean 50% — with 60 rows the folds still swing from 42% to 75%. An honest process is noisy; a leaky one is confidently wrong. Put every choice that learns from data inside the pipeline and leakage becomes structurally impossible.',
      },
    ],
    lesson:
      'The leaky process did not look careless — it looked more sophisticated than the honest one. That is why leakage survives code review: it shows up as a better number, and a better number is what everyone wanted.',
    ctaLabel: 'Now build it →',
  },
};

/* ───────────────────────────────────────────────────────────── Case 57 ──── */
/*
  Measured by tools/export_ch12_labs.py on the case's own customers() table,
  split test_size=0.25, seed 0, stratified, LogisticRegression(max_iter=1000):

    label-encoded integers   accuracy 80.5%   unseen region -> ValueError
    one-hot each half apart  accuracy 79.5%   unseen region -> ValueError
    ColumnTransformer        accuracy 79.0%   unseen region -> survives

  NOTE the awkward truth, kept rather than smoothed: the CORRECT approach scores
  LOWEST. The spread is noise; the thing that separates them is whether they
  survive a category the model never saw. The copy below says exactly that.
*/
const CASE_57: CaseGame = {
  victoryLine:
    'Three ways to turn words into numbers, and the accuracy barely moved between them. What separated them was what happened when a customer arrived from a region the model had never seen — two crashed, one carried on. Encoding is not a formatting chore; it is a contract your model has to keep on data it has never met.',
  // OneHotEncoder on ["gold","none","silver"], transforming ["silver"]
  predictChips: [
    { value: '[[0.0, 0.0, 1.0]]', label: '[[0, 0, 1]]' },
    { value: '[[1.0, 0.0, 0.0]]', label: '[[1, 0, 0]]' },
    { value: '[[2.0]]', label: '[[2]]' },
    { value: '[[0.0, 1.0, 0.0]]', label: '[[0, 1, 0]]' },
  ],
  compare: {
    heading: 'Three ways to turn words into numbers',
    sub: 'Same customers, same model. Only the handling of "region" and "membership" changes — and then a customer turns up from a region nobody has seen before.',
    contenders: [
      {
        id: 'label',
        name: 'Label Encoding',
        emoji: '🔢',
        blurb: 'gold → 0, none → 1, silver → 2. One column, job done.',
        badge: 'BEST ACCURACY',
        metrics: [
          { label: 'Accuracy', display: '80.5%', pct: 80.5, tone: 'emerald' },
          { label: 'Survives an unseen region', display: 'Crashes', pct: 0, tone: 'rose' },
          { label: 'Invents a false order', display: 'Yes', pct: 100, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'The highest score here, and still wrong. Those integers tell the model that silver (2) is twice none (1) and that gold sits below both — an ordering that does not exist. It works until it quietly does not, and it raises ValueError the moment an unknown region appears.',
      },
      {
        id: 'separate',
        name: 'One-Hot Each Half Separately',
        emoji: '✂️',
        blurb: 'pd.get_dummies on the training set, then again on the test set.',
        metrics: [
          { label: 'Accuracy', display: '79.5%', pct: 79.5, tone: 'emerald' },
          { label: 'Survives an unseen region', display: 'Crashes', pct: 0, tone: 'rose' },
          { label: 'Columns guaranteed to match', display: 'No', pct: 0, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'The dangerous one, because here it WORKED: both halves happened to contain every category, so the columns lined up and nothing complained. Change the split, or deploy on next month\u2019s customers, and the two sides produce different columns with no warning at all. A bug that passes today is still a bug.',
      },
      {
        id: 'pipeline',
        name: 'ColumnTransformer in a Pipeline',
        emoji: '🧱',
        blurb: 'Scale the numbers, one-hot the words, handle_unknown="ignore".',
        metrics: [
          { label: 'Accuracy', display: '79.0%', pct: 79, tone: 'amber' },
          { label: 'Survives an unseen region', display: 'Yes', pct: 100, tone: 'emerald' },
          { label: 'Same transform every time', display: 'Guaranteed', pct: 100, tone: 'emerald' },
        ],
        ship: true,
        verdict:
          'The LOWEST accuracy of the three, by 1.5 points of noise — and the only one you can deploy. The categories are learned once, applied identically forever, and an unknown region becomes all-zeros instead of an exception at 2am. Pick this one knowing it scored worst; that is the point.',
      },
    ],
    lesson:
      'If you had chosen by the accuracy column you would have shipped the broken one. The scoreboard could not see the failure mode that mattered, because it only ever tested categories the model had already met.',
    ctaLabel: 'Now build it →',
  },
};

/* ───────────────────────────────────────────────────────────── Case 58 ──── */
/*
  Measured by tools/export_ch12_labs.py on the case's own data —
  make_classification(5000, 10 features, weights [.96,.04], flip_y .01, seed 3),
  split 0.3 stratified seed 0 → 1500 test rows, 64 frauds.
  Costs: missed fraud £500, wrongly blocked card £20.

    say no to everything  acc 95.7%  recall  0.0%  cost £32,000
    plain      @0.50      acc 97.5%  recall 43.8%  cost £18,020   AUC 0.886
    balanced   @0.50      acc 85.1%  recall 76.6%  cost £11,680   AUC 0.892
    balanced   @0.65      acc 93.3%  recall 71.9%  cost £10,640  <- cheapest
*/
const CASE_58: CaseGame = {
  lab: 'cost',
  victoryLine:
    'The most accurate model on the board cost the bank £7,380 more than the one you shipped, and doing nothing at all scored 95.7%. You stopped optimising a percentage and started optimising a bill — which is what every real classification decision turns out to be.',
  // "A model ranks a random fraud above a random genuine payment 85% of the time."
  predictChips: [
    { value: '0.85', label: '0.85' },
    { value: '0.50', label: '0.50' },
    { value: '0.15', label: '0.15' },
    { value: '1.00', label: '1.00' },
  ],
  compare: {
    heading: 'Four models, one bill',
    sub: '1,500 card payments, 64 of them fraud. A missed fraud costs £500; a wrongly blocked card costs £20. The bank pays the total.',
    contenders: [
      {
        id: 'nothing',
        name: 'Block Nothing',
        emoji: '🙈',
        blurb: 'Call every payment genuine. No model required.',
        badge: '95.7% ACCURATE',
        metrics: [
          { label: 'Accuracy', display: '95.7%', pct: 95.7, tone: 'blue' },
          { label: 'Fraud caught', display: '0%', pct: 0, tone: 'rose' },
          { label: 'Cost to the bank', display: '£32,000', pct: 100, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'Beats most real models on accuracy and catches nothing at all. £32,000 of fraud walks straight through. This is the number a dishonest slide deck reports.',
      },
      {
        id: 'plain',
        name: 'Plain Logistic @ 0.50',
        emoji: '🤖',
        blurb: 'Standard model, standard threshold, no weighting.',
        badge: 'HIGHEST ACCURACY',
        metrics: [
          { label: 'Accuracy', display: '97.5%', pct: 97.5, tone: 'blue' },
          { label: 'Fraud caught', display: '43.8%', pct: 43.8, tone: 'rose' },
          { label: 'Cost to the bank', display: '£18,020', pct: 56, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'The most accurate model here — 97.5% — and it still misses 36 frauds to avoid blocking a single good card. It optimised the wrong thing, because accuracy counts a £500 mistake and a £20 mistake as one error each.',
      },
      {
        id: 'balanced',
        name: 'Balanced @ 0.50',
        emoji: '⚖️',
        blurb: 'class_weight="balanced", default threshold.',
        metrics: [
          { label: 'Accuracy', display: '85.1%', pct: 85.1, tone: 'rose' },
          { label: 'Fraud caught', display: '76.6%', pct: 76.6, tone: 'emerald' },
          { label: 'Cost to the bank', display: '£11,680', pct: 37, tone: 'amber' },
        ],
        ship: false,
        acceptable: true,
        verdict:
          'The worst accuracy on the board, 85.1%, and it saves £20,320 against doing nothing. Weighting the rare class makes the model take fraud seriously. Leaving the threshold at 0.50 still costs £1,040 more than it needs to, but anyone shipping this is thinking correctly.',
      },
      {
        id: 'tuned',
        name: 'Balanced @ 0.65',
        emoji: '💷',
        blurb: 'Weighted, with the threshold chosen by cost.',
        metrics: [
          { label: 'Accuracy', display: '93.3%', pct: 93.3, tone: 'blue' },
          { label: 'Fraud caught', display: '71.9%', pct: 71.9, tone: 'emerald' },
          { label: 'Cost to the bank', display: '£10,640', pct: 33, tone: 'emerald' },
        ],
        ship: true,
        verdict:
          'The cheapest bill, and note it catches LESS fraud than the 0.50 version — 71.9% against 76.6%. Those last few catches were not worth the 127 extra cards blocked to get them. The right threshold falls out of the £500-to-£20 exchange rate, not out of a convention.',
      },
    ],
    lesson:
      'Ranked by accuracy the order is almost exactly backwards. Accuracy treats every mistake as equal; the bank never does. Decide what each error costs, then let that choose the model and the threshold.',
    ctaLabel: 'Now build it →',
  },
};

/* ───────────────────────────────────────────────────────────── Case 59 ──── */
/*
  Measured by tools/export_ch12_labs.py on the case's own demand() table,
  lag features per store, time split at week 80 (225 train / 75 test rows),
  RandomForestRegressor(n_estimators=200, random_state=0):

    naive 'same as last week'          MAE 41.3   (per store: hull 21.2, leeds 47.4, york 55.2)
    random forest + lags, time split   MAE 40.8348 (1.047% better than naive)
    same model, random split           MAE 41.3
    colleague's leaky model            MAE 0.0000, coefficients [-1, -1, -1, +4]

  The leak is the case's own: rolling(4) WITHOUT shift(1) contains the week being
  predicted, so LinearRegression recovers demand = 4*rolling - lag1 - lag2 - lag3
  exactly. Mean weekly demand in the test weeks is 328.4.
*/
const CASE_59: CaseGame = {
  victoryLine:
    'Your forecast beat the planners\u2019 rule of thumb by about 1% — and reporting that honestly is worth more than a model that claims to be perfect. You also saw what perfect actually looks like: coefficients of −1, −1, −1 and +4, a model that had simply been handed the answer.',
  // "Should the test set be a RANDOM 25% of rows, or the LAST 25 weeks?"
  predictChips: [
    { value: 'random', label: 'A random 25%' },
    { value: 'last', label: 'The last 25 weeks' },
  ],
  compare: {
    heading: 'Four forecasts, one of them a lie',
    sub: 'Two years of weekly demand for three stores. Average week: 328 units. The planners already have a rule of thumb — beat it honestly.',
    contenders: [
      {
        id: 'naive',
        name: '"Same As Last Week"',
        emoji: '📋',
        blurb: 'The planners\u2019 rule of thumb. No model, no code.',
        metrics: [
          { label: 'Error (MAE, units/week)', display: '41.3', pct: 100, tone: 'amber' },
          { label: 'Beats the baseline by', display: '— (is the baseline)', pct: 0, tone: 'amber' },
          { label: 'Honest about the future', display: 'Yes', pct: 100, tone: 'emerald' },
        ],
        ship: false,
        acceptable: true,
        verdict:
          'Defensible, and you should say so out loud. It costs nothing to run and the forest only beats it by about 1%. If your model cannot clear this bar by a margin worth maintaining, the rule of thumb is the correct recommendation.',
      },
      {
        id: 'forest',
        name: 'Forest + Lags, Time Split',
        emoji: '📈',
        blurb: 'Lag 1–3 and a 4-week rolling mean. Trained on the past only.',
        metrics: [
          { label: 'Error (MAE, units/week)', display: '40.8', pct: 99, tone: 'emerald' },
          { label: 'Beats the baseline by', display: '1.0%', pct: 10, tone: 'amber' },
          { label: 'Honest about the future', display: 'Yes', pct: 100, tone: 'emerald' },
        ],
        ship: true,
        verdict:
          'A real, honest, slightly disappointing improvement — which is what most forecasting looks like. Trained on weeks 1–79 and tested on 80 onwards, so it never sees a future it would not have in production. Report the 1.0%, report that York is the hardest store (MAE 55), and let the business decide if that is worth a pipeline.',
      },
      {
        id: 'shuffled',
        name: 'Forest, Random Split',
        emoji: '🔀',
        blurb: 'Same features, but the rows are shuffled before splitting.',
        metrics: [
          { label: 'Error (MAE, units/week)', display: '41.3', pct: 100, tone: 'rose' },
          { label: 'Beats the baseline by', display: '0%', pct: 0, tone: 'rose' },
          { label: 'Honest about the future', display: 'No', pct: 0, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'Trains on week 95 to predict week 40 — learning from the future to score the past, which is not a thing you can do in September. Here it did not even buy a better number, but the method is invalid regardless of what it scores. Never shuffle a time series.',
      },
      {
        id: 'leaky',
        name: "The Colleague's Model",
        emoji: '🎭',
        blurb: 'Same idea, but the rolling mean forgot its shift(1).',
        badge: 'MAE 0.0000 — "PERFECT"',
        metrics: [
          { label: 'Error (MAE, units/week)', display: '0.0000', pct: 0, tone: 'rose' },
          { label: 'Beats the baseline by', display: '100%', pct: 100, tone: 'rose' },
          { label: 'Honest about the future', display: 'No', pct: 0, tone: 'rose' },
        ],
        ship: false,
        verdict:
          'Zero error, and here is the proof it is a fraud: the fitted coefficients are −1, −1, −1 and +4. Without shift(1) the 4-week mean includes the very week being predicted, so the model simply solved 4×rolling − lag1 − lag2 − lag3 = demand. It forecasts nothing. One missing shift turned a forecast into arithmetic.',
      },
    ],
    lesson:
      'A forecast that beats the baseline by 1% is a result. A forecast with zero error is a bug report. When a model looks too good, check whether a feature already contains the answer — and check the coefficients, because they will tell you.',
    ctaLabel: 'Now build it →',
  },
};

export const CASE_GAMES: Record<number, CaseGame> = {
  53: CASE_53,
  54: CASE_54,
  55: CASE_55,
  56: CASE_56,
  57: CASE_57,
  58: CASE_58,
  59: CASE_59,
};

export const gameFor = (caseNumber: number): CaseGame | undefined => CASE_GAMES[caseNumber];
