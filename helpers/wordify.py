digits = {0: 0, 1: 3, 2: 3, 3: 5, 4: 4, 5: 4, 6: 3, 7: 5, 8: 5, 9: 4}
tens = {2: 6, 3: 6, 4: 5, 5: 5, 6: 5, 7: 7, 8: 6, 9: 6}
teens = {10: 3, 11: 6, 12: 6, 13: 8, 14: 8, 15: 7, 16: 7, 17: 9, 18: 8, 19: 8}


def characters(n):
    if n == 100:
        return 10
    elif n == 1000:
        return 11
    elif n > 1000:
        print("nope")
        return 0
    elif 0 <= n < 1000:
        if n < 10:
            return digits[n]
        elif 10 <= n < 20:
            return teens[n]
        elif 20 <= n < 100:
            r = n % 10
            return tens[(n - r) / 10] + characters(r)
        elif 100 < n < 1000:
            r = n % 100
            return characters((n - r) / 100) + 7 + 3 + characters(r)
        else:
            print(n, "blahashdah")
    else:
        print("error")
        return -1


def characters2(n):
    if n == 1000:
        return 3 + 8  # one thousand
    elif n > 1000:
        r = n % 1000
        chars = digits[(n - r) / 1000] + 8
        if r <= 100:
            chars += 3 + characters2(r)
        elif r > 100:
            chars += characters2(r)
        else:
            print("good bye", n)
        return chars
    elif n < 1000:
        if n == 100:
            return 3 + 7  # one hundred
        elif n > 100:
            r = n % 100
            if r == 0:
                return digits[(n - r) / 100] + 7
            else:
                return digits[(n - r) / 100] + 7 + 3 + characters2(r)
        elif 20 <= n < 100:
            r = n % 10
            return tens[(n - r) / 10] + digits[r]
        elif 10 <= n < 20:
            return teens[n]
        elif 0 < n < 10:
            return digits[n]
        elif n == 0:
            return 0
        else:
            print("so many elifs", n)
    else:
        print("big elif", n)


letters = "a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z".split(',')
scoring = {x: letters.index(x) + 1 for x in letters}


def score(string):
    total = 0
    for s in string:
        total += scoring[s]
    return total


if __name__ == '__main__':
    print(characters(342))
    print(characters(115))
    print(characters2(342))
    print(characters2(115))
