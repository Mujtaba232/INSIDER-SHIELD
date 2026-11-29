
from getpass import getpass
from auth import create_user


def setup_account(role):
    print(f"\n--- Create {role} Account ---")

    username = input("Enter username: ").strip()
    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    try:
        create_user(username, password, role)
        print(f"{role} account created successfully!")

    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    print("INSIDERSHIELD - INITIAL ACCOUNT SETUP")

    setup_account("Admin")
    setup_account("Security Analyst")

    print("\nAccount setup process completed.")
