import base64
import datetime
import difflib
import hashlib
import json
import re
import secrets
import shlex
import string
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from email.utils import format_datetime
from functools import lru_cache
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# ==========================================
# 后端 API 路由处理
# ==========================================

DEFAULT_TIMEZONE = 'Asia/Shanghai'
FALLBACK_OFFSETS = {
    'Asia/Singapore': datetime.timezone(datetime.timedelta(hours=8)),
    'Asia/Shanghai': datetime.timezone(datetime.timedelta(hours=8)),
    'Asia/Tokyo': datetime.timezone(datetime.timedelta(hours=9)),
    'Asia/Kolkata': datetime.timezone(datetime.timedelta(hours=5, minutes=30)),
    'Europe/London': datetime.timezone.utc,
    'Europe/Berlin': datetime.timezone(datetime.timedelta(hours=1)),
    'America/New_York': datetime.timezone(datetime.timedelta(hours=-5)),
    'America/Los_Angeles': datetime.timezone(datetime.timedelta(hours=-8)),
}


@lru_cache(maxsize=1)
def timezone_names():
    return sorted(available_timezones())


def resolve_tz(tz_name: str):
    name = (tz_name or '').strip() or DEFAULT_TIMEZONE
    if name.upper() == 'UTC':
        return datetime.timezone.utc, 'UTC'
    fixed = re.fullmatch(r'(?:UTC)?([+-])([0-9]{1,2})(?::?([0-9]{2}))?', name, re.I)
    if fixed:
        sign, hours, minutes = fixed.groups()
        minutes = int(minutes or 0)
        total = int(hours) * 60 + minutes
        if minutes >= 60 or total > 14 * 60:
            raise ValueError('UTC 偏移须在 -14:00 到 +14:00 之间，分钟须小于 60')
        offset = datetime.timedelta(minutes=-total if sign == '-' else total)
        tz = datetime.timezone(offset)
        return tz, tz.tzname(None)
    try:
        return ZoneInfo(name), name
    except (ZoneInfoNotFoundError, ValueError):
        if name in FALLBACK_OFFSETS:
            return FALLBACK_OFFSETS[name], f'{name}（缺少时区数据，使用固定偏移）'
        if not timezone_names():
            raise ValueError('缺少时区数据，请安装 tzdata 或使用 UTC 偏移') from None
        raise ValueError('时区无效，请输入城市时区（如 Asia/Dubai）或 UTC 偏移（如 UTC+08:00）') from None


def timestamp_result(value, tz, name):
    try:
        timestamp = float(value)
    except ValueError:
        raise ValueError('请输入 10 位秒级或 13 位毫秒级时间戳') from None
    # 按位数识别前导零，其他输入沿用原有的秒/毫秒判断，兼容小数秒。
    if re.fullmatch(r'[+-]?[0-9]{13}', value) or abs(timestamp) > 1e11:
        delta = datetime.timedelta(milliseconds=timestamp)
    else:
        delta = datetime.timedelta(seconds=timestamp)
    epoch = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
    dt = (epoch + delta).astimezone(tz)
    local = dt.replace(tzinfo=None)
    standard = local.isoformat(' ', timespec='seconds')
    with_ms = local.isoformat(' ', timespec='milliseconds')
    iso = dt.isoformat(timespec='milliseconds')
    offset = 'UTC' + iso[len(with_ms):]
    zone = name if name == offset else f'{name}, {offset}'
    weekday = '一二三四五六日'[dt.weekday()]
    return {
        'result': f'{with_ms} ({zone})',
        'zone': zone,
        'formats': {
            'standard': standard,
            'milliseconds': with_ms,
            'slash': standard.replace('-', '/'),
            'chinese': dt.strftime(f'%Y年%m月%d日 星期{weekday} %H:%M:%S'),
            'compact': dt.strftime('%Y%m%d%H%M%S'),
            'iso8601': iso,
            'rfc2822': format_datetime(dt),
        },
    }


def is_loopback_host(host: str) -> bool:
    h = (host or '').lower().strip()
    return h in {'localhost', '127.0.0.1', '::1', '0.0.0.0'}


