"""Fabric defect detector with pure-Python Sobel, Otsu, BFS components, and optional OpenCV."""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
from collections import deque
from typing import Sequence

_MIN_CONTRAST_RANGE = 30


def _validate_matrix(matrix: Sequence[Sequence[int | float]]) -> list[list[int]]:
    if not isinstance(matrix, Sequence) or isinstance(matrix, (str, bytes)) or len(matrix) == 0:
        raise ValueError("matrix must be a non-empty 2D sequence")
    first_row = matrix[0]
    if not isinstance(first_row, Sequence) or isinstance(first_row, (str, bytes)) or len(first_row) == 0:
        raise ValueError("matrix rows must be non-empty sequences")
    width = len(first_row)
    normalized: list[list[int]] = []
    for row in matrix:
        if not isinstance(row, Sequence) or isinstance(row, (str, bytes)) or len(row) != width:
            raise ValueError("matrix must be rectangular")
        out_row: list[int] = []
        for val in row:
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise ValueError("matrix values must be numeric")
            clamped = max(0, min(255, int(round(val))))
            out_row.append(clamped)
        normalized.append(out_row)
    return normalized


def generate_synthetic_fabric(
    width: int = 128,
    height: int = 128,
    defect_boxes: Sequence[tuple[int, int, int, int]] | None = None,
    seed: int = 42,
) -> list[list[int]]:
    """Generate a synthetic grayscale woven fabric matrix with optional defect boxes."""
    if isinstance(width, bool) or not isinstance(width, int) or width < 8:
        raise ValueError("width must be an integer >= 8")
    if isinstance(height, bool) or not isinstance(height, int) or height < 8:
        raise ValueError("height must be an integer >= 8")

    rng = random.Random(seed)
    matrix: list[list[int]] = []
    for y in range(height):
        row: list[int] = []
        for x in range(width):
            weave = 5 if (x % 4 == 0 or y % 4 == 0) else 0
            noise = rng.randint(-4, 4)
            row.append(max(0, min(255, 200 + weave + noise)))
        matrix.append(row)

    boxes = [(width // 3, height // 3, max(8, width // 8), max(8, height // 8))] if defect_boxes is None else defect_boxes
    for box in boxes:
        if len(box) != 4:
            raise ValueError("Each defect box must be (x, y, w, h)")
        bx, by, bw, bh = box
        for y in range(max(0, by), min(height, by + bh)):
            for x in range(max(0, bx), min(width, bx + bw)):
                matrix[y][x] = max(0, min(255, 40 + rng.randint(-8, 8)))
    return matrix


def sobel_edges(matrix: Sequence[Sequence[int | float]]) -> list[list[float]]:
    """Compute 3x3 Sobel gradient magnitude for each pixel."""
    grid = _validate_matrix(matrix)
    height = len(grid)
    width = len(grid[0])
    edges = [[0.0] * width for _ in range(height)]
    if height < 3 or width < 3:
        return edges

    for y in range(1, height - 1):
        r0, r1, r2 = grid[y - 1], grid[y], grid[y + 1]
        for x in range(1, width - 1):
            gx = (
                -r0[x - 1] + r0[x + 1]
                - 2 * r1[x - 1] + 2 * r1[x + 1]
                - r2[x - 1] + r2[x + 1]
            )
            gy = (
                -r0[x - 1] - 2 * r0[x] - r0[x + 1]
                + r2[x - 1] + 2 * r2[x] + r2[x + 1]
            )
            edges[y][x] = round(math.hypot(gx, gy), 3)
    return edges


def otsu_threshold(matrix: Sequence[Sequence[int | float]]) -> int:
    """Compute Otsu global intensity threshold maximizing between-class variance."""
    grid = _validate_matrix(matrix)
    hist = [0] * 256
    total = 0
    for row in grid:
        for val in row:
            hist[val] += 1
            total += 1

    total_sum = sum(i * hist[i] for i in range(256))
    sum_bg = 0
    weight_bg = 0
    max_var = -1.0
    threshold = 0

    for t in range(256):
        weight_bg += hist[t]
        if weight_bg == 0:
            continue
        weight_fg = total - weight_bg
        if weight_fg == 0:
            break
        sum_bg += t * hist[t]
        mean_bg = sum_bg / weight_bg
        mean_fg = (total_sum - sum_bg) / weight_fg
        var_between = weight_bg * weight_fg * (mean_bg - mean_fg) ** 2
        if var_between > max_var:
            max_var = var_between
            threshold = t

    return threshold


def connected_components(
    binary: Sequence[Sequence[int]],
    min_area: int = 1,
) -> list[dict]:
    """Find 8-connected foreground components in a binary mask using iterative BFS."""
    if isinstance(min_area, bool) or not isinstance(min_area, int) or min_area < 1:
        raise ValueError("min_area must be an integer >= 1")
    if not binary or not binary[0]:
        raise ValueError("binary mask must be non-empty")

    height = len(binary)
    width = len(binary[0])
    visited = [[False] * width for _ in range(height)]
    regions: list[dict] = []
    neighbors = ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1))

    for sy in range(height):
        if len(binary[sy]) != width:
            raise ValueError("binary mask must be rectangular")
        for sx in range(width):
            if not binary[sy][sx] or visited[sy][sx]:
                continue
            queue: deque[tuple[int, int]] = deque([(sx, sy)])
            visited[sy][sx] = True
            area = 0
            sum_x = 0
            sum_y = 0
            min_x = max_x = sx
            min_y = max_y = sy

            while queue:
                cx, cy = queue.popleft()
                area += 1
                sum_x += cx
                sum_y += cy
                if cx < min_x:
                    min_x = cx
                if cx > max_x:
                    max_x = cx
                if cy < min_y:
                    min_y = cy
                if cy > max_y:
                    max_y = cy

                for dx, dy in neighbors:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < width and 0 <= ny < height and not visited[ny][nx] and binary[ny][nx]:
                        visited[ny][nx] = True
                        queue.append((nx, ny))

            if area >= min_area:
                regions.append(
                    {
                        "id": len(regions) + 1,
                        "area": area,
                        "bbox": [min_x, min_y, max_x - min_x + 1, max_y - min_y + 1],
                        "centroid": [round(sum_x / area, 2), round(sum_y / area, 2)],
                    }
                )

    return regions


