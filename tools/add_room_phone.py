#!/usr/bin/env python3
"""Add the Counselors' Room phone script (counselors/room-phone.js) to every Room page.

The script gives phones a large "Menu" button in place of the row of small menu links, and,
inside the Wix For Counselors page, tells the Wix page how tall the page is so the box can
grow to fit on phones. Safe to run again: pages that already have the tag are skipped.
Run from the repository root:  python3 tools/add_room_phone.py
"""
import glob, re

TAG = '<script src="/belief-therapy-tool/counselors/room-phone.js" defer></script>'
SKIP = {
    'counselors/room-nav.html',            # fixed 116px Wix strip on /counselor-scriptures
    'counselors/email-client-button.html',  # small button embed
}

files = sorted(set(glob.glob('counselors/**/*.html', recursive=True)
                   + glob.glob('members/*.html') + ['lie-finder/app.html']))
added = 0
for f in files:
    if f in SKIP:
        continue
    s = open(f, encoding='utf-8').read()
    if 'room-phone.js' in s or '</head>' not in s:
        continue
    s = s.replace('</head>', TAG + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    added += 1
print('added to', added, 'pages')
