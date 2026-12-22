from generator.generate import differences, write


def test_check_notices_edits_and_stale_files(tmp_path):
    files = {'testcode/BenchmarkTest00001.py': 'a = 1\n'}
    write(files, tmp_path)
    assert differences(files, tmp_path) == ([], [])

    (tmp_path / 'testcode/BenchmarkTest00001.py').write_text('a = 2\n')
    (tmp_path / 'testcode/BenchmarkTest00002.py').write_text('')
    assert differences(files, tmp_path) == (['testcode/BenchmarkTest00001.py'],
                                            ['testcode/BenchmarkTest00002.py'])


def test_committed_files_match_the_manifest():
    from generator.generate import main
    assert main(['--check']) == 0
