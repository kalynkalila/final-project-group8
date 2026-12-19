"""
Pure NumPy vector mathematics engine, LaTeX derivation builder,
and interactive 2D/3D Plotly visualization generators for LINOVA.
"""

from dataclasses import dataclass
from typing import Any, List, Optional, Sequence, Tuple
import math
import numpy as np

# Operation names in exact assignment order.
OPERATIONS: List[str] = [
    "Vector Addition",
    "Vector Subtraction",
    "Scalar Multiplication",
    "Dot Product",
    "Cross Product",
    "Vector Magnitude",
    "Angle Between Two Vectors",
    "Vector Projection",
]

# Vector colors harmonious with the LINOVA light palette.
COLOR_A = "#6D5CE8"       # Primary Purple
COLOR_B = "#0D9488"       # Deep Teal (clear contrast with A)
COLOR_RESULT = "#312E81"  # Deep Purple
COLOR_HELPER = "#A78BFA"  # Soft Lavender helper lines
COLOR_GRID = "#EDE9FE"
COLOR_TEXT = "#27243A"
COLOR_MUTED = "#858197"

EPS = 1e-12


@dataclass
class VectorResult:
    """Structured output returned by every vector operation."""

    operation: str
    dimension: int
    result_display: str
    result_secondary: str
    value: Any
    formula_latex: str
    steps_latex: List[str]
    insight: str
    vec_a: np.ndarray
    vec_b: Optional[np.ndarray] = None
    scalar: Optional[float] = None
    result_vector: Optional[np.ndarray] = None


def clean_zero(val: float, tol: float = 1e-12) -> float:
    """Convert tiny floating-point noise / -0.0 to clean 0.0."""
    v = float(val)
    return 0.0 if abs(v) < tol else v


def fmt_num(val: float, decimals: int = 4) -> str:
    """Format a number cleanly without trailing zeros or -0."""
    v = clean_zero(val)
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    formatted = f"{v:.{decimals}f}".rstrip("0").rstrip(".")
    return "0" if formatted == "-0" else formatted


def fmt_vec(vec: np.ndarray, decimals: int = 4) -> str:
    """Format a 2D or 3D vector as '(x, y)' or '(x, y, z)'."""
    return "(" + ", ".join(fmt_num(x, decimals) for x in vec) + ")"


def latex_vec(vec: np.ndarray, decimals: int = 4) -> str:
    """Format a vector as a LaTeX column matrix."""
    entries = r" \\ ".join(fmt_num(x, decimals) for x in vec)
    return rf"\begin{{bmatrix}} {entries} \end{{bmatrix}}"


def latex_signed(val: float) -> str:
    """Wrap negative numbers in parentheses for clean LaTeX expressions."""
    s = fmt_num(val)
    return f"({s})" if val < -EPS else s


