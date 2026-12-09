#!/usr/bin/env python3
"""
Transcribe one or many MP3s with Sarvam's batch speech-to-text API (saaras:v4).

Fixed version of the snippet you had: create_job() takes keyword arguments,
not job_parameters=dict(...).

Usage
-----
    export SARVAM_API_KEY=sk_...            # never hardcode the key in the file
    pip install sarvamai

    python3 transcribe_batch.py "1_Introduction to Statistics and Data Analysis.mp3"
    python3 transcribe_batch.py ./audio/*.mp3 --output-dir ./outputs
    python3 transcribe_batch.py talk.mp3 --language hi-IN --mode translate
    python3 transcribe_batch.py interview.mp3 --diarize --speakers 2

Notes
-----
* Batch API limits: saaras:v4 only, up to 2 hours per file, 20 files per job.
  More than 20 files are split into several jobs automatically.
* Each result is written as <original-filename>.json into --output-dir.
* Exit codes: 0 ok, 1 usage/setup problem, 2 job failed.
"""

import argparse
import glob
import json
import os
import sys
from pathlib import Path

from sarvamai import SarvamAI

MAX_FILES_PER_JOB = 20
MODES = ["transcribe", "translate", "verbatim", "translit", "codemix"]


def expand(patterns):
    """Expand globs, keep order, drop duplicates."""
    out = []
    for pat in patterns:
        hits = sorted(glob.glob(pat)) or [pat]
        for h in hits:
            if h not in out:
                out.append(h)
    return out


def run_job(client, paths, args):
    job = client.speech_to_text_job.create_job(
        model="saaras:v4",
        mode=args.mode,
        language_code=args.language,
        with_diarization=args.diarize,
        num_speakers=args.speakers,
        timestamp_granularity=args.timestamps,
        keyterms=[t.strip() for t in args.keyterms.split(",") if t.strip()]
        if args.keyterms
        else None,
    )
    print(f"Job created: {job.job_id} ({len(paths)} file(s))")

    job.upload_files(file_paths=paths)
    print("Files uploaded")

    job.start()
    print("Processing... (polling /status)")

    status = job.wait_until_complete(poll_interval=5, timeout=args.timeout)
    state = status.job_state
    print(f"Job state: {state}  "
          f"ok={status.successful_files_count} failed={status.failed_files_count}")

    if state.lower() != "completed" or (status.failed_files_count or 0) > 0:
        print(f"ERROR: job {job.job_id} did not finish cleanly: "
              f"{status.error_message or state}", file=sys.stderr)
        if status.job_details:
            for d in status.job_details:
                print(f"  {d}", file=sys.stderr)
        return False

    job.download_outputs(output_dir=args.output_dir)
    print(f"Outputs saved to {args.output_dir}/")
    return True


def main():
    ap = argparse.ArgumentParser(
        description="Batch-transcribe audio with Sarvam saaras:v4."
    )
    ap.add_argument("files", nargs="+", help="audio paths and/or glob patterns")
    ap.add_argument("--language", default="en-IN",
                    help="e.g. en-IN, hi-IN, ta-IN, or 'unknown' to auto-detect")
    ap.add_argument("--mode", default="transcribe", choices=MODES,
                    help="transcribe (same language) / translate (to English) / "
                         "verbatim / translit / codemix")
    ap.add_argument("--diarize", action="store_true", help="label speakers")
    ap.add_argument("--speakers", type=int, default=None,
                    help="number of speakers, if known (max 20)")
    ap.add_argument("--timestamps", choices=["segment", "word"], default=None,
                    help="add segment- or word-level timings")
    ap.add_argument("--keyterms", default=None,
                    help='rare words/names, comma separated: "KYC,Lonavala"')
    ap.add_argument("--output-dir", default="./outputs")
    ap.add_argument("--timeout", type=int, default=3600,
                    help="seconds to wait per job (default 3600)")
    args = ap.parse_args()

    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        sys.exit("Set the key first:  export SARVAM_API_KEY=sk_...  "
                 "(dashboard.sarvam.ai -> API keys)")

    paths = expand(args.files)
    missing = [p for p in paths if not Path(p).is_file()]
    if missing:
        sys.exit("File not found: " + ", ".join(missing))

    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    client = SarvamAI(api_subscription_key=key)

    ok = True
    for i in range(0, len(paths), MAX_FILES_PER_JOB):
        chunk = paths[i:i + MAX_FILES_PER_JOB]
        if len(paths) > MAX_FILES_PER_JOB:
            print(f"--- batch {i // MAX_FILES_PER_JOB + 1}: {len(chunk)} file(s) ---")
        ok = run_job(client, chunk, args) and ok

    if not ok:
        sys.exit(2)

    # Quick peek at the first transcript, so you see it worked.
    jsons = sorted(Path(args.output_dir).glob("*.json"))
    if jsons:
        try:
            data = json.loads(jsons[0].read_text(encoding="utf-8"))
            text = (data.get("transcript") or "").strip()
            print(f"\nFirst transcript ({jsons[0].name}):")
            print(text[:400] + ("..." if len(text) > 400 else ""))
        except Exception as exc:  # noqa: BLE001
            print(f"(could not preview {jsons[0].name}: {exc})")


if __name__ == "__main__":
    main()
