import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import snapshot


class PriceHistoryTests(unittest.TestCase):
    @patch.object(snapshot, "request_json")
    def test_price_at_cutoff(self, request):
        target = 1797332400
        request.return_value = {"data": [{"timestamp": target, "price": 0.0}]}
        self.assertEqual(snapshot.fetch_history("123", target),
                         ("123", {"t": target, "p": 0.0}, None))
        request.assert_called_once_with("https://data-api.polymarket.com/v2/prices-history",
                                        {"tokenId": "123", "asOf": target})

    @patch.object(snapshot, "request_json")
    def test_missing_and_future_prices(self, request):
        request.return_value = {"data": []}
        self.assertEqual(snapshot.fetch_history("123", 100), ("123", None, None))
        request.return_value = {"data": [{"timestamp": 101, "price": 0.3}]}
        with self.assertRaises(ValueError):
            snapshot.fetch_history("123", 100)
