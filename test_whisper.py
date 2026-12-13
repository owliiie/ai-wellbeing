from faster_whisper import WhisperModel

print("Loading Whisper model...")

model = WhisperModel(
"tiny.en",
device = "cuda",
compute_type="float16"
)

print("Model loaded successfully")
