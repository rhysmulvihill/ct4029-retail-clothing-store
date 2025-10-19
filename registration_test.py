import unittest
import re

class TestRegisterUser(unittest.TestCase):
    def test_valid_email(self):
        self.assertTrue(re.fullmatch(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', "test@example.com"))

    def test_invalid_email(self):
        self.assertFalse(re.fullmatch(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', "testexample.com"))

    def test_password_length(self):
        self.assertTrue(len("password") > 4)

    def test_short_password(self):
        self.assertFalse(len("pass") > 4)

if __name__ == '__main__':
    unittest.main()