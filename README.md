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


## Community Wan checkpoint evaluation (experimental)

Candidate evaluated: `NSFW-API/NSFW_Wan_1.3b`, checkpoint `wan_1.3B_exp_e14.safetensors`.

- The community model card identifies it as a Wan 2.1 T2V 1.3B fine-tune and recommends experimental epoch 14 over its older checkpoints.
- The checkpoint file is listed at 2.84 GB. This is download size, **not** runtime VRAM.
- The repository declares `creativeml-openrail-m`. Read and comply with that model license before use or redistribution; do not assume the base Wan Apache-2.0 license replaces the fine-tune license.
- The model card itself reports remaining artifact/temporal-coherence limitations and says it has no built-in safety filters.
- The official Wan 2.1 T2V-1.3B card reports 8.19 GB VRAM for the base model and recommends 480p. This is not a benchmark of the community fine-tune on Tesla T4.
- Kaggle's two T4 cards have separate 14.56 GB VRAM pools. They do not become one 29 GB GPU. Start with GPU 0 only.
- **Compatibility status: NOT GPU-VALIDATED.** A 2.84 GB checkpoint file does not prove the community weights can be loaded into the current Wan code path or that inference fits a T4. The UI therefore lists this engine as experimental/unavailable until a real end-to-end test passes.
- The current Kaggle environment's package versions must also be reconciled before model download/inference; do not blindly install the repository's full requirements file or replace the preinstalled CUDA PyTorch.

Model source: https://huggingface.co/NSFW-API/NSFW_Wan_1.3b
Recommended checkpoint: https://huggingface.co/NSFW-API/NSFW_Wan_1.3b/blob/main/wan_1.3B_exp_e14.safetensors

### Activation gate

Do not enable this engine in production until all checks pass on the actual Kaggle T4 session:
1. Download the single e14 checkpoint and verify SHA-256 against the Hugging Face file metadata.
2. Confirm its tensor keys/shapes match the Wan 2.1 T2V-1.3B transformer expected by the loader; document any conversion.
3. Load on one T4 using FP16 and the supported offload path.
4. Generate and decode a short 480p test clip without OOM or corrupted output.
5. Record peak VRAM, generation time, output dimensions, and model/license revision.

### Safety and usage boundary

This experimental adult-oriented checkpoint must only be used for lawful synthetic adult content. Do not use it to depict minors, sexualize anyone under 18, create non-consensual intimate imagery, or generate intimate/sexual depictions of real people. Do not remove these restrictions when exposing the engine to users.
