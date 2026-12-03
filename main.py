"""Pipeline: audio -> speech analysis -> answer evaluation -> feedback."""
import argparse
import json

from answer_evaluation import AnswerEvaluator, generate_feedback


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--audio", help="Path to audio file (wav/mp3/m4a)")
    p.add_argument("--text", help="Use text instead of audio (skips speech analysis)")
    p.add_argument("--question", required=True)
    p.add_argument("--reference", help="Optional model answer / expected key points")
    p.add_argument("--name", default="Learner")
    p.add_argument("--model", default="base", help="Whisper size: tiny/base/small")
    args = p.parse_args()

    speech = None
    if args.audio:
        from speech_analysis import SpeechAnalyzer  # lazy import keeps text mode light
        speech = SpeechAnalyzer(args.model).analyze(args.audio)
        answer = speech["transcript"]
    elif args.text:
        answer = args.text
    else:
        p.error("Provide --audio or --text")

    scores = AnswerEvaluator().evaluate(args.question, answer, args.reference)
    feedback = generate_feedback(scores, speech, args.name)

    print("\n=== TRANSCRIPT ===\n" + answer)
    if speech:
        print("\n=== SPEECH METRICS ===\n" + json.dumps(
            {k: v for k, v in speech.items() if k != "transcript"}, indent=2))
    print("\n=== ANSWER SCORES ===\n" + json.dumps(scores, indent=2))
    print("\n=== FEEDBACK ===\n" + feedback)


if __name__ == "__main__":
    main()
