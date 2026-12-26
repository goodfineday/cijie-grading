"""v1.65 独立风格留出探针（未参与 v1.65 预设选词，仅用于事后检查）。

这些词表由本项目按现代通用英语学习经验独立挑选（AI 辅助，synthetic=true，human_review=false），
不来自任何官方词表、教材或第三方词库；与 v1.40 四套探针不重叠，也未接入学段预设选词逻辑。
因此它们比原有探针更适合做事后覆盖检查，但仍不是真人或第三方外部效度证据。
"""

from __future__ import annotations

HOLDOUT_PROBES_V165 = {
    "primary_holdout": """
        there more well should think young place look yes set
        keep use woman hard dark during river hold street food
        deep stay game none week minute stone garden piece pass
        island important visit laugh music note dry shoulder thick store
        stick pair storm month station drop post win sail pick
        season oil shake brush hospital paint lazy tomorrow button expensive
    """.split(),
    "junior_holdout": """
        time thought same enough until sure story word general wish
        possible question real wild person human spirit fair follow purpose
        sudden south step battle page reply various group moral mark
        speed enter fit weight queen hunt comfort job cover grand
        trade mistake section coast enjoy problem firm engine level track
        alarm hang wheel medicine roll produce quality score correct candle
        steal guest exact article detail earn print metal grain soap
        boss crash channel coin cash fuel drama tool role chess
    """.split(),
    "academic_holdout": """
        acquaintance assistance consciousness friendship instruction intelligence connection consideration employment examination
        description disappointment expedition conscience possibility protection department discussion distribution observation
        settlement association invitation neighborhood generation responsibility equipment instrument organization arrangement
        performance preparation application characteristic occupation experiment headquarters reflection destruction philosophy
        profession resistance selection enjoyment enterprise hesitation objection attendance conference communication
        investigation management opposition resolution civilization constitution independence indifference temperature distinction
        invention narrative reception privilege threshold comparison inspection institution significance assistant
        assurance continent imitation apparatus establishment inspiration limitation succession supervision certainty
        construction disturbance entertainment multitude appreciation apprehension destination impatience liability production
        residence confession landscape combination complaint execution injustice staircase explosion hospitality
        innocence lighthouse loneliness
    """.split(),
}

HOLDOUT_NOTE = "v1.65 留出探针由 AI 辅助独立挑选，未参与选词；仅作事后方向性覆盖检查，不是官方课标或第三方外部证据。"
