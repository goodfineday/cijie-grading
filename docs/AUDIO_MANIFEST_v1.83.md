# v1.83 音频生产权属清单

- 清单：`reports/v1.18/audio_manifest_v183.csv` / `.json`，共 600 行（单词 300 + 例句 300）。
- 每行状态：`pending_own_recording_or_buyout_license`；`bundled=false`；`sha256` 为空。
- 0 个随包音频（清单 600 行）；当前朗读仅调用设备本地 `speechSynthesis`，无英文语音时文本降级。
- 权属要求：原创录音（保留录音者授权与时间戳）或书面买断 TTS 许可；不使用来源不明或仅“可检索”的音频。
- 边界：清单是生产与权属计划，不是已交付音频；不宣称音质、不提供语音识别评分。
