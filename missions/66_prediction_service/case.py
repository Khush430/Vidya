META = {
    "title": "The Prediction Service",
    "chapter": 14,
    "kind": "case",
    "needs": ["numpy", "pandas", "sklearn"],
    "concepts": ["APIs", "JSON", "input validation", "status codes", "batch prediction",
                 "error handling", "logging"],
    "story": (
        "The loyalty app wants a churn score for a customer the moment they open it. The app "
        "team will send you JSON and expects JSON back, in milliseconds, all day. They will "
        "also send you broken JSON, missing fields, ages of -4, and visits written as 'lots'. "
        "Your service must answer every request with something sensible, and never fall over."
    ),
    "predict": {
        "code": "import json\nprint(isinstance(True, int), json.loads('{\"age\": true}')[\"age\"] == 1)",
        "answer": "True True",
        "explain": (
            "In Python, bool is a SUBCLASS of int, so True passes an isinstance(..., int) check "
            "and even equals 1. A validator that only asks 'is it an int?' would accept "
            "{\"age\": true} as an age of 1. Real validation rejects booleans explicitly."
        ),
    },
    "hints": [
        "validate: for each (field, (kind, low, high)) in the schema: missing -> 'missing field: age'; "
        "a bool, or not a number -> 'age must be a number'; an int field given a float with a fraction "
        "-> 'age must be a whole number'; outside low..high -> 'age must be between 18 and 100'. "
        "Return the list of messages (empty means valid).",
        "handle_request: json.loads inside try/except (ValueError) -> 400; a payload with "
        "\"records\" is a batch; validate every record -> 422 with the errors (prefix batch errors "
        "with 'record 2: '); otherwise one DataFrame of all the records, predict_proba, and return "
        "status 200 with predictions. Wrap the whole thing so any surprise becomes a 500.",
    ],
    "variants": [
        {"id": "logging", "label": "Log every request with the logging module",
         "require": ["logging."], "bonus": 10,
         "hint": "log = logging.getLogger(\"vidya.service\"); log.info(\"200 batch of %d\", n). "
                 "In production you will need to answer 'what happened at 3:07am?', and print() "
                 "cannot help you there.",
         "example": '''
import json
import logging

import pandas as pd

log = logging.getLogger("vidya.service")


def validate(record, schema):
    errors = []
    for field, (kind, low, high) in schema.items():
        if field not in record:
            errors.append(f"missing field: {field}")
            continue
        value = record[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{field} must be a number")
            continue
        if kind is int and value != int(value):
            errors.append(f"{field} must be a whole number")
            continue
        if not low <= value <= high:
            errors.append(f"{field} must be between {low} and {high}")
    return errors


def respond(status, **body):
    return json.dumps({"status": status, **body})


def handle_request(model, text, schema):
    try:
        try:
            payload = json.loads(text)
        except ValueError:
            log.info("400 invalid JSON")
            return respond(400, errors=["invalid JSON"])
        batch = isinstance(payload, dict) and "records" in payload
        records = payload["records"] if batch else [payload]
        if not isinstance(records, list) or not all(isinstance(r, dict) for r in records):
            return respond(400, errors=["expected an object, or {\\"records\\": [...]}"])
        errors = []
        for i, record in enumerate(records, start=1):
            for e in validate(record, schema):
                errors.append(f"record {i}: {e}" if batch else e)
        if errors:
            log.info("422 %d validation errors", len(errors))
            return respond(422, errors=errors)
        frame = pd.DataFrame(records)[list(schema)]
        probs = model.predict_proba(frame)[:, 1]
        preds = [{"prediction": int(p >= 0.5), "probability": round(float(p), 3)} for p in probs]
        log.info("200 %d prediction(s)", len(preds))
        if batch:
            return respond(200, predictions=preds)
        return respond(200, **preds[0])
    except Exception as e:
        log.exception("500 unexpected error")
        return respond(500, errors=[f"internal error: {type(e).__name__}"])
'''},
    ],
    "review": [
        {"q": "What do HTTP status codes 200, 400, 422 and 500 mean?",
         "a": "200 OK. 400 the request itself is malformed (e.g. not valid JSON). 422 it is well-formed but the content is invalid. 500 the server failed."},
        {"q": "Why must a validator explicitly reject booleans for numeric fields?",
         "a": "In Python bool is a subclass of int, so True would pass as 1 without an explicit check."},
        {"q": "Why should a service report ALL validation errors at once?",
         "a": "So the caller can fix everything in one go, instead of discovering problems one request at a time."},
        {"q": "Why wrap a whole request handler in a final try/except?",
         "a": "So an unexpected bug becomes a clean 500 response (and a log entry) instead of crashing the service for everyone."},
    ],
}

