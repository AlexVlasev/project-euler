from helpers.iteration import product


def leq(lis_1, lis_2):
    result = True
    k = 0
    # print(lis_1, lis_2)
    while result and k < len(lis_1):
        if lis_1[k] > lis_2[k]:
            result = False
        k += 1
    return result


def les(lis_1, lis_2):
    result = True
    k = 0
    # print(lis_1, lis_2)
    while result and k < len(lis_1):
        if lis_1[k] >= lis_2[k]:
            result = False
        k += 1
    return result


"""
We shall use __mul__ instead of any other operator because this corresponds to multiplying indicator functions
Let x_a and x_b be the indicator functions for cuboids a and b. Then the intersection's indicator function x_c
is given by x_c = x_a * x_b and is equal to 1 if and only if both x_a and x_b are equal to 1.
"""


class Segment:
    def __init__(self, start, end):
        if start < end:
            # print("hi")
            """This makes sure we have a proper line segment."""
            self.start = start
            self.end = end
            self.length = end - start
            self.proper = True
        else:
            # print("This is not a proper line segment: [{}, {}]".format(start, end))
            self.proper = False

    def __mul__(self, other):
        if self.proper and other.proper:
            new_start = max(self.start, other.start)
            new_end = min(self.end, other.end)
            return Segment(new_start, new_end)
        else:
            return Segment(0, 0)

    def __eq__(self, other):
        if self.start == other.start and self.end == other.end:
            return True
        else:
            return False


class Face:
    def __init__(self, start, end):
        if leq(start, end):
            self.start = start
            self.end = end
            self.side_1 = Segment(start[0], end[0])
            self.side_2 = Segment(start[1], end[1])
            if not self.side_1.proper or not self.side_2.proper:
                self.proper = False
            else:
                self.proper = True
        else:
            self.proper = False
            # print("This is not a proper face: [{}, {}]".format(start, end))

    def __mul__(self, other):
        if self.proper and other.proper:
            # print(self, other)
            new_side_1 = self.side_1 * other.side_1
            new_side_2 = self.side_2 * other.side_2
            if new_side_1.proper and new_side_2.proper:
                new_start = [new_side_1.start, new_side_2.start]
                new_end = [new_side_1.end, new_side_2.end]
                return Face(new_start, new_end)
            else:
                return Face([0, 0], [0, 0])
        else:
            return Face([0, 0], [0, 0])

    def __eq__(self, other):
        if self.start == other.start and self.end == other.end:
            return True
        else:
            return False

    def __str__(self):
        return str([self.start, self.end])


class Cuboid:
    def __init__(self, start, end):
        if leq(start, end):
            self.start = start
            self.end = end
            self.face_xy = Face([start[0], start[1]], [end[0], end[1]])
            self.face_xz = Face([start[0], start[2]], [end[0], end[2]])
            if not self.face_xy.proper or not self.face_xz.proper:
                self.proper = False
            else:
                self.proper = True
            # self.face_yz = Face([start[1], start[2]], [end[1], end[2]])  # We don't keep this since we don't need it.
        else:
            self.proper = False
            # print("This is not a proper cuboid: [{}, {}]".format(start, end))

    def __mul__(self, other):
        # print("Intersecting cubes {} and {}".format(self, other))
        if self.proper and other.proper:
            new_face_xy = self.face_xy * other.face_xy
            new_face_xz = self.face_xz * other.face_xz
            # new_face_yz = self.face_yz + other.face_yz  # We don't seem to need it. Perhaps this is due to redundancy.
            new_start = [new_face_xy.start[0], new_face_xy.start[1], new_face_xz.start[1]]
            new_end = [new_face_xy.end[0], new_face_xy.end[1], new_face_xz.end[1]]
            return Cuboid(new_start, new_end)
        else:
            return Cuboid([0, 0, 0], [0, 0, 0])

    def __eq__(self, other):
        if self.start == other.start and self.end == other.end:
            return True
        else:
            return False

    def __contains__(self, item):
        if leq(self.start, item.start) and leq(item.end, self.end):
            return True
        else:
            return False

    def volume(self):
        return product([self.end[k] - self.start[k] for k in [0, 1, 2]])

    def __str__(self):
        return str([self.start, self.end])


if __name__ == '__main__':
    """Here are some simple tests for the lines, faces and cuboids."""
    line_1 = Segment(0, 2)
    line_2 = Segment(1, 4)
    line_3 = line_1 * line_2
    print("Intersection of lines: [{}, {}]".format(line_3.start, line_3.end))

    face_1 = Face([0, 0], [3, 4])
    face_2 = Face([1, 1], [3, 6])
    face_3 = face_1 * face_2
    print("Intersection of faces: [{}, {}]".format(face_3.start, face_3.end))

    cube_1 = Cuboid([0, 0, 0], [4, 4, 4])
    cube_2 = Cuboid([-2, 2, 2], [1, 3, 7])
    cube_3 = cube_1 * cube_2
    print("Intersection of cubes: [{}, {}]".format(cube_3.start, cube_3.end))

    print(cube_1 in cube_3)
    print(cube_3 in cube_1)
    print(cube_3 in cube_2)

    print("Cube {} has volume {}".format(cube_3, cube_3.volume()))
