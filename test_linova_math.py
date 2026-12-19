"""
Comprehensive mathematical & pixel-accuracy verification suite for LINOVA.

Run with:
    python -m unittest discover -s tests -v
"""

import io
import math
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from data.team import TEAM_MEMBERS, resolve_member_photo
from utils.transformations import (
    apply_transformation_to_image,
    build_coordinate_comparison_figure,
    build_transformation_matrix,
    create_sample_image,
    load_uploaded_image,
    reflection_matrix,
    rotation_matrix,
    run_transformation,
    scaling_matrix,
    shearing_matrix,
    transform_points,
    translation_matrix,
)
from utils.vector_math import (
    OPERATIONS,
    angle_between_vectors,
    compute_operation,
    cross_product,
    dot_product,
    scalar_multiplication,
    vector_addition,
    vector_magnitude,
    vector_projection,
    vector_subtraction,
)


class _DummyUpload:
    def __init__(self, data: bytes, name: str = "test.png"):
        self._data = data
        self.name = name

    def getvalue(self) -> bytes:
        return self._data


class TestVectorOperations(unittest.TestCase):
    def test_eight_operations_registered(self):
        self.assertEqual(len(OPERATIONS), 8)

    def test_addition_2d_and_3d(self):
        r2 = vector_addition([3, 2], [1, 4])
        np.testing.assert_allclose(r2.value, [4.0, 6.0])

        r3 = vector_addition([1, -2, 3], [-4, 5, -6])
        np.testing.assert_allclose(r3.value, [-3.0, 3.0, -3.0])

    def test_subtraction_2d_and_3d(self):
        r2 = vector_subtraction([5, 2], [2, 6])
        np.testing.assert_allclose(r2.value, [3.0, -4.0])

        r3 = vector_subtraction([1, 2, 3], [4, 0, -1])
        np.testing.assert_allclose(r3.value, [-3.0, 2.0, 4.0])

    def test_scalar_multiplication(self):
        r_pos = scalar_multiplication([2, -3], 3)
        np.testing.assert_allclose(r_pos.value, [6.0, -9.0])

        r_neg = scalar_multiplication([1, 2, -3], -2)
        np.testing.assert_allclose(r_neg.value, [-2.0, -4.0, 6.0])

        r_zero = scalar_multiplication([4, 5], 0)
        np.testing.assert_allclose(r_zero.value, [0.0, 0.0])

    def test_dot_product(self):
        # Orthogonal vectors
        self.assertAlmostEqual(dot_product([1, 0], [0, 1]).value, 0.0)
        # General 3D vectors: 1*4 + 2*5 + 3*6 = 32
        self.assertAlmostEqual(dot_product([1, 2, 3], [4, 5, 6]).value, 32.0)
        # Obtuse negative dot product
        self.assertAlmostEqual(dot_product([1, 0], [-2, 1]).value, -2.0)

    def test_cross_product_3d(self):
        # Standard basis: i x j = k
        np.testing.assert_allclose(cross_product([1, 0, 0], [0, 1, 0]).value, [0.0, 0.0, 1.0])
        # Anti-commutativity: j x i = -k
        np.testing.assert_allclose(cross_product([0, 1, 0], [1, 0, 0]).value, [0.0, 0.0, -1.0])
        # Known general example: (2, 3, 4) x (5, 6, 7) = (-3, 6, -3)
        res = cross_product([2, 3, 4], [5, 6, 7]).value
        np.testing.assert_allclose(res, [-3.0, 6.0, -3.0])
        # Parallel vectors -> zero vector
        np.testing.assert_allclose(cross_product([1, 2, 3], [2, 4, 6]).value, [0.0, 0.0, 0.0])
        # Rejects 2D inputs
        with self.assertRaises(ValueError):
            cross_product([1, 2], [3, 4])

    def test_magnitude(self):
        self.assertAlmostEqual(vector_magnitude([3, 4]).value, 5.0)
        self.assertAlmostEqual(vector_magnitude([2, 3, 6]).value, 7.0)
        self.assertAlmostEqual(vector_magnitude([0, 0, 0]).value, 0.0)

    def test_angle_between_vectors(self):
        self.assertAlmostEqual(angle_between_vectors([1, 0], [0, 1]).value["degrees"], 90.0, places=6)
        self.assertAlmostEqual(angle_between_vectors([2, 0], [5, 0]).value["degrees"], 0.0, places=6)
        self.assertAlmostEqual(angle_between_vectors([1, 0], [-1, 0]).value["degrees"], 180.0, places=6)
        self.assertAlmostEqual(angle_between_vectors([1, 1], [1, 0]).value["degrees"], 45.0, places=6)
        self.assertAlmostEqual(
            angle_between_vectors([1, 0, 0], [0, 1, 0]).value["radians"],
            math.pi / 2,
            places=6,
        )

    def test_vector_projection(self):
        # Project (3, 4) onto (1, 0) -> (3, 0), scalar 3, orthogonal (0, 4)
        res = vector_projection([3, 4], [1, 0])
        np.testing.assert_allclose(res.value["projection"], [3.0, 0.0])
        self.assertAlmostEqual(res.value["scalar_projection"], 3.0)
        np.testing.assert_allclose(res.value["orthogonal_component"], [0.0, 4.0])

        # General 3D projection: proj_(1,1,0)(2,4,5) = ((2+4)/2)*(1,1,0) = (3,3,0)
        res3 = vector_projection([2, 4, 5], [1, 1, 0])
        np.testing.assert_allclose(res3.value["projection"], [3.0, 3.0, 0.0])
        # Verify orthogonality: (A - proj) . B == 0
        self.assertAlmostEqual(float(np.dot(res3.value["orthogonal_component"], [1, 1, 0])), 0.0)

    def test_edge_cases_and_dispatcher(self):
        # Zero vector in angle
        with self.assertRaises(ValueError):
            angle_between_vectors([0, 0], [1, 2])
        # Zero vector B in projection
        with self.assertRaises(ValueError):
            vector_projection([1, 2], [0, 0])
        # Dimension mismatch
        with self.assertRaises(ValueError):
            vector_addition([1, 2], [1, 2, 3])
        # NaN / Inf rejection
        with self.assertRaises(ValueError):
            vector_magnitude([float("nan"), 1.0])
        with self.assertRaises(ValueError):
            scalar_multiplication([1.0, 2.0], float("inf"))
        # Dispatcher covers every named operation
        for op in OPERATIONS:
            if op == "Cross Product":
                out = compute_operation(op, [1, 0, 0], [0, 1, 0])
            elif op == "Scalar Multiplication":
                out = compute_operation(op, [1, 2], scalar=3.0)
            elif op == "Vector Magnitude":
                out = compute_operation(op, [3, 4])
            else:
                out = compute_operation(op, [1, 2], [3, 4])
            self.assertEqual(out.operation, op)


