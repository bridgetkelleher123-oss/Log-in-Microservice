import time
import zmq

# A unique username each run, so "create account" works every time you run this.
NEW_USERNAME = f"TestUser{int(time.time())}"
PASSWORD = "TestPassword123!"

TESTS = [
    (
        "Create new login",
        {"action": "register", "username": NEW_USERNAME, "password": PASSWORD},
        "success True, 'Account created successfully'",
    ),
    (
        "Duplicate username",
        {"action": "register", "username": NEW_USERNAME, "password": PASSWORD},
        "success False, 'Username already registered'",
    ),
    (
        "Password too short",
        {"action": "register", "username": NEW_USERNAME + "x", "password": "short"},
        "success False, password must be at least 12 characters",
    ),
    (
        "Valid login",
        {"action": "login", "username": NEW_USERNAME, "password": PASSWORD},
        "success True, 'Login successful'",
    ),
    (
        "Wrong password",
        {"action": "login", "username": NEW_USERNAME, "password": "WrongPassword999"},
        "success False, 'Invalid username or password'",
    ),
    (
        "Nonexistent user",
        {"action": "login", "username": "NoSuchUser12345", "password": PASSWORD},
        "success False, 'Invalid username or password'",
    ),
    (
        "Unknown action",
        {"action": "delete", "username": NEW_USERNAME, "password": PASSWORD},
        "success False, 'Unknown action'",
    ),
]


def send_request(socket, request):
    start = time.time()
    socket.send_json(request)
    response = socket.recv_json()
    return response, time.time() - start


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.setsockopt(zmq.RCVTIMEO, 5000)
    socket.setsockopt(zmq.SNDTIMEO, 5000)
    socket.setsockopt(zmq.LINGER, 0)
    socket.connect("tcp://127.0.0.1:5555")

    try:
        for number, (name, request, expected) in enumerate(TESTS, start=1):
            response, seconds = send_request(socket, request)
            print(f"Test {number}: {name}")
            print(f"  Sent:     {request}")
            print(f"  Expected: {expected}")
            print(f"  Got:      {response}")
            print(f"  Time:     {seconds:.3f} seconds\n")
    except zmq.Again:
        print("Timed out. Is auth_zmq_service.py running in another window?")
    finally:
        socket.close()
        context.term()


if __name__ == "__main__":
    main()