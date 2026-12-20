"""Robot Catalog Parquet quickstart — pandas, no key and no authentication (issue #202).

Loads both Parquet files straight from the GitHub Pages URL, filters quadrupeds whose maker
publishes a payload of at least 10 kg, and shows the citation from CITATION.cff.
Run: python3 examples/load.py   (needs pandas and pyarrow)
"""
import io
import urllib.request

import pandas as pd

BASE = "https://htcrefactor.github.io/robot-catalog/data/export/"
get = lambda name: io.BytesIO(urllib.request.urlopen(BASE + name).read())
robots = pd.read_parquet(get("robots.parquet"))
specs = pd.read_parquet(get("robot_specs.parquet"))

heavy = robots[(robots["category"] == "Quadruped") & (robots["payload_kg"] >= 10)]
print(heavy[["id", "name", "manufacturer", "payload_kg"]].sort_values("payload_kg", ascending=False).to_string(index=False))
print(specs[specs["robot_id"] == "boston-dynamics-spot"][["key", "value", "unit", "source_url", "official"]].head().to_string(index=False))

# Cite this dataset (CITATION.cff): Robot Catalog contributors, "Robot Catalog: mobile robot
# specifications", CC BY 4.0 — https://github.com/htcrefactor/robot-catalog/blob/main/CITATION.cff
