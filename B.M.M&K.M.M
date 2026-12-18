x = int(input("First number: "))
y = int(input("Second number: "))

first = [2, 3, 5, 7, 11, 13, 17, 19, 23]

def prime_factorization(number):
    factors = []
    counter = 0

    for p in first:
        while number % p == 0:
            factors.append(p)
            counter += 1

            number = number // p

        if number == 1:
            break

    return factors, counter


factors_x, count_x = prime_factorization(x)
factors_y, count_y = prime_factorization(y)

print("First factors:", factors_x)
print("Second factors:", factors_y)

print("First count:", count_x)
print("Second count:", count_y)
