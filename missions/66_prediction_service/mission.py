# CASE 66: The Prediction Service
# The schema maps each field to (type, low, high), for example:
#   {"age": (int, 18, 100), "visits": (int, 0, 60), "basket": (float, 0, 1000)}

import json

import pandas as pd


def validate(record, schema):
    # Return a list of error messages (empty list = valid), checking EVERY field
    # in schema order:
    #   "missing field: age"
    #   "age must be a number"              (strings, booleans, anything not int/float)
    #   "visits must be a whole number"     (an int field given 2.5; 3.0 is fine)
    #   "age must be between 18 and 100"
    pass   # YOUR CODE HERE


def handle_request(model, text, schema):
    # text is a JSON string. Return a JSON STRING:
    #   not valid JSON  -> {"status": 400, "errors": ["invalid JSON"]}
    #   invalid values  -> {"status": 422, "errors": [...]}
    #   one record OK   -> {"status": 200, "prediction": 0 or 1, "probability": rounded to 3 dp}
    #   {"records": [...]} -> validate all (errors prefixed "record 2: ..."), then
    #                      {"status": 200, "predictions": [{"prediction", "probability"}, ...]}
    #   anything unexpected -> {"status": 500, "errors": ["internal error: ..."]}
    # prediction is 1 when model.predict_proba(...)[:, 1] >= 0.5.
    pass   # YOUR CODE HERE