def validate_vector(vec: Sequence[float], name: str = "Vector") -> np.ndarray:
    """Validate and convert a sequence into a finite 1D float64 NumPy vector (2D or 3D)."""
    try:
        arr = np.asarray(vec, dtype=np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must contain valid real numbers.") from exc

    if arr.ndim != 1 or arr.size not in (2, 3):
        raise ValueError(f"{name} must be a 2D or 3D vector (got shape {arr.shape}).")

    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite real numbers (no NaN or Infinity).")

    return np.array([clean_zero(v) for v in arr], dtype=np.float64)


def _check_matching_dims(a: np.ndarray, b: np.ndarray) -> None:
    if a.shape != b.shape:
        raise ValueError(
            f"Dimension mismatch: Vector A is {a.size}D while Vector B is {b.size}D."
        )


def vector_addition(a: Sequence[float], b: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    vb = validate_vector(b, "Vector B")
    _check_matching_dims(va, vb)

    res = np.array([clean_zero(x) for x in (va + vb)], dtype=np.float64)
    dim = int(va.size)
    sum_entries = r" \\ ".join(
        f"{fmt_num(x)} + {latex_signed(y)}" for x, y in zip(va, vb)
    )

    return VectorResult(
        operation="Vector Addition",
        dimension=dim,
        result_display=f"A + B = {fmt_vec(res)}",
        result_secondary=f"Magnitude ||A + B|| = {fmt_num(float(np.linalg.norm(res)))}",
        value=res,
        formula_latex=r"\mathbf{A} + \mathbf{B} = \begin{bmatrix} a_i + b_i \end{bmatrix}",
        steps_latex=[
            rf"\mathbf{{A}} + \mathbf{{B}} = {latex_vec(va)} + {latex_vec(vb)}",
            rf"= \begin{{bmatrix}} {sum_entries} \end{{bmatrix}} = {latex_vec(res)}",
        ],
        insight=(
            "Geometrically, A + B follows the parallelogram (tip-to-tail) rule: "
            "placing the tail of B at the tip of A lands at the tip of A + B."
        ),
        vec_a=va,
        vec_b=vb,
        result_vector=res,
    )


def vector_subtraction(a: Sequence[float], b: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    vb = validate_vector(b, "Vector B")
    _check_matching_dims(va, vb)

    res = np.array([clean_zero(x) for x in (va - vb)], dtype=np.float64)
    dim = int(va.size)
    diff_entries = r" \\ ".join(
        f"{fmt_num(x)} - {latex_signed(y)}" for x, y in zip(va, vb)
    )

    return VectorResult(
        operation="Vector Subtraction",
        dimension=dim,
        result_display=f"A − B = {fmt_vec(res)}",
        result_secondary=f"Distance ||A − B|| = {fmt_num(float(np.linalg.norm(res)))}",
        value=res,
        formula_latex=r"\mathbf{A} - \mathbf{B} = \begin{bmatrix} a_i - b_i \end{bmatrix}",
        steps_latex=[
            rf"\mathbf{{A}} - \mathbf{{B}} = {latex_vec(va)} - {latex_vec(vb)}",
            rf"= \begin{{bmatrix}} {diff_entries} \end{{bmatrix}} = {latex_vec(res)}",
        ],
        insight=(
            "Geometrically, A − B equals A + (−B), which is parallel to the arrow "
            "pointing from the tip of B to the tip of A."
        ),
        vec_a=va,
        vec_b=vb,
        result_vector=res,
    )


def scalar_multiplication(a: Sequence[float], scalar: float) -> VectorResult:
    va = validate_vector(a, "Vector A")
    try:
        k = float(scalar)
    except (TypeError, ValueError) as exc:
        raise ValueError("Scalar k must be a valid real number.") from exc
    if not math.isfinite(k):
        raise ValueError("Scalar k must be a finite real number.")
    k = clean_zero(k)

    res = np.array([clean_zero(x) for x in (k * va)], dtype=np.float64)
    dim = int(va.size)
    scaled_entries = r" \\ ".join(rf"{fmt_num(k)} \cdot {latex_signed(x)}" for x in va)

    if abs(k) < EPS:
        direction_note = "Scaling by 0 collapses Vector A to the zero vector."
    elif k < 0:
        direction_note = f"Since k < 0, the direction reverses and length scales by |k| = {fmt_num(abs(k))}."
    else:
        direction_note = f"Since k > 0, the direction stays the same and length scales by {fmt_num(k)}."

    return VectorResult(
        operation="Scalar Multiplication",
        dimension=dim,
        result_display=f"k · A = {fmt_vec(res)}",
        result_secondary=f"||k · A|| = {fmt_num(float(np.linalg.norm(res)))}",
        value=res,
        formula_latex=r"k\mathbf{A} = \begin{bmatrix} k \cdot a_i \end{bmatrix}",
        steps_latex=[
            rf"{fmt_num(k)} \cdot {latex_vec(va)} = \begin{{bmatrix}} {scaled_entries} \end{{bmatrix}}",
            rf"= {latex_vec(res)}",
        ],
        insight=direction_note,
        vec_a=va,
        scalar=k,
        result_vector=res,
    )


def dot_product(a: Sequence[float], b: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    vb = validate_vector(b, "Vector B")
    _check_matching_dims(va, vb)

    val = clean_zero(float(np.dot(va, vb)))
    dim = int(va.size)
    terms = " + ".join(
        rf"{latex_signed(x)}({fmt_num(y)})" for x, y in zip(va, vb)
    )

    na = float(np.linalg.norm(va))
    nb = float(np.linalg.norm(vb))
    if na < EPS or nb < EPS:
        rel_note = "At least one vector is the zero vector, so A · B = 0."
        sec = "Zero vector involved (angle undefined)"
    elif abs(val) < 1e-9:
        rel_note = "Because A · B = 0, Vectors A and B are orthogonal (perpendicular)."
        sec = "Orthogonal vectors (90°)"
    elif val > 0:
        rel_note = "Because A · B > 0, the angle between A and B is acute (< 90°)."
        sec = "Acute angle relationship (A · B > 0)"
    else:
        rel_note = "Because A · B < 0, the angle between A and B is obtuse (> 90°)."
        sec = "Obtuse angle relationship (A · B < 0)"

    return VectorResult(
        operation="Dot Product",
        dimension=dim,
        result_display=f"A · B = {fmt_num(val)}",
        result_secondary=sec,
        value=val,
        formula_latex=r"\mathbf{A} \cdot \mathbf{B} = \sum_{i=1}^{n} a_i b_i = \|\mathbf{A}\|\|\mathbf{B}\|\cos\theta",
        steps_latex=[
            rf"\mathbf{{A}} \cdot \mathbf{{B}} = {terms}",
            rf"= {fmt_num(val)}",
        ],
        insight=rel_note,
        vec_a=va,
        vec_b=vb,
    )


def cross_product(a: Sequence[float], b: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    vb = validate_vector(b, "Vector B")
    if va.size != 3 or vb.size != 3:
        raise ValueError("Cross Product is defined exclusively for 3D vectors (x, y, z).")

    res = np.array([clean_zero(x) for x in np.cross(va, vb)], dtype=np.float64)
    area = clean_zero(float(np.linalg.norm(res)))

    a1, a2, a3 = va
    b1, b2, b3 = vb
    c1 = clean_zero(a2 * b3 - a3 * b2)
    c2 = clean_zero(a3 * b1 - a1 * b3)
    c3 = clean_zero(a1 * b2 - a2 * b1)

    if area < 1e-9:
        insight = (
            "The cross product is the zero vector, meaning A and B are parallel "
            "(collinear) or at least one vector is zero — spanned parallelogram area is 0."
        )
    else:
        insight = (
            f"A × B is perpendicular to both A and B (following the right-hand rule). "
            f"Its length {fmt_num(area)} equals the area of the parallelogram spanned by A and B."
        )

    return VectorResult(
        operation="Cross Product",
        dimension=3,
        result_display=f"A × B = {fmt_vec(res)}",
        result_secondary=f"Parallelogram Area ||A × B|| = {fmt_num(area)}",
        value=res,
        formula_latex=(
            r"\mathbf{A} \times \mathbf{B} = "
            r"\begin{vmatrix} \mathbf{i} & \mathbf{j} & \mathbf{k} \\ "
            r"a_1 & a_2 & a_3 \\ b_1 & b_2 & b_3 \end{vmatrix}"
        ),
        steps_latex=[
            (
                rf"\mathbf{{A}} \times \mathbf{{B}} = "
                rf"\begin{{vmatrix}} \mathbf{{i}} & \mathbf{{j}} & \mathbf{{k}} \\ "
                rf"{fmt_num(a1)} & {fmt_num(a2)} & {fmt_num(a3)} \\ "
                rf"{fmt_num(b1)} & {fmt_num(b2)} & {fmt_num(b3)} \end{{vmatrix}}"
            ),
            (
                rf"= \begin{{bmatrix}} "
                rf"({fmt_num(a2)})({fmt_num(b3)}) - ({fmt_num(a3)})({fmt_num(b2)}) \\ "
                rf"({fmt_num(a3)})({fmt_num(b1)}) - ({fmt_num(a1)})({fmt_num(b3)}) \\ "
                rf"({fmt_num(a1)})({fmt_num(b2)}) - ({fmt_num(a2)})({fmt_num(b1)}) "
                rf"\end{{bmatrix}} = "
                rf"\begin{{bmatrix}} {fmt_num(c1)} \\ {fmt_num(c2)} \\ {fmt_num(c3)} \end{{bmatrix}}"
            ),
        ],
        insight=insight,
        vec_a=va,
        vec_b=vb,
        result_vector=res,
    )


def vector_magnitude(a: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    dim = int(va.size)
    sq_sum = clean_zero(float(np.sum(va * va)))
    mag = clean_zero(float(np.linalg.norm(va)))

    sq_terms = " + ".join(rf"{latex_signed(x)}^2" for x in va)
    if mag < EPS:
        unit_text = "Zero vector has no unit vector."
    else:
        unit_vec = va / mag
        unit_text = f"Unit vector Â = {fmt_vec(unit_vec, 3)}"

    return VectorResult(
        operation="Vector Magnitude",
        dimension=dim,
        result_display=f"||A|| = {fmt_num(mag)}",
        result_secondary=unit_text,
        value=mag,
        formula_latex=r"\|\mathbf{A}\| = \sqrt{\sum_{i=1}^{n} a_i^2}",
        steps_latex=[
            rf"\|\mathbf{{A}}\| = \sqrt{{{sq_terms}}}",
            rf"= \sqrt{{{fmt_num(sq_sum)}}} = {fmt_num(mag)}",
        ],
        insight=(
            "The Euclidean magnitude (L2 norm) measures the straight-line length "
            "from the origin to the tip of Vector A using the Pythagorean theorem."
        ),
        vec_a=va,
    )


def angle_between_vectors(a: Sequence[float], b: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    vb = validate_vector(b, "Vector B")
    _check_matching_dims(va, vb)

    na = float(np.linalg.norm(va))
    nb = float(np.linalg.norm(vb))
    if na < EPS or nb < EPS:
        raise ValueError(
            "Angle is undefined when Vector A or Vector B is the zero vector (division by zero)."
        )

    dot_val = clean_zero(float(np.dot(va, vb)))
    cos_theta = float(np.clip(dot_val / (na * nb), -1.0, 1.0))
    theta_rad = clean_zero(float(np.arccos(cos_theta)))
    theta_deg = clean_zero(float(np.degrees(theta_rad)))

    if abs(theta_deg - 90.0) < 1e-6:
        kind = "Orthogonal (perpendicular)"
    elif theta_deg < 1e-6:
        kind = "Parallel (same direction)"
    elif abs(theta_deg - 180.0) < 1e-6:
        kind = "Anti-parallel (opposite direction)"
    elif theta_deg < 90.0:
        kind = "Acute angle"
    else:
        kind = "Obtuse angle"

    return VectorResult(
        operation="Angle Between Two Vectors",
        dimension=int(va.size),
        result_display=f"θ = {fmt_num(theta_deg, 2)}°",
        result_secondary=f"{fmt_num(theta_rad, 4)} rad  •  {kind}",
        value={"degrees": theta_deg, "radians": theta_rad, "cos_theta": cos_theta},
        formula_latex=r"\theta = \arccos\!\left(\frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|\,\|\mathbf{B}\|}\right)",
        steps_latex=[
            rf"\mathbf{{A}} \cdot \mathbf{{B}} = {fmt_num(dot_val)},\quad \|\mathbf{{A}}\| = {fmt_num(na)},\quad \|\mathbf{{B}}\| = {fmt_num(nb)}",
            rf"\cos\theta = \frac{{{fmt_num(dot_val)}}}{{{fmt_num(na)} \cdot {fmt_num(nb)}}} = {fmt_num(cos_theta, 6)}",
            rf"\theta = \arccos({fmt_num(cos_theta, 6)}) = {fmt_num(theta_rad, 4)}\text{{ rad}} = {fmt_num(theta_deg, 2)}^\circ",
        ],
        insight=(
            f"The interior angle between A and B is {fmt_num(theta_deg, 2)}° ({kind.lower()}). "
            "Values are clamped to [-1, 1] to prevent floating-point domain errors."
        ),
        vec_a=va,
        vec_b=vb,
    )


def vector_projection(a: Sequence[float], b: Sequence[float]) -> VectorResult:
    va = validate_vector(a, "Vector A")
    vb = validate_vector(b, "Vector B")
    _check_matching_dims(va, vb)

    nb_sq = float(np.dot(vb, vb))
    if nb_sq < EPS:
        raise ValueError(
            "Cannot project onto the zero vector B (division by ||B||² = 0 is undefined)."
        )

    dot_val = clean_zero(float(np.dot(va, vb)))
    factor = clean_zero(dot_val / nb_sq)
    proj = np.array([clean_zero(x) for x in (factor * vb)], dtype=np.float64)
    orth = np.array([clean_zero(x) for x in (va - proj)], dtype=np.float64)
    scalar_proj = clean_zero(dot_val / math.sqrt(nb_sq))

    return VectorResult(
        operation="Vector Projection",
        dimension=int(va.size),
        result_display=f"proj_B(A) = {fmt_vec(proj)}",
        result_secondary=f"Scalar projection comp_B(A) = {fmt_num(scalar_proj)}",
        value={
            "projection": proj,
            "scalar_projection": scalar_proj,
            "orthogonal_component": orth,
        },
        formula_latex=r"\operatorname{proj}_{\mathbf{B}}(\mathbf{A}) = \left(\frac{\mathbf{A} \cdot \mathbf{B}}{\mathbf{B} \cdot \mathbf{B}}\right)\mathbf{B}",
        steps_latex=[
            rf"\mathbf{{A}} \cdot \mathbf{{B}} = {fmt_num(dot_val)},\quad \mathbf{{B}} \cdot \mathbf{{B}} = \|\mathbf{{B}}\|^2 = {fmt_num(nb_sq)}",
            rf"\operatorname{{proj}}_{{\mathbf{{B}}}}(\mathbf{{A}}) = \frac{{{fmt_num(dot_val)}}}{{{fmt_num(nb_sq)}}}\,{latex_vec(vb)} = {fmt_num(factor)}\,{latex_vec(vb)}",
            rf"= {latex_vec(proj)}",
        ],
        insight=(
            f"Decomposes A into a parallel part proj_B(A) = {fmt_vec(proj, 3)} along B "
            f"and an orthogonal residual A − proj_B(A) = {fmt_vec(orth, 3)}."
        ),
        vec_a=va,
        vec_b=vb,
        result_vector=proj,
    )


def compute_operation(
    operation: str,
    a: Sequence[float],
    b: Optional[Sequence[float]] = None,
    scalar: Optional[float] = None,
) -> VectorResult:
    """Dispatch any of the 8 required vector operations."""
    if operation == "Vector Addition":
        return vector_addition(a, b if b is not None else [])
    if operation == "Vector Subtraction":
        return vector_subtraction(a, b if b is not None else [])
    if operation == "Scalar Multiplication":
        return scalar_multiplication(a, 1.0 if scalar is None else scalar)
    if operation == "Dot Product":
        return dot_product(a, b if b is not None else [])
    if operation == "Cross Product":
        return cross_product(a, b if b is not None else [])
    if operation == "Vector Magnitude":
        return vector_magnitude(a)
    if operation == "Angle Between Two Vectors":
        return angle_between_vectors(a, b if b is not None else [])
    if operation == "Vector Projection":
        return vector_projection(a, b if b is not None else [])
    raise ValueError(f"Unsupported operation: {operation}")


# ---------------------------------------------------------------------------
# Plotly 2D & 3D Visualization Builders
# ---------------------------------------------------------------------------

def _axis_range(points: List[np.ndarray]) -> Tuple[float, float]:
    """Compute a balanced, readable axis range around plotted vectors."""
    if not points:
        return (-5.0, 5.0)
    stacked = np.vstack(points)
    max_abs = float(np.max(np.abs(stacked)))
    bound = max(2.0, max_abs * 1.25)
    # Round up neatly for clean grid ticks
    bound = math.ceil(bound * 2.0) / 2.0
    return (-bound, bound)


def _angle_arc_points(
    va: np.ndarray, vb: np.ndarray, radius: float, steps: int = 40
) -> Optional[np.ndarray]:
    """Return points tracing the interior angle arc between two non-zero vectors."""
    na = float(np.linalg.norm(va))
    nb = float(np.linalg.norm(vb))
    if na < EPS or nb < EPS:
        return None
    ua = va / na
    ub = vb / nb
    cos_t = float(np.clip(np.dot(ua, ub), -1.0, 1.0))
    theta = float(np.arccos(cos_t))
    if theta < 1e-4:
        return None

    # Handle anti-parallel vectors by picking an arbitrary perpendicular axis.
    if abs(math.pi - theta) < 1e-4:
        if va.size == 2:
            ortho = np.array([-ua[1], ua[0]])
        else:
            ref = np.array([1.0, 0.0, 0.0]) if abs(ua[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
            ortho = np.cross(ua, ref)
            ortho = ortho / np.linalg.norm(ortho)
    else:
        ortho = ub - cos_t * ua
        ortho = ortho / np.linalg.norm(ortho)

    angles = np.linspace(0.0, theta, steps)
    return radius * (np.outer(np.cos(angles), ua) + np.outer(np.sin(angles), ortho))


def build_vector_figure(result: VectorResult):
    """Build an interactive Plotly 2D or 3D figure illustrating the operation."""
    import plotly.graph_objects as go

    if result.dimension == 2:
        return _build_2d_figure(result, go)
    return _build_3d_figure(result, go)


def _build_2d_figure(result: VectorResult, go):
    fig = go.Figure()
    origin = np.array([0.0, 0.0])
    va = result.vec_a
    vb = result.vec_b
    res_v = result.result_vector
    op = result.operation

    points: List[np.ndarray] = [origin, va]
    if vb is not None:
        points.append(vb)
    if res_v is not None:
        points.append(res_v)

    low, high = _axis_range(points)

    def add_vec_2d(
        start: np.ndarray,
        end: np.ndarray,
        name: str,
        color: str,
        width: float = 3.2,
        dash: str = "solid",
        show_arrow: bool = True,
    ) -> None:
        fig.add_trace(
            go.Scatter(
                x=[float(start[0]), float(end[0])],
                y=[float(start[1]), float(end[1])],
                mode="lines+markers",
                name=name,
                line={"color": color, "width": width, "dash": dash},
                marker={"size": [5, 7], "color": color, "opacity": [0.7, 1.0]},
                hovertemplate=f"<b>{name}</b><br>x: %{{x:.3f}}<br>y: %{{y:.3f}}<extra></extra>",
            )
        )
        vec = end - start
        if show_arrow and float(np.linalg.norm(vec)) > EPS:
            fig.add_annotation(
                x=float(end[0]),
                y=float(end[1]),
                ax=float(start[0]),
                ay=float(start[1]),
                xref="x",
                yref="y",
                axref="x",
                ayref="y",
                showarrow=True,
                arrowhead=3,
                arrowsize=1.15,
                arrowwidth=max(1.8, width * 0.72),
                arrowcolor=color,
                text="",
            )

    # Coordinate axes through the origin.
    fig.add_hline(y=0, line_color="#C9C2E8", line_width=1.4)
    fig.add_vline(x=0, line_color="#C9C2E8", line_width=1.4)

    # Operation-specific geometric guides.
    if op == "Vector Addition" and vb is not None and res_v is not None:
        add_vec_2d(va, res_v, "B (shifted)", COLOR_HELPER, width=1.9, dash="dash", show_arrow=False)
        add_vec_2d(vb, res_v, "A (shifted)", COLOR_HELPER, width=1.9, dash="dash", show_arrow=False)
        add_vec_2d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A)
        add_vec_2d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B)
        add_vec_2d(origin, res_v, f"A + B {fmt_vec(res_v, 2)}", COLOR_RESULT, width=3.8)

    elif op == "Vector Subtraction" and vb is not None and res_v is not None:
        add_vec_2d(vb, va, "A − B (from B to A)", COLOR_HELPER, width=2.0, dash="dash")
        add_vec_2d(origin, -vb, f"−B {fmt_vec(-vb, 2)}", "#94A3B8", width=1.7, dash="dot")
        add_vec_2d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A)
        add_vec_2d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B)
        add_vec_2d(origin, res_v, f"A − B {fmt_vec(res_v, 2)}", COLOR_RESULT, width=3.8)

    elif op == "Scalar Multiplication" and res_v is not None:
        add_vec_2d(origin, res_v, f"k·A {fmt_vec(res_v, 2)}", COLOR_RESULT, width=3.8)
        add_vec_2d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A, width=3.0)

    elif op in ("Dot Product", "Angle Between Two Vectors") and vb is not None:
        add_vec_2d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A)
        add_vec_2d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B)
        na, nb = float(np.linalg.norm(va)), float(np.linalg.norm(vb))
        if na > EPS and nb > EPS:
            arc_r = min(na, nb) * 0.36
            arc = _angle_arc_points(va, vb, arc_r)
            if arc is not None:
                theta_deg = math.degrees(
                    float(np.arccos(np.clip(np.dot(va, vb) / (na * nb), -1.0, 1.0)))
                )
                fig.add_trace(
                    go.Scatter(
                        x=arc[:, 0],
                        y=arc[:, 1],
                        mode="lines",
                        name=f"θ = {fmt_num(theta_deg, 1)}°",
                        line={"color": COLOR_RESULT, "width": 2.2, "dash": "solid"},
                    )
                )
                mid = arc[len(arc) // 2] * 1.28
                fig.add_annotation(
                    x=float(mid[0]),
                    y=float(mid[1]),
                    text=f"<b>{fmt_num(theta_deg, 1)}°</b>",
                    showarrow=False,
                    font={"color": COLOR_RESULT, "size": 12},
                )

    elif op == "Vector Magnitude":
        # Component helper right triangle
        fig.add_trace(
            go.Scatter(
                x=[0.0, float(va[0]), float(va[0])],
                y=[0.0, 0.0, float(va[1])],
                mode="lines",
                name="Components (x, y)",
                line={"color": COLOR_HELPER, "width": 2.0, "dash": "dash"},
            )
        )
        add_vec_2d(origin, va, f"A {fmt_vec(va, 2)}  (||A|| = {fmt_num(float(result.value), 2)})", COLOR_A, width=3.6)

    elif op == "Vector Projection" and vb is not None and res_v is not None:
        # Extended line along B for visual context
        ub = vb / float(np.linalg.norm(vb))
        line_span = max(abs(low), abs(high)) * 0.9
        fig.add_trace(
            go.Scatter(
                x=[-ub[0] * line_span, ub[0] * line_span],
                y=[-ub[1] * line_span, ub[1] * line_span],
                mode="lines",
                name="Line of B",
                line={"color": "#DDD6FE", "width": 1.6, "dash": "dot"},
                hoverinfo="skip",
            )
        )
        add_vec_2d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B, width=2.8)
        add_vec_2d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A, width=3.0)
        add_vec_2d(origin, res_v, f"proj_B(A) {fmt_vec(res_v, 2)}", COLOR_RESULT, width=4.0)
        add_vec_2d(res_v, va, "A − proj_B(A) (⊥)", COLOR_HELPER, width=2.0, dash="dash", show_arrow=False)

    fig.update_layout(
        height=440,
        margin={"l": 45, "r": 25, "t": 35, "b": 45},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font={"family": "Inter, sans-serif", "color": COLOR_TEXT, "size": 12},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0.0,
            "bgcolor": "rgba(255,255,255,0.85)",
        },
        xaxis={
            "title": "X Axis",
            "range": [low, high],
            "gridcolor": COLOR_GRID,
            "zeroline": False,
            "tickfont": {"color": COLOR_MUTED},
        },
        yaxis={
            "title": "Y Axis",
            "range": [low, high],
            "scaleanchor": "x",
            "scaleratio": 1,
            "gridcolor": COLOR_GRID,
            "zeroline": False,
            "tickfont": {"color": COLOR_MUTED},
        },
    )
    return fig


