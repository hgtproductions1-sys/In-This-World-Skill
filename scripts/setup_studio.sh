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
for arg in "$@"; do
  case "$arg" in
    --skip-blender) SKIP_BLENDER=1 ;;
    --skip-venv) SKIP_VENV=1 ;;
    --with-colab) INSTALL_COLAB=1 ;;
    *) echo "Unknown flag: $arg (supported: --skip-blender, --skip-venv, --with-colab)" >&2; exit 2 ;;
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

# 3. Sync shared studio modules, tools, episodes, and colab helpers
echo "[setup] Copying studio/townvid, studio/tools, and studio/colab..."
rsync -a "$REPO_ROOT/studio/townvid/" "$ITW_STUDIO/townvid/"
rsync -a "$REPO_ROOT/studio/tools/" "$ITW_STUDIO/tools/"
rsync -a "$REPO_ROOT/studio/colab/" "$ITW_STUDIO/colab/"
chmod +x "$ITW_STUDIO/colab/loops.sh" || true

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

BL_SUGGEST="${BLENDER_BIN:-$BLENDER_DIR/blender}"
cat <<EOF

[setup] Complete! Export these variables in your shell (or ~/.bashrc):

  export ITW_STUDIO="$ITW_STUDIO"
  export ITW_OUT_DIR="$ITW_OUT_DIR"
  export BLENDER_BIN="$BL_SUGGEST"

Next checks:
  1. "$ITW_STUDIO/.venv/bin/python" "$REPO_ROOT/scripts/check_env.py"
  2. Download external CC0 kits, CC0 music (~/music_cc0/), and CC BY 4.0 huss WAV (see references/00_quickstart.md)
EOF