LESSON = """
LESSON 66 - The prediction service
==================================

A model in production sits behind an API: other programs send a request and
get an answer back, usually as JSON.

    request    {"age": 41, "visits": 3, "basket": 22.5}
    response   {"status": 200, "prediction": 1, "probability": 0.734}

The heart of every API is a PURE function, text in and text out, with no web
framework in sight. Build and test that first; plugging it into a web server is
the easy last step (see the end of this lesson).

Never trust the input
---------------------
Real requests arrive broken. Check everything, and report EVERY problem at once:

    missing field             {"visits": 3, "basket": 22.5}           missing field: age
    wrong type                {"age": "forty", ...}                   age must be a number
    a boolean in disguise     {"age": true, ...}                      age must be a number
    not whole                 {"visits": 2.5, ...}                    visits must be a whole number
    out of range              {"age": -4, ...}                        age must be between 18 and 100

The boolean trap: in Python, True IS an int (bool is a subclass of int), so
isinstance(True, int) is True. Check for bool explicitly, or "age": true slips
through as an age of 1.

Status codes: say WHAT kind of failure
--------------------------------------
    200  OK                     here is your prediction
    400  Bad Request            that is not even valid JSON
    422  Unprocessable Content  valid JSON, invalid values: here are the errors
    500  Internal Server Error  our fault, not yours

The caller's code depends on these. A 422 means "fix your data"; a 500 means
"try again later, and someone should look at the logs".

Never fall over
---------------
Wrap the whole handler: anything unexpected becomes a clean 500 with a logged
error, never a crashed service. One bad request must not take the app down for
everyone else.

Batches
-------
    {"records": [{...}, {...}, {...}]}

Validate every record (prefix messages with "record 2: ..."), then build ONE
DataFrame and call the model ONCE. One call for a thousand rows is vastly faster
than a thousand calls.

From function to web server
---------------------------
With FastAPI (pip install fastapi uvicorn), the whole web layer is about five lines:

    app = FastAPI()
    @app.post("/predict")
    def predict(body: dict):
        return json.loads(handle_request(model, json.dumps(body), SCHEMA))

All the real logic, tested, lives in handle_request.

YOUR CASE
---------
The schema maps field -> (type, low, high), e.g. {"age": (int, 18, 100), ...}.

    validate(record, schema)          -> a list of error messages, worded exactly as above
                                         (empty list means valid)
    handle_request(model, text, schema) -> a JSON string:
        bad JSON           {"status": 400, "errors": ["invalid JSON"]}
        invalid values     {"status": 422, "errors": [...]}    ("record N: ..." in batches)
        one record         {"status": 200, "prediction": 0 or 1, "probability": 3 dp}
        a batch            {"status": 200, "predictions": [{"prediction", "probability"}, ...]}
        anything else      {"status": 500, "errors": ["internal error: ..."]}
"""

SOLUTION = '''import json

import pandas as pd


def validate(record, schema):
    errors = []
    for field, (kind, low, high) in schema.items():
        if field not in record:
            errors.append(f"missing field: {field}")
            continue
        value = record[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"{field} must be a number")
            continue
        if kind is int and value != int(value):
            errors.append(f"{field} must be a whole number")
            continue
        if not low <= value <= high:
            errors.append(f"{field} must be between {low} and {high}")
    return errors


def respond(status, **body):
    return json.dumps({"status": status, **body})


def handle_request(model, text, schema):
    try:
        try:
            payload = json.loads(text)
        except ValueError:
            return respond(400, errors=["invalid JSON"])
        batch = isinstance(payload, dict) and "records" in payload
        records = payload["records"] if batch else [payload]
        if not isinstance(records, list) or not all(isinstance(r, dict) for r in records):
            return respond(400, errors=["expected an object, or {\\"records\\": [...]}"])
        errors = []
        for i, record in enumerate(records, start=1):
            for e in validate(record, schema):
                errors.append(f"record {i}: {e}" if batch else e)
        if errors:
            return respond(422, errors=errors)
        frame = pd.DataFrame(records)[list(schema)]
        probs = model.predict_proba(frame)[:, 1]
        preds = [{"prediction": int(p >= 0.5), "probability": round(float(p), 3)} for p in probs]
        if batch:
            return respond(200, predictions=preds)
        return respond(200, **preds[0])
    except Exception as e:
        return respond(500, errors=[f"internal error: {type(e).__name__}"])
'''

