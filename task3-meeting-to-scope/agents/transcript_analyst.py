
def analyze_transcript(transcript_text):
    results = {
        "requirements": [],
        "removed_requirements": [],
        "decisions": [],
        "constraints": [],
        "open_questions": [],
        "commitments": []
    }

    for line in transcript_text.splitlines():
        text = line.strip()
        lower = text.lower()

        if not text:
            continue

        # Identify requirements
        if any(word in lower for word in [
            "we need", "we want", "should show",
            "must work", "please add", "need a filter",
            "need a chart", "need a new feature"
        ]):
            results["requirements"].append(text)

        # Identify removed requirements
        elif any(word in lower for word in [
            "no longer need", "remove", "don't need",
            "do not need", "cancel"
        ]):
            results["removed_requirements"].append(text)

        # Identify decisions
        elif any(word in lower for word in [
            "decided", "agreed", "confirmed"
        ]):
            results["decisions"].append(text)

        # Identify constraints
        elif any(word in lower for word in [
            "cannot", "can't", "limited", "constraint",
            "only", "before the next"
        ]):
            results["constraints"].append(text)

        # Identify questions
        if "?" in text:
            results["open_questions"].append(text)

        # Identify commitments
        if any(word in lower for word in [
            "will provide", "will send", "will deliver",
            "responsible for"
        ]):
            results["commitments"].append(text)

    return results
