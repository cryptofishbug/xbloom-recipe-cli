# FLEET TOOLS | win medium | risk low
import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import unittest
from unittest.mock import patch

import recipe_maker
from xbloom_client import parse_share_id


class ShareIdTest(unittest.TestCase):
    def test_decode_exact_id_once_preserving_literal_plus(self):
        for value in ("  a+b==  ", "a%2Bb%3D%3D", "id=a+b==",
                      "https://share-h5.xbloom.com/?id=a+b%3D%3D&uid=22",
                      "https://share-h5.xbloom.com/?ref=x&id=a+b==#tab"):
            with self.subTest(value=value):
                self.assertEqual(parse_share_id(value), "a+b==")
        self.assertEqual(parse_share_id("https://share-h5.xbloom.com/?id=a%252B"), "a%2B")
        self.assertEqual(parse_share_id("helloid="), "helloid=")


class CreateOutputTest(unittest.TestCase):
    def run_create(self, response, *flags):
        config = Path(__file__).with_name("example.json")
        argv = ["recipe_maker.py", "create", "--config", str(config), *flags]
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.argv", argv), patch.object(recipe_maker, "_get_member_id", return_value=1), \
                patch.object(recipe_maker.xbloom_client, "create_recipe", return_value=response) as create, \
                redirect_stdout(out), redirect_stderr(err):
            status = recipe_maker.main()
        create.assert_called_once()
        return status, out.getvalue(), err.getvalue()

    def test_json_stdout_is_one_complete_response(self):
        response = {"result": "success", "tableId": 7, "theVersion": 2, "name": "커피"}
        status, out, err = self.run_create(response, "--json")
        self.assertEqual((status, err), (0, ""))
        self.assertEqual(json.loads(out), response)

    def test_plain_output_keeps_confirmation(self):
        result = self.run_create({"result": "success", "tableId": 7, "theVersion": 2})
        self.assertEqual(result, (0, "Created! tableId=7, version=2\n", ""))

    def test_rejected_create_keeps_stdout_empty(self):
        result = self.run_create({"result": "error", "info": "invalid recipe"}, "--json")
        self.assertEqual(result, (1, "", "Error: invalid recipe\n"))
