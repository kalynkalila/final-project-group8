"""
Homogeneous 3x3 matrix geometric transformation engine using NumPy and Pillow.

All transformations operate in standard centered Cartesian coordinates:
- Origin (0, 0) sits at the center of the image canvas.
- +X points right.
- +Y points up (so positive rotation angles rotate counter-clockwise).
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import io
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

TRANSFORMATIONS: List[str] = [
    "Rotation",
    "Scaling",
    "Reflection",
    "Shearing",
    "Translation",
]

REFLECTION_AXES: List[str] = ["X-axis", "Y-axis", "Origin"]

EPS = 1e-10
DEFAULT_BG_RGB: Tuple[int, int, int] = (248, 247, 252)  # LINOVA page background #F8F7FC


@dataclass
class TransformationOutput:
    """Result container for a geometric image transformation."""

    image: Image.Image
    matrix: np.ndarray
    determinant: float
    is_singular: bool
    formula_latex: str
    explanation: str
    corner_mapping: List[Tuple[Tuple[float, float], Tuple[float, float]]]


def _clean_zero(val: float, tol: float = 1e-10) -> float:
    v = float(val)
    return 0.0 if abs(v) < tol else v


def _fmt_num(val: float, decimals: int = 3) -> str:
    v = _clean_zero(val)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    text = f"{v:.{decimals}f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


# ---------------------------------------------------------------------------
# Homogeneous 3x3 Matrix Constructors
# ---------------------------------------------------------------------------

def rotation_matrix(angle_deg: float) -> np.ndarray:
    """Return 3x3 homogeneous counter-clockwise rotation matrix for angle in degrees."""
    theta = math.radians(float(angle_deg))
    c = _clean_zero(math.cos(theta))
    s = _clean_zero(math.sin(theta))
    return np.array(
        [
            [c, -s, 0.0],
            [s, c, 0.0],
            [0.0, 0.0, 1.0],
        ],
        dtype=np.float64,
    )


def scaling_matrix(sx: float, sy: float) -> np.ndarray:
    """Return 3x3 homogeneous scaling matrix."""
    return np.array(
        [
            [_clean_zero(float(sx)), 0.0, 0.0],
            [0.0, _clean_zero(float(sy)), 0.0],
            [0.0, 0.0, 1.0],
        ],
        dtype=np.float64,
    )


def reflection_matrix(axis: str) -> np.ndarray:
    """Return 3x3 homogeneous reflection matrix across 'X-axis', 'Y-axis', or 'Origin'."""
    if axis == "X-axis":
        return np.array([[1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    if axis == "Y-axis":
        return np.array([[-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    if axis == "Origin":
        return np.array([[-1.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    raise ValueError(f"Unsupported reflection axis: {axis}. Choose from {REFLECTION_AXES}.")


def shearing_matrix(shx: float, shy: float) -> np.ndarray:
    """Return 3x3 homogeneous shearing matrix (x' = x + shx*y, y' = shy*x + y)."""
    return np.array(
        [
            [1.0, _clean_zero(float(shx)), 0.0],
            [_clean_zero(float(shy)), 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ],
        dtype=np.float64,
    )


def translation_matrix(tx: float, ty: float) -> np.ndarray:
    """Return 3x3 homogeneous translation matrix (+tx right, +ty up)."""
    return np.array(
        [
            [1.0, 0.0, _clean_zero(float(tx))],
            [0.0, 1.0, _clean_zero(float(ty))],
            [0.0, 0.0, 1.0],
        ],
        dtype=np.float64,
    )


def build_transformation_matrix(
    transformation: str, params: Dict[str, object]
) -> Tuple[np.ndarray, str, str]:
    """
    Build the exact 3x3 homogeneous matrix, symbolic LaTeX formula,
    and concise academic explanation for the selected transformation.
    """
    if transformation == "Rotation":
        angle = float(params.get("angle", 0.0))
        mat = rotation_matrix(angle)
        formula = (
            r"R(\theta) = \begin{bmatrix} "
            r"\cos\theta & -\sin\theta & 0 \\ "
            r"\sin\theta & \cos\theta & 0 \\ "
            r"0 & 0 & 1 \end{bmatrix}"
        )
        explanation = (
            f"Rotates every point counter-clockwise around the image center (0, 0) "
            f"by θ = {_fmt_num(angle, 1)}°. Rotation is orthogonal (det = 1), so lengths and area are preserved."
        )
        return mat, formula, explanation

    if transformation == "Scaling":
        sx = float(params.get("sx", 1.0))
        sy = float(params.get("sy", 1.0))
        mat = scaling_matrix(sx, sy)
        formula = (
            r"S(s_x, s_y) = \begin{bmatrix} "
            r"s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{bmatrix}"
        )
        area_factor = abs(sx * sy)
        explanation = (
            f"Scales coordinates horizontally by sx = {_fmt_num(sx, 2)} and vertically by "
            f"sy = {_fmt_num(sy, 2)}. Image area scales by |det(M)| = {_fmt_num(area_factor, 2)}."
        )
        if sx < 0 or sy < 0:
            explanation += " Negative factors also reflect across the opposite axis."
        return mat, formula, explanation

    if transformation == "Reflection":
        axis = str(params.get("axis", "Y-axis"))
        mat = reflection_matrix(axis)
        if axis == "X-axis":
            formula = r"F_x = \begin{bmatrix} 1 & 0 & 0 \\ 0 & -1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
            explanation = (
                "Reflects across the horizontal X-axis by negating every y-coordinate "
                "(x, y) → (x, −y). Orientation flips (det = −1), while area is preserved."
            )
        elif axis == "Y-axis":
            formula = r"F_y = \begin{bmatrix} -1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
            explanation = (
                "Reflects across the vertical Y-axis by negating every x-coordinate "
                "(x, y) → (−x, y). Orientation flips (det = −1), while area is preserved."
            )
        else:
            formula = r"F_O = \begin{bmatrix} -1 & 0 & 0 \\ 0 & -1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
            explanation = (
                "Reflects through the origin (0, 0) by negating both coordinates "
                "(x, y) → (−x, −y), equivalent to a 180° rotation (det = +1)."
            )
        return mat, formula, explanation

    if transformation == "Shearing":
        shx = float(params.get("shx", 0.0))
        shy = float(params.get("shy", 0.0))
        mat = shearing_matrix(shx, shy)
        formula = (
            r"Sh(sh_x, sh_y) = \begin{bmatrix} "
            r"1 & sh_x & 0 \\ sh_y & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}"
        )
        det = _clean_zero(1.0 - shx * shy)
        explanation = (
            f"Slants coordinates linearly: x' = x + ({_fmt_num(shx, 2)})y and "
            f"y' = ({_fmt_num(shy, 2)})x + y. Determinant is 1 − shx·shy = {_fmt_num(det, 3)}."
        )
        return mat, formula, explanation

    if transformation == "Translation":
        tx = float(params.get("tx", 0.0))
        ty = float(params.get("ty", 0.0))
        mat = translation_matrix(tx, ty)
        formula = (
            r"T(t_x, t_y) = \begin{bmatrix} "
            r"1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{bmatrix}"
        )
        explanation = (
            f"Shifts every pixel by tx = {_fmt_num(tx, 1)} px horizontally (+ right) and "
            f"ty = {_fmt_num(ty, 1)} px vertically (+ up) using homogeneous coordinates "
            "(since translation is affine rather than purely linear in 2D)."
        )
        return mat, formula, explanation

    raise ValueError(f"Unsupported transformation: {transformation}")


def matrix_to_latex(matrix: np.ndarray, decimals: int = 3) -> str:
    """Format a 3x3 matrix into clean LaTeX bmatrix notation."""
    rows = []
    for r in range(matrix.shape[0]):
        row_str = " & ".join(_fmt_num(float(matrix[r, c]), decimals) for c in range(matrix.shape[1]))
        rows.append(row_str)
    return r"\begin{bmatrix} " + r" \\ ".join(rows) + r" \end{bmatrix}"


def transform_points(points_xy: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    """Apply forward homogeneous transformation p' = M @ p to an (N, 2) array of points."""
    pts = np.asarray(points_xy, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[1] != 2:
        raise ValueError(f"points_xy must have shape (N, 2), got {pts.shape}.")
    ones = np.ones((pts.shape[0], 1), dtype=np.float64)
    hom = np.hstack([pts, ones])  # (N, 3)
    transformed = (matrix @ hom.T).T
    return transformed[:, :2] / transformed[:, 2:3]


# ---------------------------------------------------------------------------
# NumPy Inverse-Mapping Image Transformation Engine
# ---------------------------------------------------------------------------

def _bilinear_sample(
    src: np.ndarray,
    src_u: np.ndarray,
    src_v: np.ndarray,
    bg_color: Tuple[int, int, int],
) -> np.ndarray:
    """Sample a source (H, W, 3) uint8 image at float coordinates using bilinear interpolation."""
    h, w, c = src.shape
    out = np.empty((src_u.shape[0], src_u.shape[1], c), dtype=np.uint8)
    out[:, :, 0] = bg_color[0]
    out[:, :, 1] = bg_color[1]
    out[:, :, 2] = bg_color[2]

    # Mask pixels that land strictly inside source image bounds (with safe edge clamping).
    valid = (src_u >= 0.0) & (src_u <= w - 1.0) & (src_v >= 0.0) & (src_v <= h - 1.0)
    if not np.any(valid):
        return out

    u = src_u[valid]
    v = src_v[valid]

    u0 = np.floor(u).astype(np.int32)
    v0 = np.floor(v).astype(np.int32)
    u1 = np.minimum(u0 + 1, w - 1)
    v1 = np.minimum(v0 + 1, h - 1)

    du = (u - u0)[:, None]
    dv = (v - v0)[:, None]

    # Gather 4 surrounding neighbors as float32 for accurate blending.
    p00 = src[v0, u0].astype(np.float32)
    p10 = src[v0, u1].astype(np.float32)
    p01 = src[v1, u0].astype(np.float32)
    p11 = src[v1, u1].astype(np.float32)

    interp = (
        p00 * (1.0 - du) * (1.0 - dv)
        + p10 * du * (1.0 - dv)
        + p01 * (1.0 - du) * dv
        + p11 * du * dv
    )
    out[valid] = np.clip(np.rint(interp), 0, 255).astype(np.uint8)
    return out


def apply_transformation_to_image(
    image: Image.Image,
    matrix: np.ndarray,
    background_rgb: Tuple[int, int, int] = DEFAULT_BG_RGB,
) -> Tuple[Image.Image, bool, List[Tuple[Tuple[float, float], Tuple[float, float]]]]:
    """
    Apply a 3x3 homogeneous matrix transformation to a PIL image using
    NumPy vectorized inverse mapping and bilinear interpolation.

    Maintains identical canvas dimensions and centered Cartesian coordinates.
    Returns (transformed_image, is_singular, corner_mapping).
    """
    rgb_img = image.convert("RGB")
    src = np.asarray(rgb_img, dtype=np.uint8)
    h, w, _ = src.shape

    cx = (w - 1) / 2.0
    cy = (h - 1) / 2.0

    # Compute forward mapping of the 4 image corners in centered Cartesian coordinates.
    corners = np.array(
        [
            [-cx, cy],   # Top-left
            [cx, cy],    # Top-right
            [cx, -cy],   # Bottom-right
            [-cx, -cy],  # Bottom-left
        ],
        dtype=np.float64,
    )
    mapped_corners = transform_points(corners, matrix)
    corner_mapping = [
        ((float(c[0]), float(c[1])), (float(m[0]), float(m[1])))
        for c, m in zip(corners, mapped_corners)
    ]

    det = float(np.linalg.det(matrix[:2, :2]))
    if abs(det) < EPS or abs(float(np.linalg.det(matrix))) < EPS:
        # Singular matrix collapses the 2D image onto a line or point.
        blank = Image.new("RGB", (w, h), background_rgb)
        draw = ImageDraw.Draw(blank)
        # Draw the collapsed outline directly so students visually see rank collapse!
        pts_px = [(float(p[0] + cx), float(cy - p[1])) for p in mapped_corners]
        draw.line(pts_px + [pts_px[0]], fill=(109, 92, 232), width=4)
        for px, py in pts_px:
            draw.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(49, 46, 129))
        return blank, True, corner_mapping

    inv_m = np.linalg.inv(matrix)

    # Destination pixel grid -> centered Cartesian (x', y') with +Y pointing UP.
    u_grid, v_grid = np.meshgrid(
        np.arange(w, dtype=np.float64),
        np.arange(h, dtype=np.float64),
    )
    x_prime = u_grid - cx
    y_prime = cy - v_grid

    # Apply inverse homogeneous transformation M^-1 * [x', y', 1]^T
    denom = inv_m[2, 0] * x_prime + inv_m[2, 1] * y_prime + inv_m[2, 2]
    src_x = (inv_m[0, 0] * x_prime + inv_m[0, 1] * y_prime + inv_m[0, 2]) / denom
    src_y = (inv_m[1, 0] * x_prime + inv_m[1, 1] * y_prime + inv_m[1, 2]) / denom

    # Source Cartesian (x, y) -> source pixel coordinates (u, v)
    src_u = src_x + cx
    src_v = cy - src_y

    transformed_arr = _bilinear_sample(src, src_u, src_v, background_rgb)
    return Image.fromarray(transformed_arr, mode="RGB"), False, corner_mapping


