# Saved Comparisons

This folder contains original and protected image pairs saved from the iOS app for later testing and comparison.

## File Naming Convention

Images are saved with the following format:
```
YYYYMMDD_HHMMSS_original_METHOD_STRENGTH.jpg
YYYYMMDD_HHMMSS_protected_METHOD_STRENGTH.jpg
```

### Example:
```
20241129_143022_original_composite_high.jpg
20241129_143022_protected_composite_high.jpg
```

## Purpose

These saved pairs allow you to:
- Compare original vs protected images side-by-side
- Test protection effectiveness over time
- Analyze different method/strength combinations
- Build a dataset for evaluation

## Automatic Cleanup

- Files in the `uploads/`, `protected/`, and `temp/` directories are auto-cleaned after 1 hour
- Files in `saved_comparisons/` are **preserved** for your testing needs
- You can manually delete old comparisons when no longer needed

## Usage

When you tap "Save to Backend & Photos" in the iOS app:
1. Both original and protected images are saved here with timestamp
2. The protected image is also saved to your iPhone's photo library
3. You can later use these pairs for testing and comparison

## Testing Ideas

- Compare identity distance between different methods
- Visual quality assessment (PSNR)
- Test against face recognition APIs
- Build training datasets
- Document protection effectiveness

Enjoy testing! 🔬