def _build_3d_figure(result: VectorResult, go):
    fig = go.Figure()
    origin = np.array([0.0, 0.0, 0.0])
    va = result.vec_a
    vb = result.vec_b
    res_v = result.result_vector
    op = result.operation

    points: List[np.ndarray] = [origin, va]
    if vb is not None:
        points.append(vb)
    if res_v is not None:
        points.append(res_v)

    low, high = _axis_range(points)
    cone_size = max(0.28, (high - low) * 0.045)

    def add_vec_3d(
        start: np.ndarray,
        end: np.ndarray,
        name: str,
        color: str,
        width: float = 5.0,
        dash: str = "solid",
        show_cone: bool = True,
    ) -> None:
        fig.add_trace(
            go.Scatter3d(
                x=[float(start[0]), float(end[0])],
                y=[float(start[1]), float(end[1])],
                z=[float(start[2]), float(end[2])],
                mode="lines",
                name=name,
                line={"color": color, "width": width, "dash": dash},
                hovertemplate=(
                    f"<b>{name}</b><br>x: %{{x:.3f}}<br>y: %{{y:.3f}}<br>z: %{{z:.3f}}<extra></extra>"
                ),
            )
        )
        vec = end - start
        norm = float(np.linalg.norm(vec))
        if show_cone and norm > EPS:
            u = vec / norm * cone_size
            fig.add_trace(
                go.Cone(
                    x=[float(end[0])],
                    y=[float(end[1])],
                    z=[float(end[2])],
                    u=[float(u[0])],
                    v=[float(u[1])],
                    w=[float(u[2])],
                    sizemode="absolute",
                    sizeref=cone_size * 0.85,
                    anchor="tip",
                    showscale=False,
                    colorscale=[[0, color], [1, color]],
                    hoverinfo="skip",
                )
            )

    # Subtle coordinate axes through origin.
    for axis_name, end_pt in (
        ("X", [high * 0.92, 0, 0]),
        ("Y", [0, high * 0.92, 0]),
        ("Z", [0, 0, high * 0.92]),
    ):
        fig.add_trace(
            go.Scatter3d(
                x=[-end_pt[0], end_pt[0]],
                y=[-end_pt[1], end_pt[1]],
                z=[-end_pt[2], end_pt[2]],
                mode="lines",
                name=f"{axis_name}-axis",
                showlegend=False,
                line={"color": "#DDD6FE", "width": 2},
                hoverinfo="skip",
            )
        )

    # Origin marker
    fig.add_trace(
        go.Scatter3d(
            x=[0],
            y=[0],
            z=[0],
            mode="markers",
            name="Origin (0,0,0)",
            marker={"size": 4, "color": COLOR_TEXT},
            showlegend=False,
        )
    )

    if op == "Vector Addition" and vb is not None and res_v is not None:
        add_vec_3d(va, res_v, "B (shifted)", COLOR_HELPER, width=3, dash="dash", show_cone=False)
        add_vec_3d(vb, res_v, "A (shifted)", COLOR_HELPER, width=3, dash="dash", show_cone=False)
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A)
        add_vec_3d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B)
        add_vec_3d(origin, res_v, f"A + B {fmt_vec(res_v, 2)}", COLOR_RESULT, width=6.5)

    elif op == "Vector Subtraction" and vb is not None and res_v is not None:
        add_vec_3d(vb, va, "A − B (B → A)", COLOR_HELPER, width=3, dash="dash")
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A)
        add_vec_3d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B)
        add_vec_3d(origin, res_v, f"A − B {fmt_vec(res_v, 2)}", COLOR_RESULT, width=6.5)

    elif op == "Scalar Multiplication" and res_v is not None:
        add_vec_3d(origin, res_v, f"k·A {fmt_vec(res_v, 2)}", COLOR_RESULT, width=6.5)
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A, width=4.5)

    elif op == "Cross Product" and vb is not None and res_v is not None:
        # Shaded parallelogram spanned by A and B (area = ||A × B||)
        p0, p1, p2, p3 = origin, va, va + vb, vb
        fig.add_trace(
            go.Mesh3d(
                x=[float(p0[0]), float(p1[0]), float(p2[0]), float(p3[0])],
                y=[float(p0[1]), float(p1[1]), float(p2[1]), float(p3[1])],
                z=[float(p0[2]), float(p1[2]), float(p2[2]), float(p3[2])],
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                color=COLOR_HELPER,
                opacity=0.28,
                name="Spanned Area",
                showlegend=True,
                hoverinfo="skip",
            )
        )
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A, width=5.5)
        add_vec_3d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B, width=5.5)
        add_vec_3d(origin, res_v, f"A × B {fmt_vec(res_v, 2)}", COLOR_RESULT, width=7.0)

    elif op in ("Dot Product", "Angle Between Two Vectors") and vb is not None:
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A)
        add_vec_3d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B)
        na, nb = float(np.linalg.norm(va)), float(np.linalg.norm(vb))
        if na > EPS and nb > EPS:
            arc = _angle_arc_points(va, vb, min(na, nb) * 0.36)
            if arc is not None:
                theta_deg = math.degrees(
                    float(np.arccos(np.clip(np.dot(va, vb) / (na * nb), -1.0, 1.0)))
                )
                fig.add_trace(
                    go.Scatter3d(
                        x=arc[:, 0],
                        y=arc[:, 1],
                        z=arc[:, 2],
                        mode="lines",
                        name=f"θ = {fmt_num(theta_deg, 1)}°",
                        line={"color": COLOR_RESULT, "width": 4},
                    )
                )

    elif op == "Vector Magnitude":
        # 3D coordinate projection guide lines
        fig.add_trace(
            go.Scatter3d(
                x=[float(va[0]), float(va[0]), 0.0],
                y=[float(va[1]), float(va[1]), 0.0],
                z=[float(va[2]), 0.0, 0.0],
                mode="lines",
                name="Projection Guide",
                line={"color": COLOR_HELPER, "width": 3, "dash": "dash"},
            )
        )
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A, width=6.0)

    elif op == "Vector Projection" and vb is not None and res_v is not None:
        add_vec_3d(origin, vb, f"B {fmt_vec(vb, 2)}", COLOR_B, width=4.8)
        add_vec_3d(origin, va, f"A {fmt_vec(va, 2)}", COLOR_A, width=5.0)
        add_vec_3d(origin, res_v, f"proj_B(A) {fmt_vec(res_v, 2)}", COLOR_RESULT, width=6.8)
        add_vec_3d(res_v, va, "A − proj_B(A) (⊥)", COLOR_HELPER, width=3.2, dash="dash", show_cone=False)

    axis_style = {
        "range": [low, high],
        "backgroundcolor": "#F8F7FC",
        "gridcolor": COLOR_GRID,
        "zerolinecolor": "#C9C2E8",
        "tickfont": {"color": COLOR_MUTED, "size": 10},
    }
    fig.update_layout(
        height=470,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        paper_bgcolor="#FFFFFF",
        font={"family": "Inter, sans-serif", "color": COLOR_TEXT, "size": 12},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 0.99,
            "xanchor": "left",
            "x": 0.0,
            "bgcolor": "rgba(255,255,255,0.85)",
        },
        scene={
            "xaxis": {"title": "X", **axis_style},
            "yaxis": {"title": "Y", **axis_style},
            "zaxis": {"title": "Z", **axis_style},
            "aspectmode": "cube",
            "camera": {"eye": {"x": 1.45, "y": 1.45, "z": 1.15}},
        },
    )
    return fig
