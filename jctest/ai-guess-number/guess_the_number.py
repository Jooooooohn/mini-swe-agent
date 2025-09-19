import random

def guess_the_number():
    print("Welcome to the Guessing Game!")
    print("I'm thinking of a number between 1 and 100.")
    secret_number = random.randint(1, 100)
    low = 1
    high = 100
    guesses_left = 7

    while guesses_left > 0:
        print(f"You have {guesses_left} guesses left.")
        guess = int(input("Enter your guess: "))

        if guess == secret_number:
            print(f"Congratulations! You guessed the number {secret_number} in {7 - guesses_left + 1} guesses.")
            return

        elif guess < secret_number:
            print("Too low!")
            low = guess + 1
        elif guess > secret_number:
            print("Too high!")
            high = guess - 1
        else:
            print("Invalid input. Please enter a number between 1 and 100.")
            continue

        guesses_left -= 1

        invalid_count = 0
    print(f"You ran out of guesses. The number was {secret_number}.")

if __name__ == "__main__":
    guess_the_number()
