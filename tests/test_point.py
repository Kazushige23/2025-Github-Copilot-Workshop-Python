import pytest
import math
from point import Point2D


class TestPoint2D:
    """Point2Dクラスのユニットテスト"""

    def test_init(self):
        """初期化テスト"""
        p = Point2D(1.0, 2.0)
        assert p.x == 1.0
        assert p.y == 2.0

    def test_distance_to_same_point(self):
        """同じ点との距離は0"""
        p1 = Point2D(0, 0)
        p2 = Point2D(0, 0)
        assert p1.distance_to(p2) == 0.0

    def test_distance_to_horizontal(self):
        """水平方向の距離"""
        p1 = Point2D(0, 0)
        p2 = Point2D(3, 0)
        assert p1.distance_to(p2) == 3.0

    def test_distance_to_vertical(self):
        """垂直方向の距離"""
        p1 = Point2D(0, 0)
        p2 = Point2D(0, 4)
        assert p1.distance_to(p2) == 4.0

    def test_distance_to_diagonal(self):
        """対角線の距離 (3-4-5の三角形)"""
        p1 = Point2D(0, 0)
        p2 = Point2D(3, 4)
        expected = math.sqrt(3**2 + 4**2)
        assert p1.distance_to(p2) == expected

    def test_distance_to_negative_coordinates(self):
        """負の座標の距離"""
        p1 = Point2D(-1, -1)
        p2 = Point2D(1, 1)
        expected = math.sqrt(2**2 + 2**2)
        assert p1.distance_to(p2) == expected

    def test_distance_to_floating_point(self):
        """浮動小数点の距離"""
        p1 = Point2D(1.5, 2.5)
        p2 = Point2D(4.5, 6.5)
        expected = math.sqrt(3**2 + 4**2)
        assert p1.distance_to(p2) == expected

    def test_str_representation(self):
        """文字列表現テスト"""
        p = Point2D(1.5, -2.3)
        assert str(p) == "Point2D(1.5, -2.3)"

    def test_distance_symmetry(self):
        """距離の対称性"""
        p1 = Point2D(1, 2)
        p2 = Point2D(4, 6)
        assert p1.distance_to(p2) == p2.distance_to(p1)