SCHEMA = {"age": (int, 18, 100), "visits": (int, 0, 60), "basket": (float, 0, 1000)}


def _model():
    import numpy as np
    import pandas as pd
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    rng = np.random.default_rng(0)
    n = 500
    df = pd.DataFrame({"age": rng.integers(18, 90, n), "visits": rng.poisson(6, n),
                       "basket": rng.gamma(3, 15, n).round(2)})
    logit = 0.8 - 0.4 * df["visits"] + 0.02 * (df["age"] - 45)
    y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(df, y), df


class _Broken:
    def predict_proba(self, _X):
        raise RuntimeError("model file corrupted")


def check(m, t):
    # Silence any logging the student adds while the tests run (one test
    # deliberately breaks the model), and always switch it back on afterwards.
    import logging
    logging.disable(logging.CRITICAL)
    try:
        _check(m, t)
    finally:
        logging.disable(logging.NOTSET)


def _check(m, t):
    import json
    import pandas as pd
    model, _df = _model()

    v = t.has(m, "validate")
    good = {"age": 41, "visits": 3, "basket": 22.5}
    t.eq("validate a good record", v(good, SCHEMA), [], "No problems: an empty list.")
    t.eq("validate a missing field", v({"visits": 3, "basket": 22.5}, SCHEMA), ["missing field: age"], "")
    t.eq("validate a wrong type", v({**good, "age": "forty"}, SCHEMA), ["age must be a number"], "")
    t.eq("validate rejects booleans", v({**good, "age": True}, SCHEMA), ["age must be a number"],
         "isinstance(True, int) is True in Python. Check for bool explicitly.")
    t.eq("validate a fraction where a whole number is needed", v({**good, "visits": 2.5}, SCHEMA),
         ["visits must be a whole number"], "")
    t.eq("validate accepts 3.0 as a whole number", v({**good, "visits": 3.0}, SCHEMA), [],
         "3.0 IS a whole number, even though it is written as a float.")
    t.eq("validate accepts an int where a float is expected", v({**good, "basket": 20}, SCHEMA), [], "")
    t.eq("validate out of range", v({**good, "age": -4}, SCHEMA), ["age must be between 18 and 100"], "")
    t.eq("validate reports EVERY problem at once", v({"age": 200, "visits": "lots"}, SCHEMA),
         ["age must be between 18 and 100", "visits must be a number", "missing field: basket"],
         "Check every field in schema order, and keep going after the first problem.")

    h = t.has(m, "handle_request")

    def call(payload, mdl=model):
        out = h(mdl, payload if isinstance(payload, str) else json.dumps(payload), SCHEMA)
        t.ok("handle_request must return a JSON STRING", isinstance(out, str), "return json.dumps({...})")
        return json.loads(out)

    r = call(good)
    want = model.predict_proba(pd.DataFrame([good])[list(SCHEMA)])[0, 1]
    t.eq("a good request: status", r.get("status"), 200, "")
    t.eq("a good request: prediction", r.get("prediction"), int(want >= 0.5), "1 if probability >= 0.5")
    t.near("a good request: probability", r.get("probability"), round(float(want), 3), tol=1e-9,
           tip="round(probability, 3)")

    t.eq("bad JSON", call("{age: 41,"), {"status": 400, "errors": ["invalid JSON"]},
         "json.loads raises ValueError: answer 400.")
    bad = call({"age": -4, "visits": 3, "basket": 22.5})
    t.eq("invalid values", bad, {"status": 422, "errors": ["age must be between 18 and 100"]}, "")

    batch = [good, {"age": 70, "visits": 0, "basket": 5.0}, {"age": 25, "visits": 20, "basket": 90.0}]
    rb = call({"records": batch})
    t.eq("a batch: status", rb.get("status"), 200, "")
    probs = model.predict_proba(pd.DataFrame(batch)[list(SCHEMA)])[:, 1]
    t.eq("a batch: one prediction per record", len(rb.get("predictions", [])), 3, "")
    t.eq("a batch: predictions", [p["prediction"] for p in rb["predictions"]], [int(p >= 0.5) for p in probs], "")
    rbad = call({"records": [good, {"age": 41, "visits": "lots", "basket": 1.0}]})
    t.eq("a batch with a bad record", rbad, {"status": 422, "errors": ["record 2: visits must be a number"]},
         "Prefix batch errors with the record number, counting from 1.")

    t.eq("a server-side failure becomes a clean 500", call(good, _Broken()).get("status"), 500,
         "Wrap everything in try/except: a broken model must not crash the service.")