class TestGeometricTransformations(unittest.TestCase):
    def test_matrix_definitions_and_forward_points(self):
        pt = np.array([[10.0, 0.0]])

        # Rotation +90° CCW maps (10, 0) -> (0, 10)
        np.testing.assert_allclose(transform_points(pt, rotation_matrix(90.0)), [[0.0, 10.0]], atol=1e-9)
        self.assertAlmostEqual(float(np.linalg.det(rotation_matrix(37.0))), 1.0, places=9)

        # Scaling
        np.testing.assert_allclose(transform_points([[2.0, 3.0]], scaling_matrix(4.0, -2.0)), [[8.0, -6.0]])

        # Reflections
        p = np.array([[3.0, 5.0]])
        np.testing.assert_allclose(transform_points(p, reflection_matrix("X-axis")), [[3.0, -5.0]])
        np.testing.assert_allclose(transform_points(p, reflection_matrix("Y-axis")), [[-3.0, 5.0]])
        np.testing.assert_allclose(transform_points(p, reflection_matrix("Origin")), [[-3.0, -5.0]])

        # Shearing
        np.testing.assert_allclose(transform_points([[2.0, 4.0]], shearing_matrix(0.5, -1.0)), [[4.0, 2.0]])

        # Translation
        np.testing.assert_allclose(transform_points([[5.0, -3.0]], translation_matrix(10.0, 20.0)), [[15.0, 17.0]])

    def test_pixel_exact_reflections(self):
        # Asymmetric 41x41 RGB test image
        rng = np.random.default_rng(42)
        arr = rng.integers(0, 255, size=(41, 41, 3), dtype=np.uint8)
        img = Image.fromarray(arr, mode="RGB")

        fx_img, sing_x, _ = apply_transformation_to_image(img, reflection_matrix("X-axis"))
        self.assertFalse(sing_x)
        np.testing.assert_array_equal(np.asarray(fx_img), np.flipud(arr))

        fy_img, sing_y, _ = apply_transformation_to_image(img, reflection_matrix("Y-axis"))
        self.assertFalse(sing_y)
        np.testing.assert_array_equal(np.asarray(fy_img), np.fliplr(arr))

        fo_img, sing_o, _ = apply_transformation_to_image(img, reflection_matrix("Origin"))
        self.assertFalse(sing_o)
        np.testing.assert_array_equal(np.asarray(fo_img), np.rot90(arr, 2))

    def test_pixel_rotation_ccw_and_translation_direction(self):
        # Place a red pixel in upper-right quadrant (Cartesian: +10, +10 -> pixel: cx+10, cy-10)
        size = 51
        cx = cy = 25
        arr = np.full((size, size, 3), 255, dtype=np.uint8)
        arr[cy - 10, cx + 10] = [255, 0, 0]
        img = Image.fromarray(arr, mode="RGB")

        # +90 deg CCW moves (+10, +10) -> (-10, +10), i.e., pixel (cx-10, cy-10)
        rot_img, _, _ = apply_transformation_to_image(img, rotation_matrix(90.0))
        rot_arr = np.asarray(rot_img)
        self.assertEqual(tuple(rot_arr[cy - 10, cx - 10]), (255, 0, 0))

        # Translation (+6, +8) moves (+10, +10) -> (+16, +18), i.e., pixel (cx+16, cy-18)
        tr_img, _, _ = apply_transformation_to_image(img, translation_matrix(6.0, 8.0))
        tr_arr = np.asarray(tr_img)
        self.assertEqual(tuple(tr_arr[cy - 18, cx + 16]), (255, 0, 0))

    def test_singular_matrices_handled_gracefully(self):
        sample = create_sample_image(120, 90)
        out_scale = run_transformation(sample, "Scaling", {"sx": 0.0, "sy": 1.0})
        self.assertTrue(out_scale.is_singular)
        self.assertEqual(out_scale.image.size, sample.size)

        out_shear = run_transformation(sample, "Shearing", {"shx": 1.0, "shy": 1.0})
        self.assertTrue(out_shear.is_singular)
        self.assertEqual(out_shear.image.size, sample.size)

    def test_upload_validation_and_comparison_plot(self):
        # Corrupt file must raise ValueError
        with self.assertRaises(ValueError):
            load_uploaded_image(_DummyUpload(b"not an image at all", "bad.png"))

        # Valid PNG round-trip
        sample = create_sample_image(160, 120)
        buf = io.BytesIO()
        sample.save(buf, format="PNG")
        loaded = load_uploaded_image(_DummyUpload(buf.getvalue(), "ok.png"))
        self.assertEqual(loaded.size, (160, 120))

        # Comparison figure builds cleanly
        mat, _, _ = build_transformation_matrix("Rotation", {"angle": 30})
        out, _, _ = apply_transformation_to_image(loaded, mat)
        fig = build_coordinate_comparison_figure(loaded, out, "Transformed")
        self.assertEqual(len(fig.axes), 2)
        plt.close(fig)