def build_opener_with_proxy(proxy_url: str, target_host: str):
    proxy = (proxy_url or '').strip()
    if not proxy or is_loopback_host(target_host):
        return (
            urllib.request.build_opener(urllib.request.ProxyHandler({})),
            '本机地址直连' if is_loopback_host(target_host) and proxy else '后端直连转发',
        )

    if '://' not in proxy:
        proxy = 'http://' + proxy

    parsed_p = urllib.parse.urlparse(proxy)
    scheme = (parsed_p.scheme or '').lower()

    if scheme.startswith('socks'):
        try:
            from urllib.request import SocksiPyHandler  # type: ignore
            import socks  # type: ignore
            p_type = socks.SOCKS5 if '5' in scheme else socks.SOCKS4
            rdns = scheme == 'socks5h'
            handler = SocksiPyHandler(p_type, parsed_p.hostname, parsed_p.port or 1080, rdns=rdns)
            return urllib.request.build_opener(handler), f"SOCKS 代理 ({proxy})"
        except ImportError:
            raise ValueError(
                '当前环境未安装 PySocks，无法直接使用 socks5:// 代理。'
                '请改填 VPN 的 HTTP 代理地址（如 http://127.0.0.1:7890）或执行 pip install PySocks'
            )

    return (
        urllib.request.build_opener(urllib.request.ProxyHandler({'http': proxy, 'https': proxy})),
        f"VPN 代理 ({proxy})",
    )


@app.route('/')
def index():
    return render_template('index.html', timezones=timezone_names())


@app.route('/api/timestamp', methods=['POST'])
def api_timestamp():
    data = request.get_json(silent=True) or {}
    mode = data.get('mode')
    val = str(data.get('value', '')).strip()
    tz_name = str(data.get('timezone') or '')
    if not val:
        return jsonify({'error': '输入不能为空'})
    try:
        tz, resolved_name = resolve_tz(tz_name)
        if mode == 'to_date':
            return jsonify(timestamp_result(val, tz, resolved_name))
        else:
            dt = datetime.datetime.strptime(val, '%Y-%m-%d %H:%M:%S').replace(tzinfo=tz)
            ts = int(dt.timestamp())
            return jsonify({
                'result': f"秒级 (10位): {ts}  |  毫秒级 (13位): {ts * 1000}  [{resolved_name}]",
                'zone': resolved_name,
                'formats': {'seconds': str(ts), 'milliseconds': str(ts * 1000)},
            })
    except Exception as e:
        return jsonify({'error': f'格式无法解析 ({str(e)})'})


@app.route('/api/json', methods=['POST'])
def api_json():
    data = request.get_json(silent=True) or {}
    text = data.get('text', '')
    action = data.get('action')
    if not str(text).strip():
        return jsonify({'error': '请输入 JSON 内容'})
    try:
        parsed = json.loads(text)
        if action == 'format':
            result = json.dumps(parsed, indent=4, ensure_ascii=False)
        else:
            result = json.dumps(parsed, separators=(',', ':'), ensure_ascii=False)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/codec', methods=['POST'])
def api_codec():
    data = request.get_json(silent=True) or {}
    c_type = data.get('type')
    action = data.get('action')
    text = data.get('text', '')
    try:
        if c_type == 'base64':
            if action == 'encode':
                res = base64.b64encode(text.encode('utf-8')).decode('utf-8')
            else:
                res = base64.b64decode(text.encode('utf-8'), validate=True).decode('utf-8')
        elif c_type == 'url':
            res = urllib.parse.quote(text, safe='') if action == 'encode' else urllib.parse.unquote(text)
        elif c_type == 'unicode':
            if action == 'encode':
                res = ''.join(f'\\u{ord(ch):04x}' if ord(ch) > 127 else ch for ch in text)
            else:
                res = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), text)
        else:
            return jsonify({'error': '不支持的编解码类型'})
        return jsonify({'result': res})
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/api/password', methods=['POST'])
def api_password():
    data = request.get_json(silent=True) or {}
    length = max(4, min(128, int(data.get('length', 16))))
    chars = ''
    if data.get('upper'):
        chars += string.ascii_uppercase
    if data.get('lower'):
        chars += string.ascii_lowercase
    if data.get('digits'):
        chars += string.digits
    if data.get('symbols'):
        chars += '!@#$%^&*()_+-=[]{}|;:,.<>?'

    if not chars:
        return jsonify({'error': '请至少勾选一种字符类型！'})

    pwd = ''.join(secrets.choice(chars) for _ in range(length))
    return jsonify({'password': pwd})


