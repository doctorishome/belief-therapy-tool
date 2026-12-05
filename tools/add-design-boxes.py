"""Replace 'Why the brain does this' on the ten cognitive error pages with a
click-to-open 'Why God Built Us This Way' box (Survive / Multiply / Flourish).
Safe to re-run: it replaces an existing box too."""
import re, glob, os
P = os.path.join(os.path.dirname(__file__), '..', 'members') + '/'
CM = 'https://doctorishome.github.io/belief-therapy-tool/counselors/theory/A-Christian-Integrated-Model-of-Psychopathology.pdf'

D = {
 1: ("God made the brain to sort the world quickly into safe or dangerous, run or stay. In a moment of danger there was no time for shades of gray.",
     "Clear lines between “us” and “them” helped families and small groups protect their own.",
     "Life is rarely all or nothing. Seeing degrees and exceptions lets us give grace to ourselves and to others, as God does."),
 2: ("Assuming the worst kept early people alive. The one who treated every rustle in the grass as a predator lived to see another day.",
     "Fear for loved ones moved parents to guard their children and their family’s future.",
     "Prudence without worry: we plan wisely, then trust God with tomorrow (Matt. 6:34)."),
 3: ("One poisonous berry or one snakebite was enough to learn from. Learning fast from a single experience protected life.",
     "Lessons passed quickly to children and the rest of the group, keeping the next generation safe.",
     "One hurt need not become a rule for all of life. God’s view is wider than ours (1 Kings 19:18)."),
 4: ("The eyes lock onto the threat in the grass and ignore the flowers. Focusing on danger protected life.",
     "Watching closely for signs of rejection helped a person stay accepted in the family and group.",
     "We can choose what we dwell on: whatever is true, honorable, and right (Phil. 4:8)."),
 5: ("Holding firmly to what had already kept us alive saved time and energy. There was no need to re-test every belief each day.",
     "Shared beliefs held families and groups together and gave them a common way of life.",
     "Truth matters more than being right. We stay teachable and hear more than one side (Prov. 18:17)."),
 6: ("Fear meant “act now, think later.” Treating a feeling as fact made quick escape possible.",
     "Strong feelings bond parents to children and husbands to wives.",
     "Feelings inform us, but they do not rule us. God, not our feelings, judges the heart (Jer. 17:9–10)."),
 7: ("Guessing a stranger’s intentions could warn of an attack before it came.",
     "Reading the unspoken needs of a spouse or child strengthens family bonds.",
     "We ask instead of assume. Only a person truly knows his own thoughts (1 Cor. 2:11)."),
 8: ("Predicting danger allowed people to prepare before it arrived.",
     "Planning ahead protected the family’s food, shelter, and future.",
     "We plan responsibly but hold our plans loosely: “If the Lord is willing” (James 4:15)."),
 9: ("Taking responsibility kept a person alert to his own mistakes and their dangers.",
     "Caring how others felt, and assuming one might be the cause, kept peace in the family and group.",
     "We carry one another’s burdens, but each person carries his own load (Gal. 6:2, 5)."),
 10: ("Linking events (“I ate this, then got sick”) prevented harm the next time.",
     "Customs and cautions built on those links protected the next generation.",
     "We stay humble about causes, especially about God’s purposes. Suffering is not always punishment (John 9:3)."),
}

CSS = ('.design{background:#faf6ec;border:1.5px solid var(--gold);border-radius:8px;margin:12px 0 4px;padding:0}'
       '.design summary{cursor:pointer;padding:10px 14px;font-weight:bold;color:var(--navy);list-style:none}'
       '.design summary::-webkit-details-marker{display:none}'
       '.design summary::before{content:"\\25B8  ";color:var(--gold)}.design[open] summary::before{content:"\\25BE  "}'
       '.design .in{padding:0 16px 12px}.design p{margin:6px 0}.design b{color:var(--navy)}'
       '.design .more{font-size:.92em}')

def box(i):
    s, m, f = D[i]
    return ('<details class="design"><summary>Why God Built Us This Way</summary><div class="in">'
            '<p>God designed the brain to help us survive and “be fruitful and multiply” (Gen. 1:28). '
            'This error is that good design misfiring in modern life.</p>'
            f'<p><b>Survive:</b> {s}</p><p><b>Multiply:</b> {m}</p><p><b>Flourish:</b> {f}</p>'
            f'<p class="more"><a href="{CM}" target="_blank" rel="noopener">Learn more in A Christian Integrated Model of Psychopathology and Belief-Based Counseling</a></p>'
            '</div></details>')

for path in sorted(glob.glob(P + 'cognitive-error-[0-9][0-9]-*.html')):
    i = int(re.search(r'cognitive-error-(\d\d)', path).group(1))
    h = open(path, encoding='utf-8').read()
    if '.design{' not in h:
        h = h.replace('</style>', CSS + '</style>', 1)
    h, n1 = re.subn(r'<details class="design">.*?</details>', lambda m: box(i), h, flags=re.S)
    if not n1:
        h, n2 = re.subn(r'<h4>Why the brain does this</h4>\s*(<p>.*?</p>|<ul>.*?</ul>)+', lambda m: box(i), h, count=1, flags=re.S)
        assert n2 == 1, path
    open(path, 'w', encoding='utf-8').write(h)
    print('ok', i)
