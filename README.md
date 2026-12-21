# OpenUltron ⚡

**Multi-runtime, local-first AI agent platform & desktop suite.**

Run autonomous assistants, coding companions, scheduled monitors, and multi-model workflows across **Rust**, **Python**, and **React/Tauri**—with zero-cost local inference via Ollama, `llama.cpp`, vLLM, or SGLang.

---

## ✨ Key Features

* **Modular Rust Engine (`rust/crates/`):** High-performance crates for hardware detection and core types (`ultron-core`), unified inference adapters (`ultron-engine` for Ollama, `llama.cpp`, vLLM, SGLang, and OpenAI-compatible APIs), agent orchestration (`ultron-agents`, `ultron-a2a`), and adaptive routing (`ultron-learning`).
* **Desktop & Web Suite (`frontend/`, `desktop/`):** React/TypeScript UI packaged with Tauri, featuring a command palette, approval gates, trace/energy dashboards, and local runtime helpers.
* **Ready-to-Use Profiles (`configs/ultron/`, `examples/`):** Pre-configured TOML profiles for chat, coding, deep research, morning digests, and scheduled ops, alongside example scripts (browser assistant, code companion, messaging hub, security scanner, multi-model router).
* **Zero-Cost Local-First Overlay:** Pair with `openultron-free-bundle.zip` for tiered local model routing (`fast` / `default` / `reasoning`) backed by a SQLite WAL ledger, strict approval gates, and disabled external telemetry.
* **Production Deployment (`deploy/`):** Ships with CPU/NVIDIA/ROCm/sandbox Dockerfiles, `systemd` and `launchd` units, and native Windows PowerShell installers.

---

## 🗂️ Repository Layout

```text
OpenUltron-main/
├── rust/crates/          # ultron-core, ultron-engine, ultron-agents, ultron-a2a, ultron-learning
├── frontend/             # React/TypeScript UI & Tauri desktop shell
├── desktop/              # Native desktop packaging & overlay assets
├── configs/ultron/       # TOML configs, persona prompts & workflow examples
├── examples/             # Browser assistant, code companion, deep research, messaging hub
├── deploy/               # Dockerfiles (CPU/GPU/sandbox), systemd, launchd, Windows scripts
└── docs/                 # Architecture, deployment, learning & user guides
```

---

## 🚀 Quickstart (Free Local-First Stack)

### 1. Extract Both Archives
Extract `OpenUltron-main.zip` and `openultron-free-bundle.zip` into the same workspace directory.

### 2. Start Local Ollama & Tiered Router
```bash
docker compose -f openultron-free-overlay/docker-compose.free.yml up -d
```
This launches:
* **Ollama** on `http://127.0.0.1:11434`
* **Free Tiered Router (`ultron_free_router.py`)** on `http://127.0.0.1:8790` with SQLite WAL logging

### 3. Run the Doctor Check
Verify your local toolchain (`python3`, `cargo`, `node`, `docker`), Ollama readiness, router health, and archive integrity:
```bash
python3 openultron-free-overlay/ultron_free_doctor.py --archive OpenUltron-main.zip
```

### 4. Apply the Free Config Override
Copy `openultron-free-overlay/config.free.toml` into `OpenUltron-main/configs/ultron/` (or merge its `[engine]`, `[models]`, `[memory]`, and `[security]` sections) to route all inference locally with telemetry turned off.

---

## 🔀 Testing the Tiered Local Router

```bash
# Check router health & active model tiers
curl -s http://127.0.0.1:8790/health

# Route a reasoning/audit prompt
curl -s -X POST http://127.0.0.1:8790/route \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Audit this multi-step deployment architecture for security issues"}'

# View SQLite WAL routing statistics
curl -s http://127.0.0.1:8790/stats
```

---

## 🛠️ Standard Development

```bash
cd OpenUltron-main

# Build Rust workspace
cd rust && cargo build --release && cd ..

# Run React/TypeScript frontend
cd frontend && npm install && npm run dev
```

---

## 📄 License

See `LICENSE` and `NOTICE` in the repository root for licensing and attribution details.
