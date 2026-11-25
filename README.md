# OpenMontage AI Hub

A separate, free-first video-generation control plane. This repository does **not** modify the existing `C:\\SHORTFILM\\OpenMontage` project.

## First-release architecture

- **Frontend:** static app hosted on Cloudflare Pages.
- **API:** Cloudflare Worker + D1 for job metadata and queue state.
- **GPU worker:** Kaggle notebook/worker polls the API and runs a selected video model.
- **Output:** generated clips are packaged for download; final MP4 is assembled and stored on the user's Windows PC.
- **Video:** text-to-video and image-to-video are separate engine adapters.
- **Audio:** no voice, TTS, Piper, or other voice model.

## Important constraints

1. Free API/model availability and Kaggle GPU availability are quota-limited; this is not unlimited generation.
2. Model weights and licenses must be checked before enabling a model adapter.
3. The initial scaffold provides job orchestration and a worker contract. It does not claim that a model is already installed or that video generation has passed a GPU test.
4. Final 1080p means a 1920x1080 export. If source clips are lower resolution, export requires upscaling and does not create native 1080p detail.
5. Cloudflare stores job metadata only. Video files are intended to be downloaded and kept locally.

## Repository layout

```
frontend/          Static prompt/job interface
worker/            Cloudflare Worker API and D1 schema
kaggle_worker/     Kaggle polling worker and model adapter contract
local_export/      Windows FFmpeg assembly helper
```

## Local development

### API

Install Wrangler, create a Cloudflare D1 database, apply `worker/schema.sql`, configure secrets, then run:

```bash
cd worker
npm install
npx wrangler dev
```

Required Worker secrets:
- `WORKER_TOKEN`: long random token used by the Kaggle worker.
- `APP_TOKEN`: optional bearer token for private API access during the prototype.

Set D1 binding `DB` in `worker/wrangler.toml`.

### Frontend

Serve `frontend/` with any static web server. Set `API_BASE_URL` in `frontend/config.js` to the deployed Worker URL.

### Kaggle

Open `kaggle_worker/openmontage_worker.ipynb` (to be added in the next milestone) or run `worker.py` in a Kaggle notebook after installing `requirements.txt`. Configure `OPENMONTAGE_API_URL` and `OPENMONTAGE_WORKER_TOKEN` as Kaggle notebook secrets.

## First milestone

1. Deploy API and create D1 database.
2. Create a test job from the frontend.
3. Verify Kaggle worker can claim and update a job.
4. Add and validate one T2V model on the actual assigned Kaggle GPU.
5. Add an I2V adapter only after its model/runtime compatibility is verified.
6. Download generated clips and assemble a 1080p MP4 locally.

No paid API is enabled by default. No voice model is included.
