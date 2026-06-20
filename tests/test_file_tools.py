from tools.file_tools import read_project_file


def test_read_file():
    content = read_project_file.invoke("main.py")
    assert content is not None
    assert len(content) > 0