"""Import dated sound-usage observations from an authorized Feigua account."""

import csv
import re
from datetime import date, timedelta
from urllib.parse import urlsplit


UNITS = {'抖音': '新增使用人数', '快手': '新增作品数'}


def public_url(value):
    parsed = urlsplit(value)
    if parsed.scheme not in ('http', 'https') or not parsed.hostname or parsed.username or parsed.password or any(c.isspace() for c in value):
        raise ValueError('链接需要完整 HTTP(S) 地址')
    return value


def read_usage(path, today):
    result = {'rows': [], 'notes': []}
    if path is None or not path.is_file():
        result['notes'].append('等待飞瓜数据。抖音统计每日新增使用人数，快手统计每日新增作品数。')
        return result
    records, conflicts = {}, set()
    try:
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            fields = set(reader.fieldnames or [])
            if not {'平台', '日期', '原声ID', '音乐名称', '数据来源'} <= fields or not fields.intersection(UNITS.values()):
                raise ValueError('表头缺少原声标识、日期、数据来源或新增指标')
            for number, row in enumerate(reader, 2):
                try:
                    platform = row['平台'].strip()
                    metric = UNITS[platform]
                    day = date.fromisoformat(row['日期'].strip())
                    if day > today or day < today - timedelta(days=1):
                        continue
                    sound_id, title = row['原声ID'].strip(), row['音乐名称'].strip()
                    value = row.get(metric, '').strip()
                    if not sound_id or not title or not re.fullmatch(r'(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)', value):
                        raise ValueError('曲名、原声 ID 或所选平台的新增整数缺失')
                    link = public_url(row['数据来源'].strip())
                    sample = (row.get('代表作链接') or '').strip()
                    item = {'platform': platform, 'date': day.isoformat(), 'sound_id': sound_id, 'title': title,
                            'metric': metric, 'count': int(value.replace(',', '')), 'url': link,
                            'example_url': public_url(sample) if sample else ''}
                    key = (platform, sound_id, day)
                    if key in records and records[key]['count'] != item['count']:
                        conflicts.add(key)
                        raise ValueError('同日同原声读数相冲突，请复核')
                    records[key] = item
                except (ValueError, KeyError, AttributeError) as error:
                    result['notes'].append(f'第 {number} 行未采用（{error}）。')
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        result['notes'].append(f'原声增量文件读取失败（{error}）。')
        return result
    rows = [v for k, v in records.items() if k not in conflicts]
    result['rows'] = sorted(rows, key=lambda r: (r['platform'], r['date'], r['count']), reverse=True)
    for platform in UNITS:
        if not any(r['platform'] == platform for r in result['rows']):
            result['notes'].append(f'{platform}没有今天或昨天的有效增量记录。')
    return result
