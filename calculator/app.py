from src import calculator

if __name__ == "__main__":
    num = float(input("Enter a number: "))
    other_num = float(input("Enter another number: "))
    operation = input("Enter an operation (+, -, *, /): ")
    try:
        result = calculator.calculate(num, other_num, operation)
        print(f"The result is: {result}")
    except ZeroDivisionError as e:
        print(e)
    except ValueError as e:
        print(e)