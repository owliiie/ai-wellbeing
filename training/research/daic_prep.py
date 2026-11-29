import pandas as pd
from pathlib import Path
import tarfile
import shutil


Project_DIR = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = Project_DIR / "data" / "extracted" / "transcripts"
Data_DIR = Project_DIR / "data" / "raw" / "daic_woz"

transcript_path = (

    Project_DIR
      / "data"
    / "raw"
    / "daic_woz"
    / "633_P"
    / "633_P"
    / "633_Transcript.csv"
)

archives = [
    file for file in Data_DIR.rglob("*")
    if file.is_file() and (file.name.endswith(".tar") or file.name.endswith(".tar.gz"))
    
]
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
extracted = 0
skipped = 0
failed = 0


for archive in archives:
    try:
        with tarfile.open(archive, "r:*") as tar:
            files = tar.getnames()
            transcripts = [member for member in tar.getmembers() if member.isfile() and member.name.endswith("_Transcript.csv")]

            if len(transcripts) != 1:
                print(f"Skipped {archive.name}: unexpected number of transcripts ({len(transcripts)}).")
                skipped += 1
                continue

            member = transcripts[0]
            print("Archive:", archive.name)

            filename = Path(member.name).name
            participant_id = filename.split("_")[0]
            file = tar.extractfile(member)

            if not participant_id.isdigit():
                print(f"Skipped {archive.name}: invalid participant ID ({participant_id}).")
                skipped += 1
                continue

            participant_dir = OUTPUT_DIR / participant_id
            destination = participant_dir / filename

            if destination.exists():
                print(f"Skipped {archive.name}: transcript already exists at {destination}.")
                skipped += 1
                continue
            if file is None:
                print(f"Skipped {archive.name}: no transcript found.")
                skipped += 1
                continue
            participant_dir.mkdir(parents=True, exist_ok=True)
            with file, destination.open("wb") as output:
                output.write(file.read())

                print(f"Extracted {participant_id}")
                extracted += 1
    except (tarfile.TarError, OSError) as e:
        print(f"Error occurred while processing {archive.name}: {e}")
        failed += 1


source_633 = Data_DIR / "633_P" / "633_P" / "633_Transcript.csv"
destination_633 = OUTPUT_DIR / "633" / "633_Transcript.csv"

if source_633.exists():
    if not destination_633.exists():
        destination_633.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source_633, destination_633)
        print(f"Copied 633 transcript to {destination_633}.")
    else:
        print(f"Partiicipant 633 transcript already exists at {destination_633}.")
else:
    print(f"Source transcript for participant 633 not found at {source_633}.")

print(f"Found {len(archives)} archives.")
print(f"Extracted {extracted} transcripts.")
print(f"Skipped {skipped} archives.")
print(f"Failed {failed} archives.")

extracted_files = list(OUTPUT_DIR.rglob("*_Transcript.csv"))
print(f"Total extracted transcript files:", {len(extracted_files)})

if extracted_files:
    test_df = pd.read_csv(extracted_files[0])
    print("Sample DataFrame:")
    print(test_df.head())
  
    print("Files", extracted_files[0].name)
    print("Rows:", len(test_df))
    print("Columns:", test_df.columns.tolist())

# validation

total_files = 0
total_rows = 0

missing_values = 0
duplicate_rows = 0
invalid_timestamps = 0
invalid_confidence = 0
empty_text = 0
confident_scores = []

extracted_files = list(OUTPUT_DIR.rglob("*_Transcript.csv"))

print("\n Validating extracted transcript files...")

for transcript in extracted_files:
    df = pd.read_csv(transcript)
    total_files += 1
    total_rows += len(df)
    missing_values += df.isnull().sum().sum()
    duplicate_rows += df.duplicated().sum()
    invalid_timestamps += (df["End_Time"] < df["Start_Time"]).sum()
    invalid_confidence +=(((df["Confidence"] < 0) | (df["Confidence"] > 1)).sum())
    empty_text += df["Text"].str.strip().eq("").sum()
    confident_scores.extend(df["Confidence"].tolist())



print(f"Checking participant {transcript.parent.name} transcript: {transcript.name}")
print("\n Validation progress:")
print("Files checked:", total_files)
print("Rows checked:", total_rows)
print("Missing values", missing_values)
print("Duplicate rows", duplicate_rows)
print("Invalid timestamp:", invalid_timestamps)
print("Invalid confidence scores:", invalid_confidence)
print("Empty transcript entries:", empty_text)

