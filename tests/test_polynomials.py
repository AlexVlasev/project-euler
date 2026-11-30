import unittest
from helpers.polynomials import *


class PolyTestCase(unittest.TestCase):
    def assertCoeffsEqual(self, p, coeffs):
        self.assertEqual(p.coeffs, coeffs)


class PolyTest(PolyTestCase):
    def test_empty(self):
        self.assertCoeffsEqual(Poly([]), [])

    def test_add(self):
        P = Poly([-2, 1, 0])
        Q = Poly([1, 0, 1, -1])
        self.assertCoeffsEqual(P + Q, [-1, 1, 1, -1])

    def test_repr(self):
        P = Poly([-1, 0, -1, 5, 0])
        self.assertEqual(str(P), "-1 - x^2 + 5x^3")

    def test_call(self):
        P = Poly([-2, 0, 5.0])
        self.assertEqual(P(2), 18)

    def test_no_input(self):
        with self.assertRaises(TypeError):
            P = Poly()


class PolyOperationsTest(PolyTestCase):
    def setUp(self):
        self.P = Poly([1, 0, -2, 5, 0, 1])
        self.Q = Poly([-5, 1, -2, 1])

    def test_neg(self):
        self.assertCoeffsEqual(-self.P, [-1, 0, 2, -5, 0, -1])

    def test_add(self):
        self.assertCoeffsEqual(self.P + self.Q, [-4, 1, -4, 6, 0, 1])

    def test_sub(self):
        self.assertCoeffsEqual(self.P - self.Q, [6, -1, 0, 4, 0, 1])

    def test_mul(self):
        self.assertCoeffsEqual(self.P * self.Q, [-5, 1, 8, -26, 9, -17, 6, -2, 1])
