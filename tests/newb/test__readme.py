"""README fence and source line handling."""

import pytest

from newb._readme import ReadmeExample, first_example


@pytest.mark.parametrize(
    ("markdown", "expected"),
    [
        (
            (
                "# heading\n```bash\npip install example\n```\n\n"
                "~~~python\n# comment\nprint(1)\n~~~\n"
            ),
            ReadmeExample("python", 8, "print(1)\n"),
        ),
        (
            (
                "````text\n```python\nignored()\n```\n````\n"
                "```console\n$ pip install example\n$ printf '%s' works\nworks\n```\n"
            ),
            ReadmeExample("shell", 8, "printf '%s' works\n\n"),
        ),
        (
            "```bash\nuv pip install example\n\n./example.sh\n```\n",
            ReadmeExample("shell", 4, "./example.sh\n"),
        ),
        ("# README\n\n```json\n{}\n```\n", None),
    ],
)
def test_first_example_preserves_source_line(markdown, expected):
    # Arrange
    readme = markdown

    # Act
    result = first_example(readme)

    # Assert
    assert result == expected


def test_combined_install_is_rejected():
    # Arrange
    markdown = "```bash\npip install example && python demo.py\n```\n"

    # Act
    parse = first_example

    # Assert
    with pytest.raises(ValueError, match="put installation in a separate code block"):
        parse(markdown)