confident_series = pd.Series(confident_scores)
print("Confident stats:")
print(confident_series.describe())

print("low confidence segments:")
for threshold in [0.5, 0.6, 0.7, 0.8]:
    count = (confident_series < threshold).sum()
    percentage = (count / len(confident_series)) * 100
    print(f"Below{threshold}:"
          
           f"{count} segments ({percentage:.2f}%)"
    )

participant_confidence = []
for transcript in extracted_files:
    df = pd.read_csv(transcript)

    participant_confidence.append({
        "participant_id":" transcript.parent.name",
        "mean_confidence": df["Confidence"].mean(),
        "min_confidence": df["Confidence"].min(),
        "segments": len(df),
        "below_0_7": (df["Confidence"] < 0.7).sum(),
        "below_0_7_percent": (df["Confidence"] < 0.7).mean() * 100
    })

    confidence_df = pd.DataFrame(participant_confidence)

    print("Lowest confidence participants:")
    print(confidence_df.sort_values("mean_confidence").head(10).to_string(index=False)
    
    )

    participant_id = "663"
    participant_file = OUTPUT_DIR / participant_id / f"{participant_id}_Transcript.csv"
    df = pd.read_csv(participant_file)
    low_confidence = df[df["Confidence"] < 0.7]
    print("Low confidence for participat", participant_id)

    print(low_confidence[["Start_Time", "End_Time", "Text", "Confidence"]].sort_values("Confidence").to_string(index=False))

    df["Duration"] = df["End_Time"] - df["Start_Time"]
    print("Participant 663 duration status:")
    print(df["Duration"].describe())
    print("Confidence vs duration:")

    print(df[["Duration", "Confidence"]].corr()
    
    )

participant_correlations = []

for transcript in extracted_files:
    df = pd.read_csv(transcript)

    df["Duration"] = df["End_Time"] - df["Start_Time"]
    correlation = df["Duration"].corr(df["Confidence"])

    participant_correlations.append({
        "participant_id": transcript.parent.name,
        "correlation": correlation,
        "segments": len(df),
    })

correlation_df = pd.DataFrame(participant_correlations)
print("Participant duration-confidence correlations:")
print(correlation_df.sort_values("correlation", na_position="last").to_string(index=False))

print("overall average correlation:")
print(correlation_df["correlation"].mean())

all_segments = []

for transcript in extracted_files:
    df = pd.read_csv(transcript)

    df["Duration"] = df["End_Time"] - df["Start_Time"]
    df["participant_id"] = transcript.parent.name

    all_segments.append(df[["Duration", "Confidence", "participant_id"]])

combined_df = pd.concat(all_segments, ignore_index=True)

print("Overall segment-level correlation:")
print(combined_df[["Duration", "Confidence"]].corr()

)

print("Total segments analysed:", len(combined_df))
print("Total participants:", combined_df["participant_id"].nunique())

# within participation analysis

combined_df["Duration_centered"] = (
    combined_df["Duration"]
    - combined_df.groupby("participant_id")["Duration"].transform("mean")

)

combined_df["Confidence_centered"] = (
    combined_df["Confidence"]
    - combined_df.groupby("participant_id")["Confidence"].transform("mean")

)

within_correlation = combined_df[["Duration_centered", "Confidence_centered"]].corr()

print("Within participant correlation:")
print(within_correlation)

participant_means = combined_df.groupby("participant_id")[["Duration", "Confidence"]].mean()

between_correlation = participant_means.corr()

print("Between participant correlation")
print(between_correlation)

print("Participant mean statistics:")

print(participant_means.describe())
print("Participants with longest average segments: ")

print(participant_means.sort_values("Duration", ascending=False).head(10)

)

print("Participants with lowest average confidence:")
print(participant_means.sort_values("Confidence").head(10)
      
      )

participant_id = "657"


participant_file = (
    
    OUTPUT_DIR / participant_id / f"{participant_id}_Transcript.csv"
)
df = pd.read_csv(participant_file)
df["Duration"] = df["End_Time"] - df["Start_Time"]

print("Participants statistics:")