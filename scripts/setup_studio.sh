#!/usr/bin/env bash
# Set up $ITW_STUDIO runtime directory from this repository:
#   - Clones CocajolaOffical/town-story-engine @ 709befb
#   - Overlays studio/engine_overlay/town-story-engine
#   - Installs studio/townvid, studio/tools, studio/colab into $ITW_STUDIO
#   - Creates $ITW_STUDIO/.venv and installs core Python dependencies
#   - Downloads headless Blender 4.0.2 (Linux x64 unless --skip-blender is passed)
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ITW_STUDIO="${ITW_STUDIO:-$HOME/itw-studio}"
ITW_OUT_DIR="${ITW_OUT_DIR:-$HOME/itw_out}"
TSE_REPO="https://github.com/CocajolaOffical/town-story-engine.git"
TSE_COMMIT="709befb"
BLENDER_VER="4.0.2"
BLENDER_TAR="blender-${BLENDER_VER}-linux-x64.tar.xz"
BLENDER_URL="https://download.blender.org/release/Blender4.0/${BLENDER_TAR}"

SKIP_BLENDER=0
SKIP_VENV=0
INSTALL_COLAB=0
INSTALL_KAGGLE=0
LOCAL_GPU=0
BOOTSTRAP_ASSETS=0
FORCE_ASSETS=0
for arg in "$@"; do
  case "$arg" in
    --skip-blender) SKIP_BLENDER=1 ;;
    --skip-venv) SKIP_VENV=1 ;;
    --with-colab) INSTALL_COLAB=1 ;;
    --with-kaggle) INSTALL_KAGGLE=1 ;;
    --local-gpu) LOCAL_GPU=1 ;;
    --bootstrap-assets) BOOTSTRAP_ASSETS=1 ;;
    --force) FORCE_ASSETS=1 ;;
    *) echo "Unknown flag: $arg (supported: --skip-blender, --skip-venv, --with-colab, --with-kaggle, --local-gpu, --bootstrap-assets, --force)" >&2; exit 2 ;;
  esac
done

echo "[setup] Repo root : $REPO_ROOT"
echo "[setup] Studio dir: $ITW_STUDIO"
echo "[setup] Out dir   : $ITW_OUT_DIR"

mkdir -p "$ITW_STUDIO" "$ITW_OUT_DIR"

# 1. Clone or sync upstream Town Story Engine at pinned commit 709befb
TSE_DIR="$ITW_STUDIO/town-story-engine"
if [ ! -d "$TSE_DIR/.git" ]; then
  echo "[setup] Cloning upstream town-story-engine..."
  git clone "$TSE_REPO" "$TSE_DIR"
fi
echo "[setup] Checking out pinned upstream commit $TSE_COMMIT..."
git -C "$TSE_DIR" fetch --quiet origin
git -C "$TSE_DIR" checkout --quiet "$TSE_COMMIT"

# 2. Apply our v5 engine overlay cleanly
echo "[setup] Applying studio/engine_overlay/town-story-engine..."
rsync -a \
  --exclude='LICENSE.upstream-MIT' \
  --exclude='assets_sfx_LICENSES.md' \
  "$REPO_ROOT/studio/engine_overlay/town-story-engine/" \
  "$TSE_DIR/"

mkdir -p "$TSE_DIR/assets/sfx"
cp "$REPO_ROOT/studio/engine_overlay/town-story-engine/assets_sfx_LICENSES.md" \
   "$TSE_DIR/assets/sfx/LICENSES.md"
cp "$REPO_ROOT/studio/engine_overlay/town-story-engine/LICENSE.upstream-MIT" \
   "$TSE_DIR/LICENSE"

