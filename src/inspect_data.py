from importlib.metadata import files
from pathlib import Path
import tarfile

Project_DIR = Path(__file__).resolve().parent.parent
Data_DIR = Project_DIR / "data" / "raw" / "daic_woz"


archives = [

file for file in Data_DIR.rglob("*")
if file.is_file() and 
(file.name.endswith(".tar") or 
 file.name.endswith(".tar.gz"))

]


print(f"Found {len(archives)} archives.")

total_transcripts = 0
missing_transcripts = []

for archive in archives:
    print(f"Inspecting archive: {archive}")

    try:
        with tarfile.open(archive, "r:*") as tar:
            files = tar.getnames()

            transcripts = [file for file in files if file.endswith("_Transcript.csv")]
            print(f"{archive.name}: {len(transcripts)} transcript(s).")

            total_transcripts += len(transcripts)

            if len(transcripts) == 0:
                missing_transcripts.append(archive.name)
    except (tarfile.TarError, OSError) as e:
        print(f"Error opening archive {archive.name}: {e}")

                


with tarfile.open(archives[0], "r:*") as tar:

    
   files = tar.getnames()

   transcripts = [file for file in files if file.endswith("_Transcript.csv")
                  
                  ]
   print(f"{archive.name}: {len(transcripts)}  transcript(s).")

   for transcript in transcripts:
       print(transcript)