"""Personalised feedback generation."""


def generate_feedback(scores, speech=None, name="Learner"):
    """Simple personalised feedback from text scores (+ optional speech metrics)."""
    tips = []
    if scores["relevance"] < 50:
        tips.append("Your answer drifts from the question; start by restating the key idea.")
    elif scores["relevance"] >= 75:
        tips.append("Great job staying on topic.")
    if scores["missing_keywords"]:
        tips.append("Try to cover: " + ", ".join(scores["missing_keywords"]) + ".")
    if scores["grammar_issues"]:
        tips.append("Grammar to review: " + "; ".join(scores["grammar_issues"]) + ".")
    else:
        tips.append("Your grammar looks clean.")
    if scores["completeness"] < 50:
        tips.append("Add more detail or an example to make the answer complete.")

    if speech:
        wpm = speech["speaking_speed_wpm"]
        if wpm > 170:
            tips.append(f"You spoke fast ({wpm} WPM); slow down to ~120-160 WPM.")
        elif 0 < wpm < 100:
            tips.append(f"Your pace is slow ({wpm} WPM); aim for ~120-160 WPM.")
        else:
            tips.append(f"Your speaking pace ({wpm} WPM) is comfortable.")
        if speech["pause_count"] > 8 or speech["longest_pause_sec"] > 2:
            tips.append("Several long pauses detected; plan your points before speaking.")
        if speech["filler_count"] > 3:
            tips.append(f"Reduce filler words (found {speech['filler_count']}).")
        if speech["pitch_variation_hz"] < 20 and speech["pitch_mean_hz"] > 0:
            tips.append("Your pitch is quite flat; vary your tone to sound more engaging.")

    overall = round((scores["relevance"] + scores["grammar"] + scores["completeness"]) / 3, 1)
    return f"{name}, overall score: {overall}/100.\n- " + "\n- ".join(tips)
