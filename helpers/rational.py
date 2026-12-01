def gcd(a, b):
    if b == 0:
        return a
    else:
        return gcd(b, a % b)


def sign(x):
    if x == 0:
        return 0
    else:
        return x // abs(x)


class Rational:
    def __init__(self, numerator, denominator):
        if denominator != 0:
            num_sign = sign(numerator)
            den_sign = sign(denominator)
            self.num = num_sign * den_sign * abs(numerator)
            self.den = abs(denominator)
            self.clean()
            # print(str(self))
        else:
            raise ZeroDivisionError

    def clean(self):
        divisor = gcd(self.num, self.den)
        self.num, self.den = self.num // divisor, self.den // divisor

    def __repr__(self):
        # return "Rational({}, {})".format(self.num, self.den)
        return str(self)

    def __str__(self):
        if self.num == 0:
            return "0"
        else:
            return "{}/{}".format(self.num, self.den)

    """ Here are some operators on a single rational """

    def __neg__(self):
        return Rational(-self.num, self.den)

    def __pow__(self, power, modulo=None):
        return Rational(pow(self.num, power, modulo), pow(self.den, power, modulo))

    def inverse(self):
        return Rational(self.den, self.num)

    def sign(self):
        return sign(self.num)

    """ Here are some operators on two rationals"""

    def __add__(self, x):
        rat = Rational(self.num * x.den + self.den * x.num, self.den * x.den)
        rat.clean()
        return rat

    def __sub__(self, x):
        return self + (-x)

    def __mul__(self, x):
        rat = Rational(self.num * x.num, self.den * x.den)
        rat.clean()
        return rat

    def __truediv__(self, x):
        return self * x.inverse()

    """ Comparisons """

    def __eq__(self, other):
        if self.num == other.num and self.den == other.den:
            return True
        else:
            return False

    def __ne__(self, other):
        if self == other:
            return False
        else:
            return True

    def __lt__(self, other):
        if self.num * other.den < self.den * other.num:
            return True
        else:
            return False

    def __gt__(self, other):
        if self <= other:
            return False
        else:
            return True

    def __le__(self, other):
        if self < other or self == other:
            return True
        else:
            return False

    def __ge__(self, other):
        if self < other:
            return False
        else:
            return True

    def __iadd__(self, other):
        return self + other

    def __int__(self):
        return self.num // self.den

    def __float__(self):
        return float(self.num) / float(self.den)


if __name__ == '__main__':

    def factorial(n):
        if n < 0:
            print("n needs to be >= 0")
            return -1
        elif n == 0:
            return 1
        else:
            result = 1
            for k in range(1, n + 1):
                result *= k
            return result

    def continued_fraction(x, length=10):
        if length == 1:
            return [int(int(x))]
        else:
            int_part = int(int(x))
            fraction = [int_part]
            frac_part = x - Rational(int_part, 1)
            if frac_part != Rational(0, 1):
                next = frac_part.inverse()
                fraction.extend(continued_fraction(next, length - 1))
            return fraction

    def from_cont_fraction(lis):
        L = len(lis)
        if L == 0:
            return lis
        elif L >= 1:
            conv = [[lis[0], 1]]
            if L >= 2:
                conv.append([lis[0] * lis[1] + 1, lis[1]])
                if L >= 3:
                    for k in range(2, L):
                        a, r, s = lis[k], conv[k - 1], conv[k - 2]
                        n, d = a * r[0] + s[0], a * r[1] + s[1]
                        # g = gcd(n, d)
                        # print(k,a,r,s,n,d,g)
                        # time.sleep(0.21)
                        conv.append([n, d])
            return conv

    rat = Rational(0, 1)
    for n in range(100):
        rat += Rational(1, factorial(n))
    print(rat)

    print(continued_fraction(rat, 250)[:-1])