# 2b. Copy pre-built Forma GLB vault and CC0 JJK assets into $TSE_DIR/assets/
copy_asset_vault() {
  local forma_src="$REPO_ROOT/assets/models_3d/forma"
  local forma_dst="$TSE_DIR/assets/forma"
  if [ -d "$forma_src" ]; then
    mkdir -p "$forma_dst"
    local cp_flags="-p"
    [ "$FORCE_ASSETS" -eq 0 ] && cp_flags="-np"
    local n_glb=0
    shopt -s nullglob
    for f in "$forma_src"/*.glb; do
      cp $cp_flags "$f" "$forma_dst/" 2>/dev/null || true
      n_glb=$((n_glb + 1))
    done
    shopt -u nullglob
    echo "[setup] Synced Forma GLB vault ($n_glb source .glb files) -> $forma_dst"
  else
    echo "[setup] Note: Forma GLB vault not found at $forma_src (skipping)"
  fi

  local jjk_src="$REPO_ROOT/assets/models_3d/cc0_jjk"
  local jjk_dst="$TSE_DIR/assets/cc0_jjk"
  if [ -d "$jjk_src" ]; then
    mkdir -p "$jjk_dst"
    local cp_flags="-p"
    [ "$FORCE_ASSETS" -eq 0 ] && cp_flags="-np"
    shopt -s nullglob
    for f in "$jjk_src"/*; do
      [ -f "$f" ] && cp $cp_flags "$f" "$jjk_dst/" 2>/dev/null || true
    done
    shopt -u nullglob
    echo "[setup] Synced CC0 JJK assets -> $jjk_dst"
  else
    echo "[setup] Note: CC0 JJK assets not found at $jjk_src (skipping)"
  fi

  if [ "$BOOTSTRAP_ASSETS" -eq 1 ]; then
    echo "[setup] Optional CC0 asset bootstrap hints:"
    [ ! -d "$TSE_DIR/assets/fantasy_cc0" ] && echo "  - fantasy_cc0 missing: download CC0 kits into $TSE_DIR/assets/fantasy_cc0"
    [ ! -f "$TSE_DIR/assets/sfx/huss_cc_0.wav" ] && echo "  - huss_cc_0..2.wav missing: download CC BY 4.0 Huss source & run colab/huss_cut.py"
    [ ! -d "$HOME/music_cc0" ] && echo "  - ~/music_cc0 missing: place OpenGameArt CC0 tracks under $HOME/music_cc0"
    echo "  - Regenerate custom GLBs anytime via townvid/shared/build_forma_*.py"
  fi
}
copy_asset_vault

# 3. Sync shared studio modules, tools, episodes, and colab helpers
echo "[setup] Copying studio/townvid, studio/tools, and studio/colab..."
rsync -a "$REPO_ROOT/studio/townvid/" "$ITW_STUDIO/townvid/"
rsync -a "$REPO_ROOT/studio/tools/" "$ITW_STUDIO/tools/"
rsync -a "$REPO_ROOT/studio/colab/" "$ITW_STUDIO/colab/"
chmod +x "$ITW_STUDIO/colab/loops.sh" || true
chmod +x "$ITW_STUDIO/townvid/shared/local_gpu_render.py" "$ITW_STUDIO/townvid/shared/local_gpu_voice.py" 2>/dev/null || true

# 4. Create Python virtualenv and install core CPU/mastering packages
if [ "$SKIP_VENV" -eq 0 ]; then
  if [ ! -x "$ITW_STUDIO/.venv/bin/python" ]; then
    echo "[setup] Creating virtualenv at $ITW_STUDIO/.venv..."
    python3 -m venv "$ITW_STUDIO/.venv"
  fi
  echo "[setup] Installing core Python dependencies into .venv..."
  "$ITW_STUDIO/.venv/bin/pip" install --upgrade pip
  "$ITW_STUDIO/.venv/bin/pip" install \
    numpy scipy pillow opencv-python-headless soundfile \
    pocketsphinx edge-tts faster-whisper librosa
fi

# 4b. Local GPU diagnostics & voice-cloning stack setup (--local-gpu)
if [ "$LOCAL_GPU" -eq 1 ]; then
  echo "[setup] Checking local NVIDIA GPU..."
  if command -v nvidia-smi >/dev/null 2>&1; then
    nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || true
  else
    echo "[setup] WARNING: nvidia-smi not found on PATH. Install NVIDIA drivers for GPU EEVEE/CUDA acceleration."
  fi

  if [ "$SKIP_VENV" -eq 0 ] && [ -x "$ITW_STUDIO/.venv/bin/pip" ]; then
    echo "[setup] Installing optional local-GPU voice dependencies (faster-whisper already included)..."
    echo "[setup] Tip — install CUDA PyTorch matching your driver (example CUDA 12.1):"
    echo "    \"$ITW_STUDIO/.venv/bin/pip\" install torch torchaudio --index-url https://download.pytorch.org/whl/cu121"
    echo "[setup] Tip — install Qwen3-TTS or Chatterbox for local GPU voice cloning:"
    echo "    \"$ITW_STUDIO/.venv/bin/pip\" install qwen-tts"
    echo "    \"$ITW_STUDIO/.venv/bin/pip\" install chatterbox-tts"
    "$ITW_STUDIO/.venv/bin/pip" install --quiet faster-whisper soundfile scipy || true
  else
    echo "[setup] Local GPU Python stack commands:"
    echo "    pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121"
    echo "    pip install faster-whisper qwen-tts   # or: pip install chatterbox-tts"
  fi
fi

# 5. Download Blender 4.0.2 (Linux x64) if not present
BLENDER_DIR="$ITW_STUDIO/blender-${BLENDER_VER}-linux-x64"
if [ "$SKIP_BLENDER" -eq 0 ] && [ -z "${BLENDER_BIN:-}" ] && [ ! -x "$BLENDER_DIR/blender" ]; then
  echo "[setup] Downloading Blender $BLENDER_VER..."
  TMP_BL="/tmp/${BLENDER_TAR}"
  curl -fL "$BLENDER_URL" -o "$TMP_BL"
  tar -xf "$TMP_BL" -C "$ITW_STUDIO"
  rm -f "$TMP_BL"
fi

# 6. Optional google-colab-cli install for Colab T4 GPU path
if [ "$INSTALL_COLAB" -eq 1 ]; then
  if command -v uv >/dev/null 2>&1; then
    echo "[setup] Installing google-colab-cli via uv..."
    uv tool install google-colab-cli || true
  else
    echo "[setup] 'uv' not found; install uv or pip install google-colab-cli manually."
  fi
fi

# 6b. Optional Kaggle CLI/SDK install for free Kaggle GPU (T4 x2) path
chmod +x "$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py" 2>/dev/null || true
if [ "$INSTALL_KAGGLE" -eq 1 ]; then
  mkdir -p -m 700 "$HOME/.kaggle"
  if [ "$SKIP_VENV" -eq 0 ] && [ -x "$ITW_STUDIO/.venv/bin/python" ]; then
    echo "[setup] Installing kaggle>=2.2.5, kagglehub>=1.0.3, and six into .venv..."
    if command -v uv >/dev/null 2>&1; then
      uv pip install --python "$ITW_STUDIO/.venv/bin/python" -U "kaggle>=2.2.5" "kagglehub>=1.0.3" six || true
    else
      "$ITW_STUDIO/.venv/bin/pip" install -U "kaggle>=2.2.5" "kagglehub>=1.0.3" six || true
    fi
  fi
  if command -v uv >/dev/null 2>&1; then
    echo "[setup] Installing global kaggle CLI via uv tool (with six)..."
    uv tool install "kaggle>=2.2.5" --with six --force || true
  elif command -v pipx >/dev/null 2>&1; then
    echo "[setup] Installing global kaggle CLI via pipx..."
    pipx install --force "kaggle>=2.2.5" || true
  else
    echo "[setup] 'uv'/'pipx' not found; run: pip install 'kaggle>=2.2.5' 'kagglehub>=1.0.3' six"
  fi
  echo "[setup] Kaggle auth check: python3 \"$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py\" --check-auth"
fi

BL_SUGGEST="${BLENDER_BIN:-$BLENDER_DIR/blender}"
cat <<EOF

[setup] Complete! Export these variables in your shell (or ~/.bashrc):

  export ITW_STUDIO="$ITW_STUDIO"
  export ITW_OUT_DIR="$ITW_OUT_DIR"
  export BLENDER_BIN="$BL_SUGGEST"

Next checks:
  1. "$ITW_STUDIO/.venv/bin/python" "$REPO_ROOT/scripts/check_env.py"
  2. Local GPU render : python3 "$ITW_STUDIO/townvid/shared/local_gpu_render.py" --help
  3. Local GPU voice  : python3 "$ITW_STUDIO/townvid/shared/local_gpu_voice.py" --help
  4. Kaggle GPU render: python3 "$ITW_STUDIO/townvid/shared/kaggle_gpu_render.py" --check-auth
  5. Download external CC0 kits, CC0 music (~/music_cc0/), and CC BY 4.0 huss WAV (see references/00_quickstart.md)
EOF
