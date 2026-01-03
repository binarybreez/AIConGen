def align_characters_to_words(alignment):
    """
    Converts ElevenLabs character-level timestamps into word-level captions.
    Input: { "characters": ["H", "e", "l", "l", "o", " "], "character_start_times_seconds": [...], ... }
    Output: [{ "word": "Hello", "start": 0.0, "end": 0.5 }, ...]
    """
    characters = alignment['characters']
    starts = alignment['character_start_times_seconds']
    ends = alignment['character_end_times_seconds']

    words = []
    current_word = ""
    word_start = None

    for i, char in enumerate(characters):
        if char == " ":
            # Space detected: End the current word
            if current_word:
                words.append({
                    "word": current_word,
                    "start": word_start,
                    "end": ends[i-1] # End time of the last character
                })
                current_word = ""
                word_start = None
        else:
            # Character detected: Add to current word
            if current_word == "":
                word_start = starts[i] # Start time of the first character
            current_word += char

    # Handle the final word if the string doesn't end with a space
    if current_word:
        words.append({
            "word": current_word,
            "start": word_start,
            "end": ends[-1]
        })

    return words