def run_transformation(
    image: Image.Image,
    transformation: str,
    params: Dict[str, object],
) -> TransformationOutput:
    """High-level helper returning the transformed image, matrix, and math metadata."""
    matrix, formula, explanation = build_transformation_matrix(transformation, params)
    det = _clean_zero(float(np.linalg.det(matrix[:2, :2])))
    out_img, is_singular, corner_map = apply_transformation_to_image(image, matrix)
    return TransformationOutput(
        image=out_img,
        matrix=matrix,
        determinant=det,
        is_singular=is_singular,
        formula_latex=formula,
        explanation=explanation,
        corner_mapping=corner_map,
    )


# ---------------------------------------------------------------------------
# Image I/O, Built-in Sample Graphic, & Side-by-Side Coordinate Plot
# ---------------------------------------------------------------------------

def load_uploaded_image(uploaded_file, max_dim: int = 800) -> Image.Image:
    """Safely validate and load an uploaded PNG/JPG image with EXIF fix."""
    try:
        raw_bytes = uploaded_file.getvalue()
        img = Image.open(io.BytesIO(raw_bytes))
        img.load()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError(
            "Invalid or corrupted image file. Please upload a valid PNG or JPG image."
        ) from exc

    img = ImageOps.exif_transpose(img)

    # Composite transparent PNGs onto soft white so reflections/rotations look crisp.
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        img = img.convert("RGB")

    # Keep interactive performance smooth on very large uploads while preserving aspect ratio.
    w, h = img.size
    if max(w, h) > max_dim:
        scale = max_dim / float(max(w, h))
        new_size = (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
        img = img.resize(new_size, Image.Resampling.LANCZOS)

    return img


def create_sample_image(width: int = 440, height: int = 330) -> Image.Image:
    """
    Generate a clean asymmetric geometric test graphic using Pillow so users
    can verify rotation, reflection, shearing, scaling, and translation immediately.
    """
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Subtle lavender grid
    for x in range(0, width, 40):
        draw.line([(x, 0), (x, height)], fill=(237, 233, 254), width=1)
    for y in range(0, height, 40):
        draw.line([(0, y), (width, y)], fill=(237, 233, 254), width=1)

    cx, cy = width // 2, height // 2

    # Outer lavender frame
    draw.rounded_rectangle(
        [44, 42, width - 44, height - 42],
        radius=20,
        fill=(248, 247, 252),
        outline=(167, 139, 250),
        width=3,
    )

    # Asymmetric purple "L" emblem (makes X/Y reflections & rotations unmistakable!)
    draw.rounded_rectangle([92, 74, 140, 252], radius=10, fill=(109, 92, 232))
    draw.rounded_rectangle([92, 206, 250, 252], radius=10, fill=(109, 92, 232))

    # Deep purple triangle marker in upper-right quadrant
    draw.polygon([(256, 86), (344, 128), (272, 168)], fill=(49, 46, 129))

    # Teal directional badge in bottom-right
    draw.ellipse([278, 198, 336, 256], fill=(13, 148, 136))

    # Crisp diagonal orientation arrow
    draw.line([(162, 184), (242, 112)], fill=(167, 139, 250), width=6)
    draw.polygon([(252, 102), (224, 106), (244, 128)], fill=(49, 46, 129))

    # Tiny center dot + orientation label
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(49, 46, 129))
    try:
        font = ImageFont.load_default()
        draw.text((156, 78), "TOP (+Y)", fill=(49, 46, 129), font=font)
        draw.text((310, 174), "+X", fill=(13, 148, 136), font=font)
    except OSError:
        pass

    return img


