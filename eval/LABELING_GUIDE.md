# How to label eval/data/eval.jsonl

One JSON object per line: `{"id": 1, "question": "...", "gold": "...", "type": "number|text|not_in_data", "hard": false}`.

1. Write the gold answer **before** running any model, and only from the data: open the CSVs in `data/raw/` or run your own SQL on `data/db.sqlite`. Never look at a model's output.
2. `number`: a plain number, no units, no thousands separators (`1234567`, `12.5`). The grader accepts answers within 1%.
3. `text`: the shortest exact string a correct answer must contain, e.g. a station name (`28 May`) or a holiday name. Matching ignores case.
4. `not_in_data`: the data cannot answer the question (e.g. a year or a column we do not have). Write `"gold": "not_in_data"`.
5. `hard: true` if the question needs a JOIN of `metro_trips` and `holidays`, a filter on many conditions, or the answer is not in the data. Otherwise `false`.
6. Ids must stay unique and never be reused: results of different modes are paired by id in `eval/compare.py`.
7. A gold left as `TODO` is graded as wrong, and `eval/run_eval.py` warns how many are left.
