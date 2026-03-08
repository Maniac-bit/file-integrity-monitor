import unittest
import os
import json
from integrity_engine import calculate_hash, create_baseline, load_baseline, scan_integrity

# --------------------
# Test Data Folder
# --------------------
TEST_FOLDER = "test_folder_for_unittest"

class TestIntegrityEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """
        This runs once before all tests.
        Create a test folder and some files inside it.
        """
        os.makedirs(TEST_FOLDER, exist_ok=True)
        # create a simple file
        with open(os.path.join(TEST_FOLDER, "file1.txt"), "w") as f:
            f.write("hello world")

        # create another file
        with open(os.path.join(TEST_FOLDER, "file2.txt"), "w") as f:
            f.write("python unittest")

    def test_calculate_hash(self):
        """
        Test that calculate_hash returns a consistent SHA-256 hash
        for a known file content.
        """
        hash1 = calculate_hash(os.path.join(TEST_FOLDER, "file1.txt"))
        hash2 = calculate_hash(os.path.join(TEST_FOLDER, "file1.txt"))
        self.assertEqual(hash1, hash2)

    def test_create_and_load_baseline(self):
        """
        Test that create_baseline creates a correct JSON file and can be loaded.
        """
        msg = create_baseline(TEST_FOLDER)
        self.assertIn("Baseline", msg)
        self.assertTrue(os.path.exists("baseline.json"))

        baseline_data = load_baseline()
        self.assertIn(os.path.join(TEST_FOLDER, "file1.txt"), baseline_data)
        self.assertIn(os.path.join(TEST_FOLDER, "file2.txt"), baseline_data)

    def test_scan_integrity_no_changes(self):
        """
        When no file is modified, scan should find no changes.
        """
        # Ensure baseline exists first
        create_baseline(TEST_FOLDER)

        results = scan_integrity(TEST_FOLDER)
        self.assertEqual(results["modified"], [])
        self.assertEqual(results["deleted"], [])
        self.assertEqual(results["new"], [])

    def test_scan_integrity_modified(self):
        """
        If we change file1.txt, scan_integrity should detect a modified file.
        """
        create_baseline(TEST_FOLDER)  # Ensure baseline is fresh

        # modify file
        with open(os.path.join(TEST_FOLDER, "file1.txt"), "w") as f:
            f.write("changed content")

        results = scan_integrity(TEST_FOLDER)
        self.assertIn(os.path.join(TEST_FOLDER, "file1.txt"), results["modified"])

    @classmethod
    def tearDownClass(cls):
        """
        Clean up test folder and baseline/log files after tests complete.
        """
        # delete test folder and its contents
        for f in os.listdir(TEST_FOLDER):
            os.remove(os.path.join(TEST_FOLDER, f))
        os.rmdir(TEST_FOLDER)

        # remove baseline and logs if created
        for file in ["baseline.json", "fim_logs.txt"]:
            if os.path.exists(file):
                os.remove(file)


if __name__ == "__main__":
    unittest.main()
