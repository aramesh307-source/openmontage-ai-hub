"""OpenMontage Kaggle worker skeleton.

This module only validates the queue protocol. It deliberately does not pretend
that a video model is installed. Add and test a model adapter before enabling
actual generation. Store OPENMONTAGE_WORKER_TOKEN in Kaggle Secrets.
"""
import os, time, uuid, requests

API = os.environ.get("OPENMONTAGE_API_URL", "").rstrip("/")
TOKEN = os.environ.get("OPENMONTAGE_WORKER_TOKEN", "")
WORKER_ID = os.environ.get("OPENMONTAGE_WORKER_ID", f"kaggle-{uuid.uuid4().hex[:8]}")
POLL_SECONDS = int(os.environ.get("OPENMONTAGE_POLL_SECONDS", "20"))

def headers():
    if not API or not TOKEN:
        raise RuntimeError("Set OPENMONTAGE_API_URL and OPENMONTAGE_WORKER_TOKEN")
    return {"x-worker-token": TOKEN, "content-type": "application/json"}

def post(path, payload):
    r = requests.post(API + path, json=payload, headers=headers(), timeout=30)
    r.raise_for_status()
    return r.json()

def generate(job):
    """TODO: implement a tested T2V/I2V model adapter for the actual Kaggle GPU.

    Must return a manifest describing local output files. Never return a fake
    success. For now this raises so jobs are not falsely marked completed.
    """
    raise NotImplementedError("No generation model adapter has passed GPU validation yet")

def run_once():
    result = post("/api/worker/claim", {"worker_id": WORKER_ID})
    job = result.get("job")
    if not job:
        return False
    try:
        output = generate(job)
        post(f"/api/worker/jobs/{job['id']}/complete", {"worker_id": WORKER_ID, "manifest": output})
    except Exception as exc:
        post(f"/api/worker/jobs/{job['id']}/fail", {"worker_id": WORKER_ID, "error": str(exc)})
        raise
    return True

if __name__ == "__main__":
    headers()
    print("OpenMontage worker connected. No model adapter is enabled yet.")
    while True:
        try:
            worked = run_once()
            if not worked:
                time.sleep(POLL_SECONDS)
        except NotImplementedError as exc:
            print(exc)
            break
        except Exception as exc:
            print(f"Worker error: {exc}")
            time.sleep(POLL_SECONDS)
