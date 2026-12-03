# Cognitive Speech Adaptation through Contextual Language and Acoustic Modelling

Lightweight Python pipeline with two modules that work together:

1. **speech_analysis** – Whisper speech-to-text + Librosa analysis of speaking speed, pauses and pitch.
2. **answer_evaluation** – Relevance (TF-IDF), grammar (rule-based) and completeness scoring, with simple personalised feedback.

## Folder structure

```
cognitive_speech_adaptation/
├── speech_analysis/
│   ├── __init__.py
│   └── analyzer.py
├── answer_evaluation/
│   ├── __init__.py
│   ├── evaluator.py
│   └── feedback.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
```
`ffmpeg` must be installed on your system (needed by Whisper).

## Usage

```bash
# Audio input
python main.py --audio answer.wav --question "What is machine learning?" \
  --reference "Machine learning lets computers learn patterns from data" --name Priya

# Text-only (skips speech analysis)
python main.py --text "Machine learning is when computers learn from data." \
  --question "What is machine learning?"
```

## Pipeline

`audio -> Whisper transcript -> acoustic metrics (WPM, pauses, pitch) -> answer scores -> personalised feedback`
