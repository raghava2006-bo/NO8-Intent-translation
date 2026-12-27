import unittest

from src.when import read_days, read_times


class DaysTest(unittest.TestCase):
    def test_clear_days_are_read(self):
        for text, days in {
            "on Tuesdays and Thursdays": ["Tue", "Thu"],
            "Monday to Wednesday": ["Mon", "Tue", "Wed"],
            "weekdays except Wednesday": ["Mon", "Tue", "Thu", "Fri"],
            "every day except Sunday": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
        }.items():
            self.assertEqual(read_days(text), days, text)

    def test_unclear_days_are_not_guessed(self):
        for text in ("", "tomorrow", "next Friday", "every other Monday", "5 January",
                     "Wednesdy", "not on Monday", "Friday to Monday"):
            self.assertIsNone(read_days(text), text)


class TimesTest(unittest.TestCase):
    def test_clear_times_are_read(self):
        for text, times in {
            "14:00-16:00": ("14:00", "16:00"),
            "between 9 am and 5 pm": ("09:00", "17:00"),
            "from 10 am to noon": ("10:00", "12:00"),
            "from 2 pm for three hours": ("14:00", "17:00"),
            "at 3:30 pm for 90 minutes": ("15:30", "17:00"),
            "12 am to 1 am": ("00:00", "01:00"),
        }.items():
            self.assertEqual(read_times(text), times, text)

    def test_unclear_times_are_not_guessed(self):
        for text in ("", "14:00", "until 5 pm", "9 to 5 pm", "1:00 to 3:00 pm",
                     "10:00-12:00 and 14:00-16:00", "outside 10:00-12:00",
                     "10 pm to midnight", "from 23:00 for two hours",
                     "from 10:00 for an hour and a half", "from 10:00 for 1.5 hours",
                     "25:00-26:00"):
            self.assertIsNone(read_times(text), text)


if __name__ == "__main__":
    unittest.main()
