---
license: apache-2.0
language:
- hi
- en
task_categories:
- automatic-speech-recognition
tags:
- speech
- code-switching
- hindi
- code-mixed
pretty_name: Hindi-English Code-Switch ASR Transcripts
---

# Hindi-English Code-Switch ASR Transcripts

Text transcripts and metadata for a large bilingual Hindi-English code-switch ASR training corpus, used to train [Abhisingh-18/hindi-english-codeswitch-asr](https://huggingface.co/Abhisingh-18/hindi-english-codeswitch-asr).

**This release contains transcripts and metadata only — no audio files.** Audio was sourced from multiple corpora and institutions and is not redistributed here.

## Credits

Speech data collection and curation credit: **SPRING Lab, IIT Madras**.

## Contents

| File | Utterances |
|---|---|
| `train.jsonl` | 2,683,431 |
| `dev.jsonl` | 8,738 |

## Format

One JSON object per line:

```json
{
  "key": "utterance_id",
  "audio_filename": "utterance_id.wav",
  "target": "transcript text",
  "language": "hi | en | hi-en",
  "prev_context": "previous utterance's transcript, or empty string"
}
```

- `language`: `hi` = Hindi, `en` = English, `hi-en` = code-switched (mixes both within one utterance)
- `prev_context`: the transcript of the immediately preceding utterance in the same recording, used for training the model's rolling-context conditioning (empty for the first utterance of a recording)
- `audio_filename`: original filename only — the underlying audio is **not** included in this release

## Language Distribution

- Hindi (`hi`): ~1.80M utterances (~4000 hours)
- English (`en`): ~0.76M utterances (~1000 hours)
- Code-switch (`hi-en`): ~0.12M utterances

## License

Apache 2.0 for the transcript/metadata files in this repository. Original audio sources retain their own respective licenses/terms and are not included here.