def inspect_matrix(
    matrix: Sequence[Sequence[int | float]],
    min_area: int | None = None,
    backend: str = "pure-python",
) -> dict:
    """Analyze a grayscale 2D pixel matrix for fabric defects."""
    grid = _validate_matrix(matrix)
    height = len(grid)
    width = len(grid[0])
    total_pixels = width * height

    resolved_min_area = max(8, min(50, total_pixels // 500)) if min_area is None else min_area
    if isinstance(resolved_min_area, bool) or not isinstance(resolved_min_area, int) or resolved_min_area < 1:
        raise ValueError("min_area must be an integer >= 1")

    flat = [val for row in grid for val in row]
    min_val, max_val = min(flat), max(flat)
    thresh = otsu_threshold(grid)

    if max_val - min_val < _MIN_CONTRAST_RANGE:
        binary = [[0] * width for _ in range(height)]
    else:
        binary = [[1 if val <= thresh else 0 for val in row] for row in grid]

    regions = connected_components(binary, min_area=resolved_min_area)
    defect_area = sum(r["area"] for r in regions)
    defect_area_percent = round(100.0 * defect_area / total_pixels, 2)

    edges = sobel_edges(grid)
    strong_edges = sum(1 for row in edges for mag in row if mag > 40.0)
    edge_density = round(100.0 * strong_edges / total_pixels, 2)

    if defect_area_percent < 2.0:
        grade, quality = "A", "pass"
    elif defect_area_percent < 8.0:
        grade, quality = "B", "review"
    else:
        grade, quality = "Reject", "reject"

    return {
        "backend": backend,
        "width": width,
        "height": height,
        "defect_regions": len(regions),
        "defect_area_percent": defect_area_percent,
        "edge_density": edge_density,
        "otsu_threshold": thresh,
        "grade": grade,
        "quality": quality,
        "regions": regions,
    }


def _read_pgm(path: str | os.PathLike[str]) -> list[list[int]]:
    """Parse ASCII (P2) or binary (P5) PGM image into a 2D int matrix."""
    with open(path, "rb") as fh:
        raw = fh.read()

    if len(raw) < 2 or raw[:2] not in (b"P2", b"P5"):
        raise ValueError(f"Unsupported or unreadable image format: {path}")

    magic = raw[:2]
    idx = 2
    tokens: list[bytes] = []
    n = len(raw)
    while len(tokens) < 3 and idx < n:
        ch = raw[idx : idx + 1]
        if ch in b" \t\r\n":
            idx += 1
        elif ch == b"#":
            nl = raw.find(b"\n", idx)
            idx = n if nl == -1 else nl + 1
        else:
            start = idx
            while idx < n and raw[idx : idx + 1] not in b" \t\r\n#":
                idx += 1
            tokens.append(raw[start:idx])

    if len(tokens) < 3:
        raise ValueError(f"Malformed PGM header in {path}")

    width, height, maxval = (int(t) for t in tokens)
    if width <= 0 or height <= 0 or maxval <= 0 or maxval > 65535:
        raise ValueError(f"Invalid PGM dimensions/maxval in {path}")

    if magic == b"P2":
        rest = raw[idx:].decode("ascii", errors="strict")
        cleaned_lines = [line.split("#", 1)[0] for line in rest.splitlines()]
        vals = [int(v) for v in " ".join(cleaned_lines).split()]
        if len(vals) != width * height:
            raise ValueError(f"PGM P2 pixel count mismatch in {path}")
        scale = 255.0 / maxval if maxval != 255 else 1.0
        return [
            [max(0, min(255, int(round(vals[y * width + x] * scale)))) for x in range(width)]
            for y in range(height)
        ]

    # P5: exactly one whitespace byte separates maxval from binary pixel data
    if idx >= n or raw[idx : idx + 1] not in b" \t\r\n":
        raise ValueError(f"Malformed PGM P5 header separator in {path}")
    idx += 1
    expected = width * height * (2 if maxval > 255 else 1)
    pixel_bytes = raw[idx:]
    if len(pixel_bytes) < expected:
        raise ValueError(f"Truncated PGM P5 data in {path}")

    scale = 255.0 / maxval if maxval != 255 else 1.0
    matrix: list[list[int]] = []
    if maxval <= 255:
        for y in range(height):
            offset = y * width
            matrix.append(
                [max(0, min(255, int(round(pixel_bytes[offset + x] * scale)))) for x in range(width)]
            )
    else:
        for y in range(height):
            row: list[int] = []
            for x in range(width):
                pos = (y * width + x) * 2
                val = (pixel_bytes[pos] << 8) | pixel_bytes[pos + 1]
                row.append(max(0, min(255, int(round(val * scale)))))
            matrix.append(row)
    return matrix


def analyze(source: str | os.PathLike[str] | Sequence[Sequence[int | float]], min_area: int | None = None) -> dict:
    """Inspect either a 2D pixel matrix or an image file path for defects."""
    if isinstance(source, Sequence) and not isinstance(source, (str, bytes)):
        return inspect_matrix(source, min_area=min_area, backend="pure-python")

    if not isinstance(source, (str, os.PathLike)):
        raise TypeError("source must be a file path or a 2D pixel matrix")

    path_str = os.fspath(source)
    if not os.path.exists(path_str):
        raise FileNotFoundError(f"Image file not found: {path_str}")

    try:
        import cv2  # type: ignore

        img = cv2.imread(path_str, cv2.IMREAD_GRAYSCALE)
        if img is not None:
            return inspect_matrix(img.tolist(), min_area=min_area, backend="opencv")
    except ImportError:
        pass

    matrix = _read_pgm(path_str)
    return inspect_matrix(matrix, min_area=min_area, backend="pure-python")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fabric defect detection inspector")
    parser.add_argument("image", nargs="?", help="Path to fabric image (or use --synthetic)")
    parser.add_argument("--synthetic", action="store_true", help="Run on generated synthetic fabric")
    parser.add_argument("--min-area", type=int, default=None, help="Minimum defect region area in pixels")
    args = parser.parse_args(argv)

    try:
        if args.synthetic:
            result = analyze(generate_synthetic_fabric(), min_area=args.min_area)
        elif args.image:
            result = analyze(args.image, min_area=args.min_area)
        else:
            parser.error("Provide an image path or --synthetic")
            return 2
    except (FileNotFoundError, ValueError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
