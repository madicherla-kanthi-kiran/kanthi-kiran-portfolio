"""Fabric defect detection basics with OpenCV: threshold, contours, defect ratio."""
import argparse, json
def analyze(image_path):
    import cv2
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None: raise SystemExit(f"Cannot read {image_path}")
    _, binary = cv2.threshold(img, 0, 255, cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(255 - binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    defects = [c for c in contours if cv2.contourArea(c) > 50]
    ratio = round(100 * sum(cv2.contourArea(c) for c in defects) / img.size, 2)
    return {"defect_regions": len(defects), "defect_area_percent": ratio,
            "quality": "pass" if ratio < 2 else "review"}
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("image"); a = p.parse_args()
    print(json.dumps(analyze(a.image), indent=2))
