def var_pow(var, power):
    if power < 0:
        return var + '^({})'.format(power)
    elif power == 0:
        return ''
    elif power == 1:
        return var
    else:
        return var + '^{}'.format(power)


def rep(coeff, var, power):
    if coeff == 0:
        return ''
    else:
        c = abs(coeff)
        if coeff / c > 0:
            sign = ' + '
        else:
            sign = ' - '
        if c == 1:
            if power == 0:
                s = sign + str(c)
            else:
                s = sign
        else:
            s = sign + str(c)
        return s + var_pow(var, power)


def deg(coeffs):
    degree = len(coeffs) - 1
    for i in range(degree, -1, -1):
        if coeffs[i] != 0:
            break
        else:
            degree -= 1
    return degree


def from_dict(coeff_dict, var='x'):
    degree = max(coeff_dict.keys())
    coeffs = [0 for _ in range(degree + 1)]
    for power in coeff_dict:
        coeffs[power] = coeff_dict[power]
    return Poly(coeffs, var)


class Poly(object):
    def __init__(self, coeffs, var='x'):
        self.degree = deg(coeffs)
        self.coeffs = coeffs[: self.degree + 1]
        self.var = var

    def __repr__(self):
        monomials = []
        for power, coeff in enumerate(self.coeffs):
            monomial = rep(coeff, self.var, power)
            if monomial != '':
                monomials.append(monomial)
        string = ''.join(monomials)
        if string[0:3] == ' + ':
            return string[3:]
        elif string[0:3] == ' - ':
            return '-' + string[3:]
        else:
            return string

    def __call__(self, number):
        power = 1
        total = 0
        for coeff in self.coeffs:
            total += coeff * power
            power *= number
        return total

    def __neg__(self):
        return Poly(map(lambda c: -c, self.coeffs), self.var)

    def __add__(self, other):
        if self.degree >= other.degree:
            bigger, smaller = self, other
        else:
            bigger, smaller = other, self
        coeffs = bigger.coeffs[:]
        for i, coeff in enumerate(smaller.coeffs):
            coeffs[i] += coeff
        return Poly(coeffs, self.var)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        results = {}
        for i, c_i in enumerate(self.coeffs):
            for j, c_j in enumerate(other.coeffs):
                k = i + j
                if k not in results:
                    results[k] = 0
                results[k] += c_i * c_j
        return from_dict(results, self.var)


# if __name__ == '__main__':