class TestTeamData(unittest.TestCase):
    def test_exact_three_members_and_ids(self):
        self.assertEqual(len(TEAM_MEMBERS), 3)
        self.assertEqual(TEAM_MEMBERS[0]["name"], "Azka Rizuma")
        self.assertEqual(TEAM_MEMBERS[0]["student_id"], "004202500029")
        self.assertEqual(TEAM_MEMBERS[1]["name"], "Kalyn Kalila")
        self.assertEqual(TEAM_MEMBERS[1]["student_id"], "004202500012")
        self.assertEqual(TEAM_MEMBERS[2]["name"], "Salsabila Nur Rahmadhany")
        self.assertEqual(TEAM_MEMBERS[2]["student_id"], "004202500146")
        self.assertEqual(TEAM_MEMBERS[0]["major"], "Industrial Engineering")
        self.assertEqual(TEAM_MEMBERS[1]["major"], "Industrial Engineering")
        self.assertEqual(TEAM_MEMBERS[2]["major"], "Industrial Engineering")
        for member in TEAM_MEMBERS:
            self.assertEqual(member["batch"], "2025")
            photo = resolve_member_photo(member)
            self.assertIsNotNone(photo, f"Missing photo for {member['name']}")
            self.assertTrue(photo.is_file())
            self.assertEqual(photo.name, member["photo_filename"])
        self.assertEqual(TEAM_MEMBERS[0]["photo_filename"], "azka_rizuma.jpg")
        self.assertEqual(TEAM_MEMBERS[1]["photo_filename"], "kalyn_kalila.jpg")
        self.assertEqual(TEAM_MEMBERS[2]["photo_filename"], "salsabila_nur_rahmadhany.jpg")


if __name__ == "__main__":
    unittest.main()
