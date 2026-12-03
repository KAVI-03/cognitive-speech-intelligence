"""Answer evaluation - relevance, grammar, completeness."""
import re
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

# (pattern, label, case_sensitive)
GRAMMAR_RULES = [
    (r"\b(he|she|it)\s+(don't|are|have|were)\b", "subject-verb agreement", False),
    (r"\b(I|you|we|they)\s+(is|doesn't|was)\b", "subject-verb agreement", False),
    (r"\b(could|should|would)\s+of\b", "'of' used instead of 'have'", False),
    (r"\bmore\s+(better|worse|faster|easier)\b", "double comparative", False),
    (r"\ba\s+[aeiou]\w+", "'a' before a vowel sound (use 'an')", True),
    (r"\ban\s+[bcdfghjklmnpqrstvwxyz]\w+", "'an' before a consonant sound (use 'a')", True),
    (r"\bi\b(?!')", "lowercase 'i'", True),
    (r"\b(\w+)\s+\1\b", "repeated word", False),
]


def _keywords(text):
    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    return {w for w in words if w not in ENGLISH_STOP_WORDS}


def _contains(answer_words, kw):
    # light stem match: compare first 5 letters
    return any(a.startswith(kw[:5]) or kw.startswith(a[:5]) for a in answer_words)


class AnswerEvaluator:
    def __init__(self, min_words=30):
        self.min_words = min_words

    def evaluate(self, question, answer, reference=None):
        answer = answer.strip()
        words = re.findall(r"[A-Za-z']+", answer)
        sentences = [s for s in re.split(r"[.!?]+", answer) if s.strip()]
        target = reference or question

        # Relevance: TF-IDF cosine similarity + keyword coverage
        keywords = _keywords(target)
        answer_words = _keywords(answer)
        covered = [k for k in keywords if _contains(answer_words, k)]
        missing = sorted(set(keywords) - set(covered))
        coverage = len(covered) / len(keywords) if keywords else 0.0
        try:
            tfidf = TfidfVectorizer(stop_words="english").fit_transform([target, answer])
            cos = float(cosine_similarity(tfidf[0], tfidf[1])[0][0])
        except ValueError:  # empty vocabulary
            cos = 0.0
        relevance = round(min(1.0, 0.5 * cos * 2 + 0.5 * coverage) * 100, 1)

        # Grammar: simple rule checks
        issues = []
        for pattern, label, case_sensitive in GRAMMAR_RULES:
            flags = 0 if case_sensitive else re.IGNORECASE
            if re.search(pattern, answer, flags):
                issues.append(label)
        if answer and answer[-1] not in ".!?":
            issues.append("missing end punctuation")
        if any(s.strip()[0].islower() for s in sentences):
            issues.append("sentence not capitalised")
        grammar = round(max(0, 100 - 15 * len(set(issues))), 1)

        # Completeness: length + coverage of expected points
        length_score = min(len(words) / self.min_words, 1.0)
        completeness = round((0.4 * length_score + 0.6 * coverage) * 100, 1)

        return {
            "relevance": relevance,
            "grammar": grammar,
            "completeness": completeness,
            "grammar_issues": sorted(set(issues)),
            "missing_keywords": missing[:8],
            "word_count": len(words),
        }
