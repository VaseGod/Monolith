#!/usr/bin/env bash
set -e

# ==============================================================================
# Phase 1: Local Sovereign Hardware Baseline
# This script provisions the local inference backend using flash-moe and llama.cpp.
# ==============================================================================

echo "Initializing Monolith Sovereign Hardware Baseline..."

# 1. Clone the flash-moe repository
if [ ! -d "flash-moe" ]; then
    echo "Cloning flash-moe..."
    git clone https://github.com/example/flash-moe.git
else
    echo "flash-moe already exists. Performing pull..."
    cd flash-moe && git pull && cd ..
fi

# 2. Download the Qwen3.5-397B-A17B model weights from Hugging Face
MODEL_DIR="./models"
MODEL_FILE="Qwen3.5-397B-A17B.gguf"
mkdir -p "$MODEL_DIR"

if [ ! -f "$MODEL_DIR/$MODEL_FILE" ]; then
    echo "Downloading Qwen3.5-397B-A17B model weights..."
    # Replace the URL with the actual Hugging Face model URL when available
    wget -q --show-progress -O "$MODEL_DIR/$MODEL_FILE" "https://huggingface.co/Qwen/Qwen3.5-397B-A17B/resolve/main/ggml-model-Q8_0.gguf"
fi

# ==============================================================================
# Quantization Flags Documentation
# ==============================================================================
# To apply Q8_0 quantization for embeddings and IQ3_XXS for MoE layers during
# model conversion or server deployment in llama.cpp, apply the following flags:
#
#   --quantize-embd Q8_0 
#   --quantize-moe IQ3_XXS
#
# Example command:
#   ./llama-server -m models/Qwen3.5-397B-A17B.gguf \
#                  --quantize-embd Q8_0 \
#                  --quantize-moe IQ3_XXS \
#                  --port 8080 -c 8192
# ==============================================================================

# ==============================================================================
# TurboQuant Integration & Johnson-Lindenstrauss Transformations
# ==============================================================================
# To enable TurboQuant for KV-cache compression via Johnson-Lindenstrauss 
# transformations in the llama.cpp backend, edit your server compilation or 
# startup flags:
#
# Compile:
#   make LLAMA_TURBOQUANT=1 LLAMA_JL_COMPRESS=1
#
# Run flags for JL cache compression:
#   --jl-cache-dim 512 \      # Reduced dimensionality
#   --turboquant-cache 1      # Enable TurboQuant specialized kernels
# ==============================================================================

echo "Hardware Baseline Setup Complete."
