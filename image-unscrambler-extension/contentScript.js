// ===== Config: must match your Python encoder =====
const BLOCKS = 32;                // --blocks 32
const IMAGE_SUFFIX = "_protected"; // file name contains this
const SEED = 435681395;           // derived from key "demo-key-123"

// ===== Deterministic PRNG (mulberry32) =====
function mulberry32(a) {
  return function() {
    let t = a += 0x6D2B79F5;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Generate the same block order as Python's random.shuffle() with a seeded RNG
function generateBlockOrder(numBlocks, seed) {
  const rand = mulberry32(seed);
  const arr = [];
  for (let i = 0; i < numBlocks; i++) arr.push(i);

  // Fisher–Yates shuffle
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  return arr;
}

const BLOCK_ORDER = generateBlockOrder(BLOCKS * BLOCKS, SEED);

// ===== Core descramble logic using Canvas =====
async function descrambleImageElement(img) {
    try {
      const width = img.naturalWidth;
      const height = img.naturalHeight;
  
      if (width !== height) {
        console.warn("[Unscrambler] Not a square protected image:", img.src);
        return;
      }
  
      const blockSize = width / BLOCKS;
  
      // === NEW: Fetch the image content as a Blob ===
      const response = await fetch(img.src, { mode: "cors" });
      const blob = await response.blob();
      const objectURL = URL.createObjectURL(blob);
  
      // Create an ImageBitmap from the Blob (very fast)
      const bitmap = await createImageBitmap(blob);
  
      // Prepare canvases
      const canvas = document.createElement("canvas");
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d");
  
      const outCanvas = document.createElement("canvas");
      outCanvas.width = width;
      outCanvas.height = height;
      const outCtx = outCanvas.getContext("2d");
  
      // Draw scrambled image from bitmap (NOT tainted)
      ctx.drawImage(bitmap, 0, 0);
  
      // Reverse block shuffle
      for (let originalIndex = 0; originalIndex < BLOCK_ORDER.length; originalIndex++) {
        const scrambledIndex = BLOCK_ORDER[originalIndex];
  
        const srcY = Math.floor(scrambledIndex / BLOCKS);
        const srcX = scrambledIndex % BLOCKS;
  
        const dstY = Math.floor(originalIndex / BLOCKS);
        const dstX = originalIndex % BLOCKS;
  
        outCtx.drawImage(
          canvas,
          srcX * blockSize, srcY * blockSize, blockSize, blockSize,
          dstX * blockSize, dstY * blockSize, blockSize, blockSize
        );
      }
  
      // SAFE to export now
      const decodedURL = outCanvas.toDataURL("image/jpeg");
  
      img.src = decodedURL;
      img.dataset.unscrambled = "true";
  
      console.log("[Unscrambler] Successfully descrambled:", img.src);
  
      // Cleanup
      URL.revokeObjectURL(objectURL);
  
    } catch (err) {
      console.error("[Unscrambler] Failed to descramble image:", err);
    }
  }

// ===== Image detection =====
function isProtectedImage(img) {
  if (img.dataset.unscrambled === "true") return false;
  const src = img.src || "";

  // Simple demo rule: filename contains "_protected"
  return src.includes(IMAGE_SUFFIX);
}

function processAllImages() {
  const imgs = Array.from(document.images);
  imgs.forEach((img) => {
    if (isProtectedImage(img)) {
      descrambleImageElement(img);
    }
  });
}

// Run once on page load
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", processAllImages);
} else {
  processAllImages();
}

// Also observe dynamically added images (single-page apps, infinite scroll, etc.)
const observer = new MutationObserver((mutations) => {
  for (const m of mutations) {
    for (const node of m.addedNodes) {
      if (node.tagName === "IMG") {
        if (isProtectedImage(node)) descrambleImageElement(node);
      } else if (node.querySelectorAll) {
        const imgs = node.querySelectorAll("img");
        imgs.forEach((img) => {
          if (isProtectedImage(img)) descrambleImageElement(img);
        });
      }
    }
  }
});

observer.observe(document.documentElement, {
  childList: true,
  subtree: true
});
