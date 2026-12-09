import os
import subprocess

files=os.listdir("videos")
for file in files:
    file_name=file.split("_")[0]
    print(file_name)
    subprocess.run(["ffmpeg", "-i", f"videos/{file}", f"audios/{file_name}.mp3"])
#what actually happened here is first i downloaded some videos from online .These are the videos of Statistics and Data analysis.Then all these video needs to be converted to mp3 just the audio to give this to whisper for transcribition.
