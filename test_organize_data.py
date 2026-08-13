import json
import tempfile
import unittest
from pathlib import Path

from organize_data import make_unique_headers, organize, read_records, write_records


class OrganizeDataTests(unittest.TestCase):
    def test_clean_dedupe_sort_and_drop_empty(self):
        records = [
            {"name": "  李  明 ", "city": " 北京 "},
            {"name": "王芳", "city": "上海"},
            {"name": "李 明", "city": "北京"},
            {"name": " ", "city": ""},
        ]
        result = organize(records, dedupe_by=["name", "city"], sort_by="name", drop_empty=True)
        self.assertEqual(result, [{"name": "李 明", "city": "北京"}, {"name": "王芳", "city": "上海"}])

    def test_unique_headers(self):
        self.assertEqual(make_unique_headers([" Full Name ", "Full-Name", "城市"]), ["full_name", "full_name_2", "城市"])

    def test_json_to_csv_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.json"
            target = Path(directory) / "target.csv"
            source.write_text(json.dumps([{"姓名": "小叶", "Age": 20}], ensure_ascii=False), encoding="utf-8")
            write_records(target, read_records(source))
            self.assertEqual(read_records(target), [{"姓名": "小叶", "age": "20"}])


if __name__ == "__main__":
    unittest.main()
