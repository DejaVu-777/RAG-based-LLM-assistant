file_path = "4_Random Sampling Without Replacement (Finite n Correction).mp3_chunks.json"

with open(file_path, "r") as f:
    content = f.read()

content = content.replace("12", "4")

with open(file_path, "w") as f:
    f.write(content)
