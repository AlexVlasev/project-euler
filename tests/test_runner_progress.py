from runner.__main__ import ProgressLine, format_memory, progress_text, table_value
from runner.execute import GB, Progress, RunResult


def test_format_memory():
    assert format_memory(0) == '0 MB'
    assert format_memory(350 * 2**20) == '350 MB'
    assert format_memory(int(4.14 * GB)) == '4.1 GB'


def test_progress_text_oldest_first():
    files = [Progress(70, start=88.0, rss=350 * 2**20), Progress(58, start=37.0, rss=int(4.1 * GB))]
    assert progress_text(12, 348, files, now=100.0, width=80) == (
        '[12/348] 58 63s 4.1 GB | 70 12s 350 MB'
    )


def test_progress_text_nothing_running():
    assert progress_text(0, 5, [], now=0.0, width=80) == '[0/5] '


def test_progress_text_cut_to_width():
    files = [Progress(k, start=0.0, rss=0) for k in range(100, 120)]
    text = progress_text(3, 400, files, now=5.0, width=40)
    assert len(text) == 40
    assert text.startswith('[3/400] 100 5s 0 MB | ') and text.endswith('...')


def test_progress_line_off_without_a_terminal(capsys):
    # Under pytest stdout isn't a terminal, so only the plain message is printed
    progress = ProgressLine(2)
    assert not progress.enabled
    progress.print('[1/2]    1: ok')
    progress.close()
    assert capsys.readouterr().out == '[1/2]    1: ok\n'


def test_table_value_verified():
    verified = RunResult(1, 'f.py', 1, 'ok', answer='233168', verified=True)
    unverified = RunResult(2, 'f.py', 1, 'ok', answer='4613732')
    assert table_value(verified, 'verified') == 'Y'
    assert table_value(unverified, 'verified') == ''
    assert table_value(verified, 'answer') == '233168'
    assert table_value(RunResult(3, 'f.py', 1, 'ok', answer='9' * 60), 'answer').endswith('...')
