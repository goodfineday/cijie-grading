"""生成 v1.26 原创语料扩展包：12 篇独立原创英文短文并写入 manifest.tsv。

每篇均为本项目原创（license=ORIGINAL），用于验证「清单 → 哈希/词数审计 → 纳入词频」链路。
用法：
    python scripts/build_original_corpus_pack_v126.py
"""

from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")

TEXTS = {
    "orig_001": ("The Morning Market", """At seven the market lane smells of wet parsley and warm bread. A baker stacks round loaves beside a crate of lemons, while a farmer wipes mud from a bunch of radishes. Near the gate, an older woman sells jam in small glass jars and tells every child which fruit went into each one. The prices are written in chalk on a board that leans against a chair. A tailor pauses with his bicycle to buy two apples, then rides slowly through the crowd. Nothing here is fancy, yet people linger. They compare tomatoes, exchange recipes, and ask about a neighbor who has not come this week. By nine the square is quiet again, and the chalk board is wiped clean for tomorrow."""),
    "orig_002": ("A Room for Quiet Reading", """The reading room opens at ten, and the first visitor is often a student with a heavy bag. She chooses a desk near the window, spreads out three books, and writes notes in a narrow notebook. The librarian reshelves returns without making a sound. Around eleven, a retired mechanic comes in to read the newspaper, and two children whisper over a picture book about whales. No one is asked to buy anything. A sign by the door says that silence is a shared courtesy. When the afternoon light reaches the back wall, the student closes her books, nods to the librarian, and leaves. The room keeps its calm as if it had been saved for the next person who needs it."""),
    "orig_003": ("Low Tide at the Rock Pool", """At low tide the harbor wall shows a small pool full of life. Green seaweed hangs over dark stones, and a crab moves sideways into a shadow. A girl with a notebook draws the shells she finds instead of taking them home. Her father points out a tiny fish that waits under a ledge. They count three limpets, one starfish, and a cluster of pale eggs. When the water begins to rise, the pool slowly fills again, and the hidden places disappear under the surface. The girl closes her notebook and says she will return with a friend. On the walk back, the harbor smells of salt and diesel, and gulls call above the fishing boats."""),
    "orig_004": ("The Repair Cafe", """On the first Saturday of each month, neighbors bring broken things to a repair cafe in the old school hall. A lamp with a loose wire, a kettle that will not boil, and a wooden stool with a cracked leg wait on the tables. Volunteers do not promise to fix everything, but they always open the item and explain what they find. A retired electrician shows a teenager how to test a fuse safely. A seamstress replaces a zipper on a winter coat. Visitors pay nothing, though some leave a coin in a jar for spare parts. The idea is simple: repair first, then ask whether something truly needs to be replaced. By four o'clock, most of the items are working again and back in their owners' bags."""),
    "orig_005": ("The Night Train", """The night train leaves the coast at ten and reaches the hills before dawn. A conductor checks tickets with a small flashlight, and the car settles into a rhythm of wheels and whispers. A student sleeps against the window; a nurse reads a thick novel under a weak lamp. At each stop, cold air enters when the doors open, carrying the smell of rain and pine. Around three, the train waits on a siding while a freight train passes. No one complains. In the gentle rocking, strangers become quiet companions. When the sky turns gray, the first ridge appears above the fields, and a child wakes to ask whether the mountains are close."""),
    "orig_006": ("The Seed Library", """The public library has a cabinet of seeds instead of books. Gardeners borrow envelopes of bean, lettuce, and marigold seeds in spring and return a portion of what they grow in autumn. Each envelope has a handwritten note about planting depth and spacing. A volunteer checks that the seeds are dry and labels them by date. The cabinet is not large, but it has taught families to save seeds and share advice. One year a frost ruined many seedlings, and several gardeners brought back nothing. The library kept the cabinet open anyway. The next spring, others donated extra packets so the collection could recover. The lesson was as useful as any harvest: a shared collection depends on patience."""),
    "orig_007": ("Saturday by the River", """On Saturday morning, volunteers gather by the river with gloves and canvas bags. They walk along the bank in small teams, picking up bottles, fishing line, and scraps of plastic caught in the grass. A teacher records what each team finds so the town can compare the numbers next month. The work is not dramatic. Most of the litter is small and half buried. Yet after two hours the bags are surprisingly heavy. A paddler passes in a yellow kayak and waves. When the teams stop for tea, they notice a heron standing in the shallows where the bank is now clear. No one claims the river is fixed. They simply agree to come back in four weeks."""),
    "orig_008": ("The Weather Station on the Hill", """A small weather station stands on the hill above the village. Each morning a technician climbs the path to check the instruments, record the rainfall, and confirm that the solar panel is clean. The numbers go into a shared table that farmers and hikers can read online. Sometimes the wind gauge sticks in frost, and the technician must warm the bearings with her hands. Local teachers bring students to see how temperature and pressure are measured. The station is not impressive from a distance, but its daily record has helped the village understand floods, dry summers, and the slow shift of seasons. Careful repetition, the technician says, is its own kind of discovery."""),
    "orig_009": ("The Community Garden", """Behind the bus depot, a narrow strip of unused ground became a community garden. Neighbors built raised beds from old boards and filled them with soil brought in by cart. One family grows tomatoes, another keeps mint in a pot so it will not spread. A retired carpenter made a bench from a fallen tree, and someone else added a small box for tools. The rules are posted on a board: water your own bed, help with the path, and share what you cannot eat. In August the garden supplies the food bank with baskets of beans and herbs. People who rarely spoke at the bus stop now know each other's names."""),
    "orig_010": ("The Astronomy Club", """The astronomy club meets in the school yard on clear Fridays. Members set up two telescopes and hand out red flashlights so their eyes can adjust to the dark. A retiree explains how to find the North Star, and a student points out a faint cluster through the lens. When clouds cover the sky, the group stays inside and studies star charts. They talk about light pollution and why the town might switch some streetlights to warmer bulbs. The club owns no expensive equipment, only a few sturdy scopes and a shared notebook of observations. On good nights, the meeting ends late, with everyone carrying away the same quiet surprise."""),
    "orig_011": ("The Bicycle Kitchen", """In a converted garage, volunteers teach people how to repair their own bicycles. Racks hold wheels, cables, and boxes of bolts sorted by size. A visitor learns to patch a tube, adjust a brake, and check the chain. The volunteer asks questions instead of taking over the tools. Some bicycles are donated, fixed, and lent to students who cannot afford transport. The garage smells of oil and rubber, and the radio plays softly in the background. At the end of a session, each person tests their bicycle in the lane behind the building. A small success—a brake that grips, a wheel that runs straight—is enough to send them home smiling."""),
    "orig_012": ("The Oral History Group", """A group of teenagers is recording older residents talking about the town. They meet in the back room of the community center with a simple recorder and a list of questions. A woman describes how the river was wider when she was a child. A retired bus driver remembers the routes before the new bridge opened. The students learn to wait through pauses and not interrupt. Later, they edit the recordings into short pieces for the library website, keeping each speaker's own words. The project is not trying to prove one version of history. It aims to keep ordinary voices from disappearing. When the first pieces are posted, the oldest speaker listens twice and says she hardly recognizes her own voice."""),
}


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    text_dir = root / "data" / "own_corpus" / "texts"
    text_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for doc_id, (title, text) in sorted(TEXTS.items()):
        p = text_dir / f"{doc_id}.txt"
        p.write_text(text.strip() + "\n", encoding="utf-8")
        data = p.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        words = len(WORD_RE.findall(data.decode("utf-8")))
        rows.append({
            "doc_id": doc_id,
            "title": title,
            "author": "CiJie Original",
            "year": "2026",
            "license": "ORIGINAL",
            "source_type": "original",
            "file_path": f"{doc_id}.txt",
            "sha256": sha,
            "word_count": str(words),
        })
    manifest = root / "data" / "own_corpus" / "manifest.tsv"
    fields = ["doc_id", "title", "author", "year", "license", "source_type", "file_path", "sha256", "word_count"]
    with manifest.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} original texts, total words={sum(int(r['word_count']) for r in rows)}")


if __name__ == "__main__":
    main()