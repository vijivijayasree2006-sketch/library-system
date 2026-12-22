
class User:

    # Constructor
    def __init__(self, name, email, password):
        self.name = name
        self.email = email
        self.password = password

    # Display user information
    def display_info(self):
        print("Name:", self.name)
        print("Email:", self.email)


# User database
users = []


# Registration function
def register_user():

    print("\n--- User Registration ---")

    name = input("Enter your name: ")
    email = input("Enter your email: ")
    password = input("Enter your password: ")

    # Email validation
    if "@" not in email or "." not in email:
        print("Invalid email address!")
        return

    # Check unique email
    for user in users:
        if user.email.lower() == email.lower():
            print("Email already registered!")
            return

    # Create new user object
    new_user = User(name, email, password)

    # Store user
    users.append(new_user)

    print("\nRegistration Successful!")

    new_user.display_info()


# Main program
while True:

    print("\n1. Register User")
    print("2. View All Users")
    print("3. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        register_user()

    elif choice == "2":
        for user in users:
            user.display_info()
            print("-------------")

    elif choice == "3":
        print("Thank you!")
        break

    else:
        print("Invalid choice!")
