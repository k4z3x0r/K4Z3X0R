from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import struct

root = Path(__file__).resolve().parents[1]
text = (root / 'README.md').read_text('utf8')
for path, size in [('banner.png', (1280, 305)), ('social.png', (1280, 640))]:
    data = (root / '.github' / 'brand' / path).read_bytes()
    assert data[:8] == bytes.fromhex('89504e470d0a1a0a')
    assert struct.unpack('>II', data[16:24]) == size and len(data) < 1000000
report = (root / 'STATUS.md').read_text('utf8')
intro, folded = text.split('<details>', 1)
assert 'an ninh mạng' in intro.lower() and '<img' not in text and '![' not in text
assert '](STATUS.md)' in folded and folded.strip().endswith('</details>')
assert text.count('<!-- featured:start -->') == text.count('<!-- featured:end -->') == 1
assert folded.index('<!-- featured:start -->') < folded.index('Đồng bộ lúc') < folded.index('<!-- featured:end -->')
assert report.count('<!-- dashboard:start -->') == report.count('<!-- dashboard:end -->') == 1
assert report.index('<!-- dashboard:start -->') < report.index('<!-- dashboard:end -->')
assert 'assets/cybersecurity.svg' in report and '.github/brand/banner.png' in report
text += '\n' + report
links = re.findall(r'\]\(([^)\s]+)\)', text)
for link in links:
    url = urlsplit(link)
    if url.scheme or url.netloc or not url.path:
        continue
    dest = (root / unquote(url.path).lstrip('/')).resolve()
    assert dest.is_relative_to(root) and dest.exists(), link
print(f'Đã phân loại {len(links)} liên kết và kiểm tra đường dẫn nội bộ.')
