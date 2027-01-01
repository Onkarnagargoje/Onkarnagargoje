import unittest
from detect import detect


def event(minute, ip="192.0.2.20", user="demo", outcome="failure"):
    return {"timestamp": f"2027-01-01T10:{minute:02}:00Z",
            "source_ip": ip, "username": user, "outcome": outcome}


class DetectionTests(unittest.TestCase):
    def test_threshold_crossing(self):
        alerts = detect([event(i) for i in range(5)])
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["failure_count"], 5)

    def test_sparse_failures(self):
        self.assertEqual(detect([event(i) for i in (0, 6, 12, 18, 24)]), [])

    def test_separate_users(self):
        self.assertEqual(detect([event(i, user=f"user{i}") for i in range(5)]), [])

    def test_success_not_counted(self):
        self.assertEqual(detect([event(i, outcome="success") for i in range(5)]), [])

    def test_unordered_input(self):
        self.assertEqual(len(detect([event(i) for i in (4, 2, 3, 0, 1)])), 1)

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            detect([], threshold=1)


if __name__ == "__main__":
    unittest.main()