@app.route('/api/uuid', methods=['POST'])
def api_uuid():
    data = request.get_json(silent=True) or {}
    count = max(1, min(50, int(data.get('count', 5))))
    return jsonify({'uuids': [str(uuid.uuid4()) for _ in range(count)]})


@app.route('/api/hash', methods=['POST'])
def api_hash():
    data = request.get_json(silent=True) or {}
    text = str(data.get('text', '')).encode('utf-8')
    return jsonify({
        'md5': hashlib.md5(text).hexdigest(),
        'sha1': hashlib.sha1(text).hexdigest(),
        'sha256': hashlib.sha256(text).hexdigest(),
    })


@app.route('/api/diff', methods=['POST'])
def api_diff():
    data = request.get_json(silent=True) or {}
    old_text = str(data.get('old_text', ''))
    new_text = str(data.get('new_text', ''))
    ignore_ws = bool(data.get('ignore_ws', False))
    ignore_blank = bool(data.get('ignore_blank', False))

    def prepare_lines(raw: str):
        lines = raw.splitlines()
        if ignore_ws:
            lines = [line.rstrip() for line in lines]
        if ignore_blank:
            lines = [line for line in lines if line.strip() != '']
        return lines

    old_lines = prepare_lines(old_text)
    new_lines = prepare_lines(new_text)

    matcher = difflib.SequenceMatcher(None, old_lines, new_lines)
    diff_rows = []
    stats = {'add': 0, 'del': 0, 'same': 0}
    old_no = 1
    new_no = 1

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            for line in old_lines[i1:i2]:
                diff_rows.append({'type': 'same', 'old_line': old_no, 'new_line': new_no, 'text': line})
                old_no += 1
                new_no += 1
                stats['same'] += 1
        elif tag == 'replace':
            for line in old_lines[i1:i2]:
                diff_rows.append({'type': 'del', 'old_line': old_no, 'new_line': None, 'text': line})
                old_no += 1
                stats['del'] += 1
            for line in new_lines[j1:j2]:
                diff_rows.append({'type': 'add', 'old_line': None, 'new_line': new_no, 'text': line})
                new_no += 1
                stats['add'] += 1
        elif tag == 'delete':
            for line in old_lines[i1:i2]:
                diff_rows.append({'type': 'del', 'old_line': old_no, 'new_line': None, 'text': line})
                old_no += 1
                stats['del'] += 1
        elif tag == 'insert':
            for line in new_lines[j1:j2]:
                diff_rows.append({'type': 'add', 'old_line': None, 'new_line': new_no, 'text': line})
                new_no += 1
                stats['add'] += 1

    unified = ''.join(difflib.unified_diff(
        [l + '\n' for l in old_lines],
        [l + '\n' for l in new_lines],
        fromfile='old',
        tofile='new',
    ))

    return jsonify({'lines': diff_rows, 'stats': stats, 'unified': unified})


