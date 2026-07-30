import unittest

from json_to_csv_cli.core import csv_to_json, flatten, json_to_csv, unflatten


class TestFlatten(unittest.TestCase):
    def test_flattens_nested_object(self) -> None:
        result = flatten({"name": "Ann", "address": {"city": "NYC", "zip": "10001"}})
        self.assertEqual(result, {"name": "Ann", "address.city": "NYC", "address.zip": "10001"})

    def test_encodes_list_as_json_string(self) -> None:
        result = flatten({"tags": ["a", "b"]})
        self.assertEqual(result, {"tags": '["a", "b"]'})

    def test_deeply_nested_object(self) -> None:
        result = flatten({"a": {"b": {"c": 1}}})
        self.assertEqual(result, {"a.b.c": 1})


class TestJsonToCsv(unittest.TestCase):
    def test_simple_flat_objects(self) -> None:
        csv_text = json_to_csv([{"name": "Ann", "age": 30}, {"name": "Bo", "age": 25}])
        lines = csv_text.strip("\n").split("\n")
        self.assertEqual(lines[0], "name,age")
        self.assertEqual(lines[1], "Ann,30")
        self.assertEqual(lines[2], "Bo,25")

    def test_union_of_columns_with_missing_keys(self) -> None:
        csv_text = json_to_csv([{"a": 1}, {"a": 2, "b": 3}])
        lines = csv_text.strip("\n").split("\n")
        self.assertEqual(lines[0], "a,b")
        self.assertEqual(lines[1], "1,")
        self.assertEqual(lines[2], "2,3")

    def test_nested_object_columns(self) -> None:
        csv_text = json_to_csv([{"name": "Ann", "address": {"city": "NYC"}}])
        lines = csv_text.strip("\n").split("\n")
        self.assertEqual(lines[0], "name,address.city")


class TestCsvToJson(unittest.TestCase):
    def test_round_trips_flat_objects(self) -> None:
        original = [{"name": "Ann", "age": "30"}, {"name": "Bo", "age": "25"}]
        csv_text = json_to_csv(original)
        result = csv_to_json(csv_text)
        self.assertEqual(result, original)

    def test_reconstructs_nested_object(self) -> None:
        csv_text = "name,address.city,address.zip\nAnn,NYC,10001\n"
        result = csv_to_json(csv_text)
        self.assertEqual(result, [{"name": "Ann", "address": {"city": "NYC", "zip": "10001"}}])

    def test_reparses_json_encoded_list(self) -> None:
        csv_text = 'name,tags\nAnn,"[""a"", ""b""]"\n'
        result = csv_to_json(csv_text)
        self.assertEqual(result, [{"name": "Ann", "tags": ["a", "b"]}])


class TestUnflatten(unittest.TestCase):
    def test_unflatten_simple(self) -> None:
        result = unflatten({"a.b": "1", "a.c": "2"})
        self.assertEqual(result, {"a": {"b": "1", "c": "2"}})


if __name__ == "__main__":
    unittest.main()
