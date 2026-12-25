# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.
"""Pruebas sin red de las fuentes de get_us_stock_symbols."""

import os
import sys
import types
import unittest
from unittest import mock

import pandas as pd
import requests

from scripts.data_collector import utils

EASTMONEY_SYMBOLS = [f"E{i}" for i in range(8000)]


class TestUSStockSymbols(unittest.TestCase):
    def setUp(self):
        self.akshare = types.ModuleType("akshare")
        self.akshare.get_us_stock_name = mock.Mock(return_value=pd.DataFrame({"symbol": EASTMONEY_SYMBOLS}))
        self.response = mock.Mock(status_code=200)
        self.response.json.return_value = [{"symbolTicker": "IBM"}]

        env = {k: v for k, v in os.environ.items() if k != "US_ALL_SKIP_EASTMONEY"}
        self.post = self._patch(mock.patch.object(utils.requests, "post", return_value=self.response))
        self.read_csv = self._patch(mock.patch.object(utils.pd, "read_csv", side_effect=self._nasdaq_csv))
        self._patch(mock.patch.object(utils.time, "sleep"))
        self._patch(mock.patch.object(utils, "_US_SYMBOLS", None))
        self._patch(mock.patch.dict(sys.modules, {"akshare": self.akshare}))
        self._patch(mock.patch.dict(os.environ, env, clear=True))

    def _patch(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    @staticmethod
    def _nasdaq_csv(url, **_kwargs):
        if "otherlisted" in url:
            return pd.DataFrame({"ACT Symbol": ["BRK.B"]})
        return pd.DataFrame({"Symbol": ["AAPL"]})

    def test_nyse_ignores_entries_without_ticker(self):
        self.response.json.return_value = [
            {"symbolTicker": "IBM"},
            {"symbolTicker": None},
            {"symbolTicker": ""},
            {"instrumentName": "sin ticker"},
            {"symbolTicker": "BAC-B"},
        ]
        symbols = utils.get_us_stock_symbols()
        self.assertIn("IBM", symbols)
        self.assertIn("BAC-PB", symbols)
        self.assertNotIn("", symbols)

    def test_nyse_uses_finite_timeout(self):
        utils.get_us_stock_symbols()
        timeout = self.post.call_args.kwargs["timeout"]
        self.assertIsNotNone(timeout)
        self.assertGreater(timeout, 0)

    def test_nyse_timeout_does_not_drop_other_sources(self):
        self.post.side_effect = requests.exceptions.Timeout("read timed out")
        symbols = utils.get_us_stock_symbols()
        self.assertIn("AAPL", symbols)
        self.assertIn("E0", symbols)
        self.assertNotIn("IBM", symbols)

    def test_eastmoney_is_queried_by_default(self):
        for value in (None, "", "0", "false"):
            with self.subTest(value=value):
                utils._US_SYMBOLS = None
                self.akshare.get_us_stock_name.reset_mock()
                env = {} if value is None else {"US_ALL_SKIP_EASTMONEY": value}
                with mock.patch.dict(os.environ, env):
                    symbols = utils.get_us_stock_symbols()
                self.akshare.get_us_stock_name.assert_called_once()
                self.assertEqual(set(symbols), {*EASTMONEY_SYMBOLS, "AAPL", "BRK-B", "IBM"})

    def test_eastmoney_can_be_skipped(self):
        for value in ("1", "true", "YES", " on "):
            with self.subTest(value=value):
                utils._US_SYMBOLS = None
                with mock.patch.dict(os.environ, {"US_ALL_SKIP_EASTMONEY": value}):
                    symbols = utils.get_us_stock_symbols()
                self.assertEqual(symbols, ["AAPL", "BRK-B", "IBM"])
        self.akshare.get_us_stock_name.assert_not_called()

    def test_skipping_eastmoney_still_fails_if_nothing_answers(self):
        self.post.side_effect = requests.exceptions.ConnectionError("down")
        self.read_csv.side_effect = OSError("down")
        with mock.patch.dict(os.environ, {"US_ALL_SKIP_EASTMONEY": "1"}):
            with self.assertRaises(ValueError):
                utils.get_us_stock_symbols()


if __name__ == "__main__":
    unittest.main()
