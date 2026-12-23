"""Offline regression checks for the browser handoff and simulation chart."""
import contextlib
import io
from importlib.util import find_spec
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('NUMBA_DISABLE_JIT', '1')

import numpy as np
import pandas as pd
for dependency in ('plotly', 'pandas_ta', 'ta', 'scipy', 'progressbar', 'hdw_ta'):
    if find_spec(dependency) is None:
        raise unittest.SkipTest(f'Optional chart dependency unavailable: {dependency}')

import plotly.graph_objects as go
from examples.ta_charts import TACharts


class ChartDisplayTests(unittest.TestCase):
    def test_standalone_html_and_failed_browser_launch(self):
        for opened in (True, False):
            with self.subTest(opened=opened), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'chart.html'
                with patch('examples.ta_charts.tempfile.NamedTemporaryFile') as output, \
                        patch('examples.ta_charts.webbrowser.open', return_value=opened) as browser, \
                        patch('examples.ta_charts.pio.show', side_effect=AssertionError('Blocking renderer used')), \
                        contextlib.redirect_stdout(io.StringIO()):
                    output.return_value.__enter__.return_value.name = str(path)
                    figure = go.Figure(go.Scatter(y=[1, 2, 3]))
                    if opened:
                        TACharts._show_chart(figure)
                    else:
                        with self.assertRaisesRegex(RuntimeError, 'saved chart manually'):
                            TACharts._show_chart(figure)
                    browser.assert_called_once_with(path.as_uri(), new=2)
                    html = path.read_text(encoding='utf-8')
                    self.assertIn('Plotly.newPlot', html)
                    self.assertNotIn('<script src=', html)

    def test_simulation_produces_chart(self):
        x = np.arange(1000)
        close = 100 + x * .02 + np.sin(x / 5)
        data = pd.DataFrame({'close': close}, index=pd.date_range('2026-01-01', periods=len(x), freq='h'))
        with contextlib.redirect_stdout(io.StringIO()) as log:
            info = TACharts('TEST', data)
            info.calc_sma_ema()
            with patch.object(info, '_show_chart') as display:
                info.do_sim(32)
            display.assert_called_once()
            figure = display.call_args.args[0]
            self.assertGreater(len(figure.data), 3)
            self.assertIn('chart complete', log.getvalue())


if __name__ == '__main__':
    unittest.main()
