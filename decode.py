import cv2
import numpy as np
import argparse
import json
import os

def load_image(path):
    """Load scrambled image."""
    return cv2.imread(path)

def load_blockmap(json_path):
    """Load metadata required for reversing block shuffle."""
    with open(json_path, "r") as f:
        meta = json.load(f)
    return meta["blocks"], meta["order"]

def descramble_image(img, blocks, order):
    """
    Reconstruct original image by reversing block shuffling.
    
    order[i] = scrambled position of original block i
    So we need to place block scrambled[j] back to its original position.
    """
    h, w, _ = img.shape
    block_size = h // blocks

    # Prepare list of scrambled blocks in their scrambled order
    scrambled_blocks = []

    for y in range(blocks):
        for x in range(blocks):
            block = img[y*block_size:(y+1)*block_size,
                        x*block_size:(x+1)*block_size]
            scrambled_blocks.append(block)

    # Create output (reconstructed) canvas
    reconstructed = np.zeros_like(img)

    # Reverse the scramble:
    # original[i] was moved to scrambled[order[i]]
    # So scrambled[order[i]] should be moved back to original position i
    for original_index, scrambled_index in enumerate(order):
        # scrambled_index tells us where that block currently IS
        block = scrambled_blocks[scrambled_index]

        target_y = original_index // blocks
        target_x = original_index % blocks

        reconstructed[target_y*block_size:(target_y+1)*block_size,
                      target_x*block_size:(target_x+1)*block_size] = block

    return reconstructed

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scrambled_image", help="Scrambled image file")
    parser.add_argument("blockmap_json", help="Blockmap JSON file")
    args = parser.parse_args()

    img = load_image(args.scrambled_image)
    blocks, order = load_blockmap(args.blockmap_json)

    reconstructed = descramble_image(img, blocks, order)

    base = os.path.splitext(args.scrambled_image)[0]
    out_path = f"{base}_decoded.jpg"

    cv2.imwrite(out_path, reconstructed)
    print("✓ Reconstructed image saved as:", out_path)

if __name__ == "__main__":
    main()
