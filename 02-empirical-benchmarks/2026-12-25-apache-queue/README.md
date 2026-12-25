# Five Slots for Thirteen Denials

[Article](Medium.md) · [Metrics](results.csv) · [Policy traces](summary.json) · [Queue replay](capacity.json)

![Recall for directory denials and simulated attack events](benchmark_chart.png)

## Reproduction

Extract the package at repository root, preserving the hidden workflow directory. From this study folder on Linux, use Python 3.12, the C or English time locale and fonts-dejavu-core. The recorded run used Pillow 13.0.0. The source is [Loghub Apache](https://github.com/logpai/loghub/tree/master/Apache). Cite the [Loghub paper](https://arxiv.org/abs/2008.06448) and consult upstream terms before redistribution.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export LC_TIME=C
curl -fsSL --retry 3 https://raw.githubusercontent.com/logpai/loghub/master/Apache/Apache_2k.log_structured.csv -o Apache_2k.log_structured.csv
python generate_dataset.py
python -m unittest -v
python run_benchmark.py
python spill.py
python render_visuals.py
```

For offline runs, cache the verified CSV and install dependencies first. The Python reader can also fetch a missing CSV. A digest mismatch stops processing. Review upstream changes before updating the pin. No raw client addresses are distributed. The synthetic generator writes local JSONL using documentation addresses. It makes no network calls.

## Audit notes

The article describes the packaged run. Replays replace metrics and generated visuals. Percentages are stored as fractions. Timings are nanoseconds per batch and will vary. The metric named evasion_rate describes unselected positives. It makes no attribution of intent. The labels are different across sources.

In summary.json, hits follow batch order, offsets are true-positive counts for left rotations 0 through 49 and sweep covers budgets 1 through 15 per 50, rounding up the partial batch. Bootstrap entries are paired percentile endpoints for total hit differences. The simulation uses seed 20261225. The delay list in capacity.json is in service order and excludes non-denials. The capacity calculation uses known counts and is separate from timed ranking.

The root workflow uploads fresh artifacts after relevant pushes or manual dispatch. It has read-only repository permissions. The article uses editorial insertion markers. Map them to cover_article.png, benchmark_chart.png and detection_anim.gif respectively.

## Cover assets

**cover_article.png**  
Alt text — Five Slots for Thirteen Denials above mint and coral waves on a navy grid.  
Caption — Five slots meet a burst of thirteen Apache denials. The waves are illustrative.

**editorial.png**  
Alt text — A red ticket peeks through a stack of navy tickets beside a nearly empty metal channel.  
Caption — Work can accumulate in one queue while another has room. AI-generated editorial illustration.

[COVER_IMAGE_PROMPT]

Wide 16:9 cinematic editorial photograph, close oblique view of a physical operations desk, a dense stream of identical dark blue punched paper tickets stacked along a brushed steel sorting rail. One small vermilion ticket partly buried between the blue layers, another in a parallel nearly empty channel. Restrained teal reflections from server rack activity lights in deep soft focus. Realistic tactile edges, moody natural side light, quiet forensic documentary framing, no writing or digits, no logos, no text, no watermark.