def build_coordinate_comparison_figure(
    original: Image.Image,
    transformed: Image.Image,
    transformed_title: str,
):
    """Build a crisp side-by-side Matplotlib figure with centered Cartesian axes."""
    import matplotlib.pyplot as plt

    w, h = original.size
    half_w = w / 2.0
    half_h = h / 2.0
    extent = [-half_w, half_w, -half_h, half_h]

    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.6), dpi=120)
    fig.patch.set_facecolor("#FFFFFF")

    panels = [
        (axes[0], original, "Original Image"),
        (axes[1], transformed, transformed_title),
    ]
    for ax, img, title in panels:
        ax.imshow(np.asarray(img), extent=extent, origin="upper")
        ax.axhline(0, color="#6D5CE8", linewidth=0.9, linestyle="--", alpha=0.65)
        ax.axvline(0, color="#6D5CE8", linewidth=0.9, linestyle="--", alpha=0.65)
        ax.set_title(title, fontsize=11.5, fontweight="bold", color="#312E81", pad=10)
        ax.set_xlabel("X (pixels from center)", fontsize=9, color="#858197")
        ax.set_ylabel("Y (pixels from center)", fontsize=9, color="#858197")
        ax.tick_params(colors="#858197", labelsize=8)
        ax.set_aspect("equal")
        for spine in ax.spines.values():
            spine.set_edgecolor("#E2DCF5")
            spine.set_linewidth(1.1)

    fig.tight_layout(pad=1.6)
    return fig


def image_to_png_bytes(image: Image.Image) -> bytes:
    """Encode a PIL image to downloadable PNG bytes."""
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()
