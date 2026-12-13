import pandas as pd
import tarfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRANSCRIPT_DIR = PROJECT_ROOT / "data" / "extracted" / "transcripts"


all_segments = []

for transcript_file in TRANSCRIPT_DIR.glob("*/*_Transcript.csv"):
    df = pd.read_csv(transcript_file)

    df["Duration"] = df["End_Time"] - df["Start_Time"]
    df["participant_id"] = transcript_file.parent.name

    all_segments.append(df)

combined_df = pd.concat(all_segments, ignore_index=True)

suspicious_segments = combined_df[
    combined_df["Duration"] > 300
].copy()

print(f"Total transcript segments: {len(combined_df)}")
print(f"Suspicious segments: {len(suspicious_segments)}")
print(f"Participants affected: {suspicious_segments['participant_id'].nunique()}")

AUDIO_DIR = PROJECT_ROOT / "data" / "raw" / "daic_woz"

for participant_id in suspicious_segments["participant_id"].unique():
    test_archive_path = (AUDIO_DIR / f"{participant_id}_P.tar" / f"{participant_id}_P.tar")
    
    with tarfile.open(test_archive_path, "r") as archive:
        print("first 20 files in participant archive:")
        for i, name in enumerate(archive.getnames()[:20]):
            print(f"  {i + 1}: {name}")

    participant_segments = suspicious_segments[suspicious_segments["participant_id"] == participant_id]

    for _, segment in participant_segments.iterrows():
        start_time = segment["Start_Time"]
        end_time = segment["End_Time"]
        duration = segment["Duration"]

        print(f"Participant: {participant_id}, Exists: {test_archive_path.is_file()}, Start: {start_time}, End: {end_time}, Duration: {duration}")



print("Project root:", PROJECT_ROOT)
print("Audio directory:", AUDIO_DIR)
print("Audio directory exists:", test_archive_path.exists())
print("631 archive path:", AUDIO_DIR / "631_P.tar" / "631_P.tar")
print("wav files for 631:")
# for wav_files in wav_files:
#     print(name)