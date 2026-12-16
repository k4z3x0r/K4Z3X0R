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
assert 'https://k4z3x0r.github.io/#' in text and '.github/brand/banner.png' in text
assert (root / 'ROADMAP.md').is_file()
intro = text.split('<details>', 1)[0]
assert all(term in intro for term in ('An ninh mạng', 'DEX', 'ELF64', 'DNS', 'assets/cybersecurity.svg'))
assert text.count('<!-- dashboard:start -->') == text.count('<!-- dashboard:end -->') == 1
assert text.startswith('<img src="assets/cybersecurity.svg"')
assert text.count('<!-- featured:start -->') == text.count('<!-- featured:end -->') == 1
assert intro.index('<!-- featured:start -->') < intro.index('Đồng bộ lúc') < intro.index('<!-- featured:end -->')
assert (root / 'assets/cybersecurity.svg').is_file()
links = re.findall(r'\]\(([^)\s]+)\)', text)
for link in links:
    url = urlsplit(link)
    if url.scheme or url.netloc or not url.path:
        continue
    dest = (root / unquote(url.path).lstrip('/')).resolve()
    assert dest.is_relative_to(root) and dest.exists(), link
print(f'Đã phân loại {len(links)} liên kết và kiểm tra đường dẫn nội bộ.')
