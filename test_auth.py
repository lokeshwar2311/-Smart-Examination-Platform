
from auth import register_user, login_user

# Test student registration
success, message = register_user(
    "Test Student",
    "student@test.com",
    "Student@123",
    "Student"
)

print("Registration:", message)

# Test login
user = login_user(
    "student@test.com",
    "Student@123"
)

if user:
    print("Login successful!")
    print("Name:", user["name"])
    print("Role:", user["role"])
else:
    print("Login failed!")
