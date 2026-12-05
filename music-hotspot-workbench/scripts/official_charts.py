"""Official public chart pages used by the music workbench."""

import csv
import io
import json
import re
from datetime import date, datetime
from email.utils import parsedate_to_datetime
from html import unescape


QQ = {
    'qq_douyin': ('抖音热歌榜', 60),
    'qq_rise': ('飙升榜', 62),
    'qq_identify': ('听歌识曲榜', 67),
}
KUGOU = {
    'kugou_rise': ('酷狗飙升榜', 'https://www.kugou.com/yy/html/rank.html', 6666),
    'kugou_identify': ('酷狗识曲榜', 'https://www.kugou.com/yy/rank/home/1-37361.html?from=rank', 37361),
}
NETEASE = {
    'netease_hot': ('热歌榜', 3778678),
    'netease_new': ('新歌榜', 3779629),
    'netease_rise': ('飙升榜', 19723756),
}
PUBLIC = {
    **{k: ('QQ 音乐' + name, f'https://y.qq.com/n/ryqq_v2/toplist/{i}') for k, (name, i) in QQ.items()},
    **{k: (name, url) for k, (name, url, _) in KUGOU.items()},
    **{k: ('网易云' + name, f'https://music.163.com/discover/toplist?id={i}') for k, (name, i) in NETEASE.items()},
}
SUPPLEMENT = {
    'shazam_cn': ('Shazam 中国识曲七日榜', 'https://www.shazam.com/charts/top-200/china'),
    'apple_cn': ('Apple Music 中国热门歌曲', 'https://rss.marketingtools.apple.com/api/v2/cn/music/most-played/100/songs.json'),
}


def qq_rows(page, name, url):
    for script in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', page, re.S):
        for item in json.loads(script).get('@graph', []):
            if (item.get('@type'), item.get('name'), item.get('url')) != ('ItemList', name, url):
                continue
            rows = [
                {'rank': row['position'], 'title': row['item']['name'], 'url': row['item']['url'],
                 'artists': [a['name'] for a in row['item']['byArtist']]}
                for row in item['itemListElement']
            ]
            return rows, item['dateModified'], item.get('numberOfItems')
    raise ValueError('QQ 音乐官网未提供指定榜单的公开曲目')


def kugou_rows(page, board_id):
    if not re.search(r"rankid\s*:\s*'" + str(board_id) + "'", page):
        raise ValueError('酷狗官网榜号不符')
    period = re.search(r'class="rank_update">\s*([\d-]+)\s*更新', page)
    if not period:
        raise ValueError('酷狗缺少榜期')
    rows = []
    for block in re.findall(r'<li\b[^>]*\bdata-eid="[^"]+"[^>]*>.*?</li>', page, re.S):
        rank = re.search(r'class="pc_temp_num">\s*(?:<strong>)?\s*(\d+)', block)
        song = re.search(r'<a\s+href="(https://www\.kugou\.com/mixsong/[^"]+)"[^>]*>\s*([^<]+)<span[^>]*>\s*-\s*([^<]+)</span>', block, re.S)
        if not rank or not song:
            raise ValueError('酷狗榜位或曲目字段不完整')
        rows.append({'rank': int(rank[1]), 'url': song[1], 'title': unescape(song[2]).strip(),
                     'artists': [part.strip() for part in unescape(song[3]).split('、')]})
    total = re.search(r"\btotal\s*:\s*'(\d+)'", page)
    return rows, period[1], int(total[1]) if total else None


def netease_rows(page, name, today):
    if f'<title>{name} - 排行榜 - 网易云音乐' not in page:
        raise ValueError('网易云官网榜名不符')
    period = re.search(r'最近更新[：:]\s*(\d+)月(\d+)日', page)
    data = re.search(r'<textarea\b[^>]*\bid="song-list-pre-data"[^>]*>(.*?)</textarea>', page, re.S)
    if not period or not data:
        raise ValueError('网易云官网缺少榜期或曲目')
    month, day = map(int, period.groups())
    year = today.year - ((month, day) > (today.month, today.day))
    released = date(year, month, day).isoformat()
    songs = json.loads(unescape(data[1]))
    rows = [{'rank': rank, 'title': song['name'], 'artists': [a['name'] for a in song['artists']],
             'url': f'https://music.163.com/song?id={song["id"]}'} for rank, song in enumerate(songs, 1)]
    return rows, released, None


def shazam_rows(page):
    lines = list(csv.reader(io.StringIO(page.lstrip('\ufeff').strip())))
    if len(lines) < 3 or not lines[0] or lines[1] != ['Rank', 'Artist', 'Title']:
        raise ValueError('Shazam 未返回带榜期的识曲 CSV')
    label = lines[0][0]
    if '[performance over the past 7 days]' not in label:
        raise ValueError('Shazam 榜期口径待核')
    # The publisher supplies an English calendar date in its CSV header.
    released = parsedate_to_datetime(label.split(' [')[0] + ' 00:00:00 +0000').date().isoformat()
    rows = [{'rank': int(rank), 'title': title, 'artists': [artist]} for rank, artist, title in lines[2:] if rank.strip()]
    return rows, released, None


def read_public_chart(key, now, download, validate_tracks):
    name, url = (PUBLIC if key in PUBLIC else SUPPLEMENT)[key]
    source = 'https://www.shazam.com/services/charts/csv/top-200/china' if key == 'shazam_cn' else url
    page = download(source, user_agent='Mozilla/5.0')
    if key in QQ:
        rows, released, total = qq_rows(page, QQ[key][0], url)
    elif key in KUGOU:
        rows, released, total = kugou_rows(page, KUGOU[key][2])
    elif key in NETEASE:
        rows, released, total = netease_rows(page, NETEASE[key][0], now.date())
    elif key == 'shazam_cn':
        rows, released, total = shazam_rows(page)
    else:
        feed = json.loads(page)['feed']
        if feed['country'] != 'cn':
            raise ValueError('Apple Music 地区不符')
        released = parsedate_to_datetime(feed['updated']).astimezone(now.tzinfo).isoformat()
        rows = [{'rank': i, 'title': r['name'], 'artists': [r['artistName']], 'url': r['url']}
                for i, r in enumerate(feed['results'], 1)]
        total = None
    datetime.fromisoformat(released)
    return {'name': name, 'status': 'available', 'source': source, 'board_url': url,
            'provider': '官网', 'captured_at': now.isoformat(), 'released_at': released,
            'reported_total': total, 'tracks': validate_tracks({'tracks': rows})}
