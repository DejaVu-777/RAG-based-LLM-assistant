from sarvamai import SarvamAI
import os

client = SarvamAI(
    api_subscription_key="sarwam api key",
)


files=os.listdir("audios")

for file in files:
    job = client.speech_to_text_job.create_job(
        model="saaras:v4",
        language_code="en-IN",
        mode="transcribe",
    )
    print(f"Job created: {job.job_id}")

    # Upload the audio file
    job.upload_files(file_paths=[f"audios/{file}"])
    print("File uploaded")

    # Start processing
    job.start()

    # Wait for completion (polls /status)
    status = job.wait_until_complete()
    print(f"Job completed with state: {status.job_state}")

    # Download transcripts (writes JSON outputs to the given directory)
    job.download_outputs(output_dir="./outputs")
    print("Outputs saved to ./outputs")
