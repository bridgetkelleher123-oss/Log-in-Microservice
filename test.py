"""Perform tests on auth_zmq_service.py."""

import unittest
import subprocess as sp
import sys
import zmq

#Setup socket, other data
context = zmq.Context()

socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5555")

#run login as subprocess
login = sp.Popen([sys.executable, "auth_zmq_service.py"])

class TestLi(unittest.TestCase):

    ### Test Valid Input

    # Test Valid Creation
    def test_create_basic(self):
        request = {
            "action": "register",
            "username": "test1",
            "password": "testtesttest"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertTrue(result["success"])
        self.assertEqual(result["status"], 201)

    def test_create_fancy(self):
        """Test program's ability to parse special characters"""
        request = {
            "action": "register",
            "username": "test2",
            "password": "!*/?'''()[]{}"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertTrue(result["success"])
        self.assertEqual(result["status"], 201)

    #Test Valid Login
    def test_login_basic(self):
        request = {
            "action": "login",
            "username": "test1",
            "password": "testtesttest"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertTrue(result["success"])
        self.assertEqual(result["status"], 200)

    def test_login_fancy(self):
        request = {
            "action": "login",
            "username": "test2",
            "password": "!*/?'''()[]{}"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertTrue(result["success"])
        self.assertEqual(result["status"], 200)

    ###Test Error catching

    # Test missing Action
    def test_missing_action(self):
        request = {
            "username": "test3",
            "password": "blahblahblah"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 400)

    # Test Creation errors
    def test_missing_uname(self):
        request = {
            "action": "register",
            "password": "blahblahblah"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 400)

    def test_missing_pass(self):
        request = {
            "action": "register",
            "username": "test3"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 400)

    def test_preexisting_create(self):
        request = {
            "action": "register",
            "username": "test1",
            "password": "testtesttest"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 409)

    def test_short_pass(self):
        request = {
            "action": "register",
            "username": "test3",
            "password": "elevenchars"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 400)

    # Test Login errors
    def test_missing_uname_log(self):
        request = {
            "action": "login",
            "password": "testtesttest"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 400)

    def test_missing_pass_log(self):
        request = {
            "action": "login",
            "username": "test1"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 400)

    def test_no_user(self):
        request = {
            "action": "login",
            "username": "test4",
            "password": "shouldn'tmatter"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 401)

    def test_wrong_pass(self):
        request = {
            "action": "login",
            "username": "test1",
            "password": "shouldn'tmatter"
        }
        socket.send_json(request)
        result = socket.recv_json()
        self.assertFalse(result["success"])
        self.assertEqual(result["status"], 401)

if __name__ == "__main__":
    unittest.main(exit=False)
    login.kill()
    socket.close()
