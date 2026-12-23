"""Every image a Dockerfile starts from or copies from is pinned by digest."""
import re

import pytest

from conftest import ROOT

DOCKERFILES = sorted(path for pattern in ('Dockerfile', 'Dockerfile.*', '*/Dockerfile', '*/Dockerfile.*')
                     for path in ROOT.glob(pattern)
                     if not path.name.endswith('.dockerignore') and 'venv' not in path.parts)
PINNED = re.compile(r'[\w./-]+(:[\w.-]+)?@sha256:[0-9a-f]{64}')


def images(text):
    """The images named by FROM and COPY --from, without the stages of this file."""
    stages = set()
    for line in text.splitlines():
        words = line.split()
        if not words:
            continue
        if words[0].upper() == 'FROM':
            image, *rest = [word for word in words[1:] if not word.startswith('--')]
            if image.lower() not in stages:
                yield image
            if len(rest) == 2 and rest[0].upper() == 'AS':
                stages.add(rest[1].lower())
        elif words[0].upper() in ('COPY', 'ADD'):
            for word in words[1:]:
                source = word.removeprefix('--from=')
                if source != word and source.lower() not in stages and not source.isdigit():
                    yield source


def test_the_dockerfiles_are_found():
    assert {path.relative_to(ROOT).as_posix() for path in DOCKERFILES} >= {
        'Dockerfile', 'verify/Dockerfile', 'verify/Dockerfile.crawl', 'verify/Dockerfile.test'}


@pytest.mark.parametrize('path', DOCKERFILES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_every_image_is_pinned(path):
    found = list(images(path.read_text()))
    assert found and all(PINNED.fullmatch(image) for image in found), found


def test_stages_are_not_taken_for_images_and_other_images_are():
    text = 'FROM a:1 AS build\nFROM build\nCOPY --from=build /x /y\nCOPY --from=b:2 /x /y\n'
    assert list(images(text)) == ['a:1', 'b:2']