@app.route('/api/http-request', methods=['POST'])
def api_http_request():
    data = request.get_json(silent=True) or {}
    method = str(data.get('method', 'GET')).upper().strip()
    url = str(data.get('url', '')).strip()
    headers = data.get('headers') or {}
    body = data.get('body', '')
    proxy_url = str(data.get('proxy', '')).strip()

    if method not in {'GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD'}:
        return jsonify({'error': f'不支持的请求方法: {method}', 'elapsed_ms': 0})

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {'http', 'https'} or not parsed.netloc:
        return jsonify({'error': '请输入有效的 http:// 或 https:// 地址', 'elapsed_ms': 0})

    req_headers = {'User-Agent': 'DevToolbox-HTTP-Client/1.0'}
    if isinstance(headers, dict):
        for k, v in headers.items():
            if k is not None and v is not None:
                req_headers[str(k)] = str(v)

    req_data = None
    if method not in {'GET', 'HEAD'} and body not in (None, ''):
        req_data = body.encode('utf-8') if isinstance(body, str) else json.dumps(body).encode('utf-8')

    start = time.perf_counter()
    try:
        opener, mode_desc = build_opener_with_proxy(proxy_url, parsed.hostname or '')
    except Exception as e:
        return jsonify({'error': str(e), 'elapsed_ms': 0, 'mode': '代理配置错误'})

    req = urllib.request.Request(url, data=req_data, headers=req_headers, method=method)

    try:
        with opener.open(req, timeout=15) as resp:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            raw_bytes = resp.read()
            text_body = raw_bytes.decode('utf-8', errors='replace')
            return jsonify({
                'status': f"{resp.status} {resp.reason}".strip(),
                'elapsed_ms': elapsed_ms,
                'mode': mode_desc,
                'headers': dict(resp.headers.items()),
                'body': text_body,
            })
    except urllib.error.HTTPError as e:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        try:
            err_text = e.read().decode('utf-8', errors='replace')
        except Exception:
            err_text = str(e)
        return jsonify({
            'status': f"{e.code} {e.reason}".strip(),
            'elapsed_ms': elapsed_ms,
            'mode': mode_desc,
            'headers': dict(e.headers.items()) if e.headers else {},
            'body': err_text,
        })
    except urllib.error.URLError as e:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        reason = str(e.reason)
        hint = ''
        if '10061' in reason or 'Connection refused' in reason:
            hint = '\n排查建议：连接被拒绝，请确认 VPN 软件已开启，且本地代理端口与地址（如 127.0.0.1:7890）正确。'
        elif 'timed out' in reason.lower():
            hint = '\n排查建议：请求超时，请检查 VPN 节点是否可用或尝试清空代理直连。'
        return jsonify({
            'error': f'网络/代理连接失败: {reason}{hint}',
            'elapsed_ms': elapsed_ms,
            'mode': mode_desc,
        })
    except Exception as e:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return jsonify({
            'error': f'请求失败: {str(e)}',
            'elapsed_ms': elapsed_ms,
            'mode': mode_desc,
        })


def parse_curl_command(raw_cmd: str):
    cleaned = re.sub(r'\\\r?\n', ' ', (raw_cmd or '').strip())
    if not cleaned:
        raise ValueError('请输入 cURL 命令')

    tokens = shlex.split(cleaned)
    if not tokens or tokens[0].lower() not in {'curl', 'curl.exe'}:
        raise ValueError('命令必须以 curl 开头')

    method = None
    url = ''
    headers = {}
    data_parts = []
    i = 1
    while i < len(tokens):
        tok = tokens[i]
        if tok in {'-X', '--request'} and i + 1 < len(tokens):
            method = tokens[i + 1].upper()
            i += 2
        elif tok.startswith('-X') and len(tok) > 2:
            method = tok[2:].upper()
            i += 1
        elif tok in {'-H', '--header'} and i + 1 < len(tokens):
            hdr = tokens[i + 1]
            if ':' in hdr:
                k, v = hdr.split(':', 1)
                headers[k.strip()] = v.strip()
            i += 2
        elif tok in {'-A', '--user-agent'} and i + 1 < len(tokens):
            headers['User-Agent'] = tokens[i + 1]
            i += 2
        elif tok in {'-b', '--cookie'} and i + 1 < len(tokens):
            headers['Cookie'] = tokens[i + 1]
            i += 2
        elif tok in {'-u', '--user'} and i + 1 < len(tokens):
            token = base64.b64encode(tokens[i + 1].encode('utf-8')).decode('ascii')
            headers['Authorization'] = f'Basic {token}'
            i += 2
        elif tok in {'-d', '--data', '--data-raw', '--data-binary', '--data-urlencode'} and i + 1 < len(tokens):
            data_parts.append(tokens[i + 1])
            i += 2
        elif tok == '--url' and i + 1 < len(tokens):
            url = tokens[i + 1]
            i += 2
        elif tok.startswith('http://') or tok.startswith('https://'):
            url = tok
            i += 1
        else:
            i += 1

    if not url:
        raise ValueError('未在 cURL 命令中找到有效的请求 URL')

    body = '&'.join(data_parts) if data_parts else ''
    if not method:
        method = 'POST' if body else 'GET'

    return {
        'method': method,
        'url': url,
        'headers': headers,
        'body': body,
    }


@app.route('/api/parse-curl', methods=['POST'])
def api_parse_curl():
    data = request.get_json(silent=True) or {}
    raw_cmd = str(data.get('curl', ''))
    try:
        return jsonify(parse_curl_command(raw_cmd))
    except Exception as e:
        return jsonify({'error': f'cURL 解析失败: {str(e)}'})


if __name__ == '__main__':
    print("🚀 程序员实用工具箱已启动！本机访问: http://127.0.0.1:5000 | 局域网访问: http://<本机IP>:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)