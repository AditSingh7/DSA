n = int(input("Enter number: "))

if n == 0:
    print("Binary form: 0")
else:
    binary = ""
    while n > 0:
        binary = str(n % 2) + binary
        n //= 2
        print(binary)
    # print("Binary form:", binary)
