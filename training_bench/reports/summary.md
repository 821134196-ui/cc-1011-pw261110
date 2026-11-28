# Bench summary

| scenario | rounds | verdicts | evidence-backed | unknown rounds |
|---|---|---|---|---|
| healthy | 30 | {'unknown': 30} | 0 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29] |
| three_kinds | 30 | {'data_path': 10, 'compute': 10, 'comm': 10} | 28 | [] |
| silence | 30 | {'compute': 14, 'barrier': 16} | 14 | [] |
| clock_stress | 16 | {'data_path': 16} | 16 | [] |
| prefetch_reality | 24 | {'data_path': 10, 'compute': 8, 'barrier': 6} | 16 | [] |
