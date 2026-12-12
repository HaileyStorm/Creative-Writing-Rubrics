"""Extract the chapter text of a pinned public-domain Gutenberg edition."""
import argparse
import hashlib
from pathlib import Path
import re

SOURCE_SHA = '0c07e52b465c165e630b82426e858ee150bd649aedb523dd465cfe2ddb66d993'
BODY_SHA = '28bdb3d0a15f1aba8900b3610badc7dfbc39ff605f0b7e61894ada02482f6aa4'
CHAPTERS = ('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX '
            'XXI XXII XXIII XXIV XXV XXVI XXVII').split()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True, help='Previously downloaded Gutenberg UTF-8 text')
    p.add_argument('--output', type=Path, required=True, help='New body file, never overwritten')
    args = p.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError('Gutenberg source differs from the recorded edition')
    text = raw.decode('utf-8-sig').replace('\r\n', '\n')
    chapters = list(re.finditer(r'(?im)^CHAPTER[ \t]+([IVXLCDM]+)[ \t]*$', text))
    ends = list(re.finditer(r'(?im)^THE END[ \t]*$', text))
    if ([x.group(1).upper() for x in chapters] != CHAPTERS or len(ends) != 1
            or ends[0].start() <= chapters[-1].start()
            or 'The Riverside Press' not in text[ends[0].end():ends[0].end() + 200]):
        raise ValueError('Recorded book structure differs')
    body = (text[chapters[0].start():ends[0].end()].rstrip() + '\n').encode('utf-8')
    if hashlib.sha256(body).hexdigest() != BODY_SHA:
        raise ValueError('Extracted book body differs')
    with args.output.open('xb') as stream:
        stream.write(body)
    print('Prepared 27-chapter body; SHA-256 ' + BODY_SHA)


if __name__ == '__main__':
    main()
