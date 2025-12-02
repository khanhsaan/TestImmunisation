import cv2
import numpy as np
import argparse
import json
import hashlib
import os

# ================================
# CONFIG: AUTO-SAVE DIRECTORY
# ================================
OUTPUT_DIR = "/Users/anthonytran/Desktop/Anti-DeepFake/Frontend"


# ============================================================
# 1. JavaScript-compatible mulberry32 PRNG
# ============================================================
def mulberry32(seed):
    def rng():
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xffffffff
        t = seed
        t = (t ^ (t >> 15)) * (t | 1)
        t &= 0xffffffff
        t ^= t + ((t ^ (t >> 7)) * (t | 61))
        t &= 0xffffffff
        return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296
    return rng


# ============================================================
# 2. Perfectly matching Fisher–Yates block shuffle
# ============================================================
def generate_block_order(blocks, key):
    num_blocks = blocks * blocks

    seed = int(hashlib.sha256(key.encode()).hexdigest(), 16) % (2**32)
    rand = mulberry32(seed)

    arr = list(range(num_blocks))

    for i in range(num_blocks - 1, 0, -1):
        j = int(rand() * (i + 1))
        arr[i], arr[j] = arr[j], arr[i]

    return arr


# ============================================================
# 3. Image loading & resizing
# ============================================================
def load_and_resize(path, size=512):
    img = cv2.imread(path)
    img = cv2.resize(img, (size, size))
    return img


# ============================================================
# 4. Scramble image
# ============================================================
def scramble_image(img, blocks, order):
    h, w, _ = img.shape
    block_size = h // blocks

    scrambled = np.zeros_like(img)
    blocks_list = []

    # Extract original blocks
    for y in range(blocks):
        for x in range(blocks):
            block = img[
                y * block_size:(y + 1) * block_size,
                x * block_size:(x + 1) * block_size
            ]
            blocks_list.append(block)

    # Place blocks at shuffled positions
    for original_idx, scrambled_idx in enumerate(order):
        block = blocks_list[original_idx]

        dstY = scrambled_idx // blocks
        dstX = scrambled_idx % blocks

        scrambled[
            dstY * block_size:(dstY + 1) * block_size,
            dstX * block_size:(dstX + 1) * block_size
        ] = block

    return scrambled


# ============================================================
# 5. Save blockmap JSON
# ============================================================
def save_blockmap(path, blocks, order):
    with open(path, "w") as f:
        json.dump({
            "blocks": blocks,
            "order": order
        }, f, indent=4)


# ============================================================
# 6. Main CLI
# ============================================================
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Input image file")
    parser.add_argument("--blocks", type=int, default=32)
    parser.add_argument("--key", required=True)

    args = parser.parse_args()

    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    img = load_and_resize(args.input)
    order = generate_block_order(args.blocks, args.key)
    scrambled = scramble_image(img, args.blocks, order)

    base_name = os.path.splitext(os.path.basename(args.input))[0]

    out_img = os.path.join(OUTPUT_DIR, f"{base_name}_protected.jpg")
    out_map = os.path.join(OUTPUT_DIR, f"{base_name}_protected.json")

    cv2.imwrite(out_img, scrambled)
    save_blockmap(out_map, args.blocks, order)

    print("===========================================")
    print("✓ Encoded image saved to :", out_img)
    print("✓ Blockmap saved to      :", out_map)
    print("===========================================")
    print("Upload the _protected.jpg anywhere.")
    print("Browser extension will decode automatically.")


if __name__ == "__main__":
    main()
