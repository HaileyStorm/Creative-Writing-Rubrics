"""Run the pinned upstream correlation script on invented mismatched missingness."""
import contextlib
import hashlib
import io
import os
from pathlib import Path
import runpy
import sys
import tempfile
import types

source = Path(__file__).with_name('compute_results.py')
assert hashlib.sha256(source.read_bytes()).hexdigest() == '0ecff1e2de999b484373919d5da58db111bca93cb223fc806a73d584dbe6019c'

# Plotting is irrelevant to the printed correlation; provide an inert substitute.
plot = types.ModuleType('matplotlib.pyplot')
for name in ('figure', 'scatter', 'xlabel', 'ylabel', 'title', 'colorbar', 'grid', 'tight_layout', 'savefig', 'close'):
    setattr(plot, name, lambda *args, **kwargs: None)
package = types.ModuleType('matplotlib')
package.pyplot = plot
sys.modules['matplotlib'] = package
sys.modules['matplotlib.pyplot'] = plot

original_cwd = os.getcwd()
with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path('invented.tsv').write_text('filename\tsystem\tX\tY\na\ts\t1\t\nb\ts\t2\t3\nc\ts\t3\t2\nd\ts\t4\t1\ne\ts\t\t4\n', encoding='utf-8')
    sys.argv = [str(source), 'invented.tsv', '--correlate', 'X', 'Y']
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        runpy.run_path(str(source), run_name='__main__')
    output = stdout.getvalue()
    assert 'Pearson correlation between X and Y: 0.2000' in output
    print('Upstream script (invented rows): r = 0.2000; correctly row-paired complete cases: r = -1.0000.')
    os.chdir(original_cwd)
