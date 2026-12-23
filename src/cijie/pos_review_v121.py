"""v1.21 词性误标复核（第二批）：继续清理 -ly / -ery / -ent / -ant / -ing 高频误标。

仍为 AI 模拟人工逐词核定的单一主词性；只列高置信常见词。
"""

from __future__ import annotations

from typing import Dict

POS_FIXES_V121: Dict[str, str] = {
    # --- G3/G4 残余 ---
    "clay": "noun", "funding": "noun", "saving": "noun", "setting": "noun",
    "prevent": "verb", "accent": "noun", "bearing": "noun", "healing": "noun",
    "rally": "noun",
    # --- -ly 名词 / 动词 ---
    "assembly": "noun", "butterfly": "noun", "anomaly": "noun", "monopoly": "noun",
    "jelly": "noun", "holly": "noun", "bully": "noun", "folly": "noun",
    "gully": "noun", "comply": "verb", "multiply": "verb",
    # --- -ery / -ry 名词 ---
    "bakery": "noun", "brewery": "noun", "cannery": "noun", "creamery": "noun",
    "crockery": "noun", "cutlery": "noun", "distillery": "noun", "drapery": "noun",
    "eatery": "noun", "finery": "noun", "fishery": "noun", "forgery": "noun",
    "hatchery": "noun", "hosiery": "noun", "hostelry": "noun", "masonry": "noun",
    "pottery": "noun", "scenery": "noun", "slavery": "noun", "commentary": "noun",
    "boundary": "noun", "gameplay": "noun",
    # --- -ent / -ant 名词与动词 ---
    "sergeant": "noun", "infant": "noun", "eggplant": "noun", "component": "noun",
    "continent": "noun", "represent": "verb", "constituent": "noun", "ingredient": "noun",
    "nutrient": "noun", "contestant": "noun", "occupant": "noun", "assailant": "noun",
    "pheasant": "noun", "entrant": "noun", "confidant": "noun", "appellant": "noun",
    "hydrant": "noun", "tyrant": "noun", "descendant": "noun", "covenant": "noun",
    "remnant": "noun", "quadrant": "noun", "defendant": "noun", "informant": "noun",
    "superintendent": "noun", "correspondent": "noun", "precedent": "noun",
    "descent": "noun", "torrent": "noun", "serpent": "noun", "crescent": "noun",
    "gradient": "noun", "convent": "noun", "coefficient": "noun", "ascent": "noun",
    "regent": "noun", "implant": "verb",
    # --- -ing 名词 ---
    "wrestling": "noun", "cycling": "noun", "bowling": "noun", "blessing": "noun",
    "dwelling": "noun", "offspring": "noun", "uprising": "noun", "kidnapping": "noun",
    "filing": "noun", "reasoning": "noun", "boxing": "noun", "dressing": "noun",
    "binding": "noun", "gathering": "noun", "working": "noun", "understanding": "noun",
    "lightning": "noun", "sailing": "noun", "skiing": "noun", "polling": "noun",
    "fundraising": "noun", "recycling": "noun", "surfing": "noun", "undertaking": "noun",
    "misunderstanding": "noun", "greeting": "noun", "swelling": "noun", "pudding": "noun",
    "handwriting": "noun", "fencing": "noun", "weaving": "noun", "zoning": "noun",
    "carving": "noun", "stocking": "noun", "herring": "noun", "lodging": "noun",
    "engraving": "noun", "railing": "noun", "cloning": "noun", "shilling": "noun",
    "earring": "noun", "batting": "noun", "diving": "noun",
}