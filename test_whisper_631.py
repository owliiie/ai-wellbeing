
from faster_whisper import WhisperModel

audio_path = "data/temp/audio_checks/657_ending.wav"

print("Loading Whisper model...")

model = WhisperModel(
    "tiny.en",
    device="cuda",
    compute_type="float16"
)

print("Transcribing...")

segments, info = model.transcribe(
    audio_path,
    word_timestamps=True,
    vad_filter=False
)

# Convert generator into a list
segments = list(segments)

print(f"Detected language: {info.language}")
print(f"Total segments: {len(segments)}")

print("\nLast 20 detected segments:\n")

for segment in segments:
    print(f" Start: {segment.start:.2f}s - End: {segment.end:.2f}s: Segment: {segment.text}")	

    print(f"Word object: {segment.words!r}")

if segment.words:

	print(f"Number of words: {len(segment.words)}")
	
	for word in segment.words:
		print(f"{word.word}: "
		f"{word.start:.2f}s - {word.end:.2f}s"
)
