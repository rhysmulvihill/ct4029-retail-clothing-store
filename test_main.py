import unittest
import sqlite3

class TestClothManagementSystem(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect('ShopManagement.db')

    def test_main(self):
        expected_output = "\tWelcome to Cloth Management System!"
        actual_output = main()
        self.assertEqual(expected_output, actual_output)

