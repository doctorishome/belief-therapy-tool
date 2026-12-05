#!/usr/bin/env python3
"""Build the Nervous System section pages (members/nervous-system*.html).

Uses the head, menu, and footer of members/cognitive-errors.html so the pages
match the rest of the Counselors' Room. Re-runnable.
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
M = ROOT / "members"
base = (M / "cognitive-errors.html").read_text(encoding="utf-8")
err10 = (M / "cognitive-error-10-faulty-causal-reasoning.html").read_text(encoding="utf-8")

head_end = base.index('<div class="hero">')
HEAD = base[:head_end]
design_css = re.search(r'\.design\{.*?\.design \.more\{[^}]*\}', err10, re.S).group(0)
extra = design_css + "\n.order{counter-reset:o;list-style:none;padding:0;margin:12px 0}.order li{counter-increment:o;background:#fff;border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:0 8px 8px 0;padding:10px 14px 10px 48px;margin:8px 0;position:relative}.order li::before{content:counter(o);position:absolute;left:12px;top:9px;background:var(--navy);color:var(--gold);font:bold .85rem Arial,Helvetica,sans-serif;border-radius:50%;width:24px;height:24px;display:flex;align-items:center;justify-content:center}\n"
if ".order{" not in HEAD:
    HEAD = HEAD.replace("</style>", extra + "</style>", 1)
# The menu highlights Process; keep that (this section lives under the Process).
foot_start = base.index('<div class="foot">')
FOOT = base[foot_start:]
# base ends the .wrap div right before the foot
CAMPBELL = "https://doctorishome.github.io/belief-therapy-tool/counselors/theory/A-Christian-Integrated-Model-of-Psychopathology.pdf"


def page(title, eyebrow, h1, sub, back_href, back_text, body):
    h = HEAD
    h = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", h, count=1)
    hero = (f'<div class="hero"><div class="eyebrow">{eyebrow}</div><h1>{h1}</h1><p>{sub}</p></div>'
            f'<div class="wrap"><div class="back"><a href="{back_href}">&larr; {back_text}</a></div>\n')
    return h + hero + body + "</div>" + FOOT


def verse(ref, text):
    return f'<blockquote><p><strong>{ref} (BSB)</strong></p><p>{text}</p></blockquote>'


def design(survive, multiply, flourish):
    return ('<details class="design"><summary>Why God Built Us This Way</summary><div class="in">'
            '<p>God designed the body to help us survive and “be fruitful and multiply” (Gen. 1:28).</p>'
            f'<p><b>Survive:</b> {survive}</p><p><b>Multiply:</b> {multiply}</p><p><b>Flourish:</b> {flourish}</p>'
            f'<p class="more"><a href="{CAMPBELL}" target="_blank" rel="noopener">Learn more in A Christian Integrated Model of Psychopathology and Belief-Based Counseling</a></p>'
            '</div></details>')


def sec(h3, inner, step=None):
    s = f' <span class="step">{step}</span>' if step else ""
    return f'<div class="sec"><h3>{h3}{s}</h3>{inner}</div>\n'


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items):
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


FURTHER = ('<div class="note"><p><b>For further reading</b> (for counselors who want the research behind this section): '
           'Kozlowska, K., Walker, P., McLean, L., &amp; Carrive, P. (2015). '
           '<a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC4495877/" target="_blank" rel="noopener">Fear and the defense cascade: Clinical implications and management</a>. '
           '<i>Harvard Review of Psychiatry, 23</i>(4), 263–287. Free to read. It explains each stage, from alarm to freezing to shutdown, '
           'with case examples and treatment ideas.</p></div>\n')

HUB = "nervous-system.html"
PAGES = [
    ("nervous-system-switched-on.html", "Switched On", "The alarm: tense, watchful, braced for danger."),
    ("nervous-system-switched-off.html", "Switched Off", "Shutdown and freeze: numb, flat, withdrawn."),
    ("nervous-system-back-in-balance.html", "Back in Balance", "Calm and alert: the place where clear thinking returns."),
]


def nextprev(i):
    l = f'<a href="{PAGES[i-1][0]}">&larr; {PAGES[i-1][1]}</a>' if i > 0 else f'<a href="{HUB}">&larr; The Nervous System</a>'
    r = f'<a href="{PAGES[i+1][0]}">{PAGES[i+1][1]} &rarr;</a>' if i < len(PAGES) - 1 else f'<a href="{HUB}">The Nervous System &rarr;</a>'
    return f'<div class="nextprev">{l}{r}</div>'


# ---------------- Hub page ----------------
cards = "".join(
    f'<a class="card" href="{f}"><span class="n">{i+1}</span><h3>{t}</h3><p>{d}</p><span class="go">Open &rarr;</span></a>'
    for i, (f, t, d) in enumerate(PAGES))

hub_body = f'''<div class="intro"><h2>The Body’s Alarm System</h2>
<p>God built the body with an alarm system to keep us alive. When we sense danger, whether the danger is real or not, the alarm switches on. When the danger is overwhelming, the body can switch off and shut down. When we are safe, the body settles back into balance.</p>
<p>Which of these three settings a person is in shapes how they think, feel, and act. When the alarm gets stuck on, or stuck off, the cognitive errors grow louder and false beliefs take root. That is why counseling often has to begin with the body before it can reach the mind.</p>
</div>
<h2>The Three Settings</h2>
<div class="grid">{cards}</div>
<h2>God’s Gift: The Thinking Brain</h2>
<div class="sec"><p>God did not leave us at the mercy of our alarm system. He also created the higher, thinking parts of the brain, especially the front of the brain behind the forehead. These are the parts that reason, weigh evidence, remember God’s promises, make plans, and choose a response.</p>
<p>The alarm system is fast and primitive. It acts first and asks questions later. The thinking brain is slower, but it is wiser. It can look at the alarm and ask, “Is this danger real? Is it as big as it feels? What is true here?” When it does, it can calm the alarm. Brain research supports this: when people look at a situation in a new and more accurate way, the brain’s fear response quiets down.</p>
<p>The two parts of the brain talk to each other in both directions. When the alarm is loud, it can drown out clear thinking. When clear thinking is strengthened, it can tame the alarm. This is the promise of counseling. New insight, honest challenges to frightening thoughts, and the truth of Scripture all strengthen the thinking brain, so that it can bring the body back into balance.</p>
<p>Scripture describes this kind of change:</p>
{verse("Romans 12:2", "Do not be conformed to this world, but be transformed by the renewing of your mind. Then you will be able to test and approve what is the good, pleasing, and perfect will of God.")}
{verse("2 Timothy 1:7", "For God has not given us a spirit of fear, but of power, love, and self-control.")}
<p>The goal is not to get rid of the alarm. God made it, and it still protects us. The goal is balance: an alarm that sounds when it should, and quiets when the danger has passed.</p></div>
<h2>The Order of Care</h2>
<ol class="order">
<li><b>Calm the body.</b> Slow breathing, relaxation, and making life more predictable and controllable.</li>
<li><b>Correct the thinking.</b> Identify, challenge, and replace the <a href="cognitive-errors.html">Ten Cognitive Errors</a>.</li>
<li><b>Replace the false beliefs.</b> Identify, challenge, and replace the false beliefs with the truth of Scripture.</li>
</ol>
{FURTHER}<div class="note"><p>Dr. Campbell’s full model, showing how the nervous system, the thinking brain, learning, and reinforcement fit together to explain most mental disorders, is in <a href="{CAMPBELL}" target="_blank" rel="noopener">A Christian Integrated Model of Psychopathology and Belief-Based Counseling</a>.</p></div>
'''
(M / HUB).write_text(page("The Nervous System | Belief Counseling", "Belief Counseling for Counselors",
                          "The Nervous System", "How the body’s alarm shapes thinking, beliefs, and distress.",
                          "cognitive-errors.html", "The Ten Cognitive Errors", hub_body), encoding="utf-8")

# ---------------- Switched On ----------------
on = (
    sec("Recognize It", "<p>The alarm switches on when the brain senses danger, whether the danger is real or not. The heart speeds up, breathing gets quick and shallow, muscles tighten, and the person becomes watchful and on edge.</p>"
        "<p>Once on, the alarm does not switch off easily. Its message is: <b>“Don’t let down, or something dreadful might happen.”</b> It tends to stay on until the danger has clearly passed. In a panic attack, it can be very hard to switch off.</p>"
        "<h4>What turns it on</h4><p>Anything <b>unpredictable</b> or <b>uncontrollable</b>: a snake or spider, a sudden noise, an uncertain diagnosis, a job that might be lost, a spouse whose moods cannot be predicted. Lack of control and lack of prediction raise anxiety. Control and prediction lower it.</p>"
        "<h4>What clients say</h4>" + ul(["“I can’t relax.”", "“I always feel like something bad is about to happen.”", "“My mind won’t stop racing.”", "“I can’t think straight.”"]))
    + sec("What It Does to Thinking", "<p>When the alarm is on, the primitive survival system takes over and clear, reasoned thinking goes partly offline. It can feel as if the alarm hijacks our thinking. That is why a client in a panic cannot simply reason their way out.</p>"
          "<p>The cognitive errors grow louder, especially:</p>" + ul(["<a href=\"cognitive-error-02-catastrophizing.html\">Catastrophizing</a>: “This will be a disaster.”", "<a href=\"cognitive-error-08-fortune-telling.html\">Fortune Telling</a>: “I know it will go wrong.”", "<a href=\"cognitive-error-07-mind-reading.html\">Mind Reading</a>: “They’re angry with me.”", "<a href=\"cognitive-error-06-emotional-reasoning.html\">Emotional Reasoning</a>: “I feel afraid, so I must be in danger.”"]))
    + sec("Where We See It", ul(["Generalized anxiety and worry", "Panic attacks", "Phobias", "Trauma and PTSD", "Anger and irritability", "Sleep problems"]))
    + design("The alarm kept people alive. It is better to run from a stick that looks like a snake than to step on a snake.",
             "Parents stay watchful over their children, which protects the next generation.",
             "In a mostly safe modern world, the alarm goes off too often and stays on too long. We flourish when it sounds only when it should.")
    + sec("What Helps", ol(["<b>Calm the body first.</b> Slow, deep breathing (breathing out longer than breathing in), muscle relaxation, and prayer. The body must settle before the thinking brain can do its work.",
                            "<b>Make life more predictable and controllable.</b> Regular routines, clear plans, knowing what to expect, and focusing on what the client can control.",
                            "<b>Keep the setting quiet, calm, and predictable.</b> Less noise, fewer surprises, and less chaos, in the counseling room and at home, give the alarm less to react to.",
                            "<b>With trauma survivors, use simple breathing rather than guided imagery, hypnosis, or deep relaxation.</b> “Letting go” can bring back terrible memories. Simple breathing keeps the client in control.",
                            "<b>Let survivors decide when and how much to talk about what happened.</b> Listen when they choose to speak, and do not push them back into it. Deliberate work on trauma memories belongs with a trained trauma counselor.",
                            "<b>Then work on the thinking.</b> Once calmer, identify and challenge the cognitive errors that keep the alarm going.",
                            "<b>Then replace the false beliefs</b> that tell the client the world is never safe."]))
    + sec("Scripture", verse("Philippians 4:6–7", "Be anxious for nothing, but in everything, by prayer and petition, with thanksgiving, present your requests to God. And the peace of God, which surpasses all understanding, will guard your hearts and your minds in Christ Jesus.")
          + verse("Psalm 4:8", "I will lie down and sleep in peace, for You alone, O LORD, make me dwell in safety."))
    + sec("Practice: Behavioral Assignment", "<p>Each day this week:</p>" + ol(["Practice slow breathing for five minutes: breathe in for a count of four, and out for a count of six.", "When you notice the alarm switching on, rate it from 0 to 10.", "Ask: “What is unpredictable or out of my control right now? What one part can I predict or control?”", "Breathe slowly again and rate the alarm a second time. Notice that it comes down."]))
    + nextprev(0)
)
(M / PAGES[0][0]).write_text(page("Switched On | The Nervous System", "The Nervous System · Setting 1 of 3", "Switched On",
                                  "The alarm: tense, watchful, braced for danger.", HUB, "The Nervous System", on), encoding="utf-8")

# ---------------- Switched Off ----------------
off = (
    sec("Recognize It", "<p>When danger feels overwhelming, or when a person has been stressed for too long, the body can switch off. Energy drops, feelings go numb or flat, and the person pulls away from people and activity.</p>"
        "<h4>Freeze</h4><p>When danger is extreme and there is no way to fight or run, the body may freeze. It shuts down and shuts out what is happening, so that the fear does not grow even greater. Many survivors of assault describe freezing. Freezing is wired in. <b>It is not consent, and it is not weakness.</b> Many survivors carry shame for “not fighting back.” Counselors can help them understand that their body was trying to protect them.</p><p><b>Where freezing comes from.</b> Freezing is wired deep in the brain, below conscious thought. The brain’s threat detector (the amygdala) signals an ancient part of the brainstem, which stills the body, slows the heart, and dulls pain. This is why a person cannot simply decide to fight back. The thinking brain at the front of the head is what helps release the freeze afterward.</p>"
        "<h4>Dissociation</h4><p>In some people, the mind shuts out the terrifying experience and keeps going in the present, almost as if it were living in two separate worlds. This lets the person keep functioning. But when stress rises, the person may be pulled back into the frightening world.</p>"
        "<h4>Depression: shutdown over time</h4><p>Depression looks like the body is switched off: low energy, flat feelings, pulling away from people. But underneath, the alarm is often still running, while the body’s calming system is weak. That is one reason anxiety and depression so often come together.</p>"
        "<p>Depression can be understood as a protective response that has become stuck. When struggle seems useless, the body pulls back to save its strength and wait. Research on <b>learned helplessness</b> found that animals given shocks they could not control or escape stopped trying, even after escape became possible. People do the same. When nothing they do seems to make a difference, they give up.</p>"
        "<p>The three responses can be seen as steps:</p>" + ul(["<b>Switched on (anxiety):</b> “I might be able to escape this danger.”", "<b>Frozen (shutdown in the moment):</b> “I can’t escape this danger right now.”", "<b>Depression (shutdown over time):</b> “Nothing I do makes a difference.”"]) + 
        "<p>In each case, the body is doing what God designed it to do, but it has become stuck. That is why restoring a sense of <b>control</b> and <b>predictability</b>, even in small steps, is so important in treating depression.</p>"
        "<h4>What clients say</h4>" + ul(["“I don’t feel anything.”", "“Nothing matters.”", "“I can’t get started.”", "“It’s like I’m watching my life from far away.”"]))
    + sec("What It Does to Thinking", "<p>When the body is switched off, thinking becomes slow, flat, and hopeless. The cognitive errors that grow louder include:</p>" + ul(["<a href=\"cognitive-error-01-all-or-none-thinking.html\">All-or-None Thinking</a>: “There’s no hope.”", "<a href=\"cognitive-error-03-overgeneralization.html\">Overgeneralization</a>: “Nothing ever works out for me.”", "<a href=\"cognitive-error-08-fortune-telling.html\">Fortune Telling</a>: “It will never get better.”", "<a href=\"cognitive-error-04-selective-attention.html\">Selective Attention</a>: seeing only what is wrong."]))
    + sec("Where We See It", ul(["Depression and hopelessness", "Freezing during extreme danger", "Dissociation", "Trauma and long-term stress", "Exhaustion and burnout"]))
    + design("When fighting or running was impossible, freezing could save a life. Many predators lose interest in prey that appears dead, and the body dulls pain while frozen. Shutting down also protected the mind from overwhelming terror.",
             "Rest and withdrawal after great loss or effort allowed a person to recover strength to go on caring for family.",
             "Shutdown is meant to be temporary. We flourish when the body comes back online and re-engages with life and people.")
    + sec("What Helps", ol(["<b>Start small and predictable.</b> One small step each day, planned in advance: a short walk, a shower, a phone call. Each completed step shows the client that what they do <i>does</i> make a difference, which counters helplessness.",
                            "<b>Move the body.</b> Gentle activity brings the body back online.",
                            "<b>Reconnect with people.</b> Safe, caring relationships help the body feel safe enough to come back.",
                            "<b>Then work on the thinking and the false beliefs</b> that tell the client there is no hope.",
                            "<b>Be patient and gentle.</b> When God cared for Elijah in his despair, He first let him sleep and gave him food before He spoke to him (1 Kings 19:5–8)."]))
    + sec("Scripture", verse("Psalm 42:5", "Why are you downcast, O my soul? Why the unease within me? Put your hope in God, for I will yet praise Him for the salvation of His presence.")
          + verse("Matthew 11:28", "Come to Me, all you who are weary and burdened, and I will give you rest."))
    + sec("Practice: Behavioral Assignment", "<p>Each day this week:</p>" + ol(["The night before, choose one small, specific step for tomorrow.", "Do the step, even if you don’t feel like it. Feelings often follow action.", "Rate your energy from 0 to 10 before and after.", "Write down one thing you noticed, enjoyed, or were thankful for."]))
    + FURTHER
    + nextprev(1)
)
(M / PAGES[1][0]).write_text(page("Switched Off | The Nervous System", "The Nervous System · Setting 2 of 3", "Switched Off",
                                  "Shutdown and freeze: numb, flat, withdrawn.", HUB, "The Nervous System", off), encoding="utf-8")

# ---------------- Back in Balance ----------------
bal = (
    sec("Recognize It", "<p>In balance, the body is calm but awake. Breathing is slow and even, the muscles are relaxed, and the person can think clearly, feel their feelings without being overwhelmed, and connect with others.</p>"
        "<p>Balance does not mean the alarm never sounds. Healthy people move between alarm and calm as life requires. The problem is getting <b>stuck</b>, either switched on or switched off.</p>"
        "<h4>What clients say</h4>" + ul(["“I can think again.”", "“I feel more like myself.”", "“It was hard, but I handled it.”"]))
    + sec("Why It Matters in Counseling", "<p>Counseling works best in balance. When the body is calm, the thinking brain is back online. Now the client can notice cognitive errors, weigh evidence, gain new insight, and receive the truth of Scripture.</p>"
          "<p>God created the thinking brain to tame the alarm. Each time a client challenges a frightening thought and finds the truth, the thinking brain grows stronger, and the alarm learns that it can quiet down. Over time, this restores balance. It frees the client from the tyranny of the alarm system.</p>")
    + design("A body that can calm down after danger saves its strength for the next real threat.",
             "Calm, connected people form secure families and raise children who feel safe.",
             "In balance, we can think, love, work, and worship freely. This is the healthy way God designed us to live.")
    + sec("The Order of Care", "<ol class=\"order\"><li><b>Calm the body.</b> Slow breathing, relaxation, prayer, and making life more predictable and controllable. Or, if switched off, small steps back into activity.</li><li><b>Correct the thinking.</b> Identify, challenge, and replace the <a href=\"cognitive-errors.html\">Ten Cognitive Errors</a>.</li><li><b>Replace the false beliefs</b> with the truth of Scripture.</li></ol>")
    + sec("Scripture", verse("Isaiah 26:3", "You will keep in perfect peace the steadfast of mind, because he trusts in You.")
          + verse("Philippians 4:8", "Finally, brothers, whatever is true, whatever is honorable, whatever is right, whatever is pure, whatever is lovely, whatever is admirable—if anything is excellent or praiseworthy—think on these things."))
    + sec("Practice: Behavioral Assignment", "<p>Three times a day this week, stop and ask:</p>" + ol(["“Which setting am I in right now: switched on, switched off, or in balance?”", "“What might have moved me there?”", "If switched on: breathe slowly for two minutes. If switched off: take one small action. If in balance: thank God for it.", "Write down what you noticed."]))
    + nextprev(2)
)
(M / PAGES[2][0]).write_text(page("Back in Balance | The Nervous System", "The Nervous System · Setting 3 of 3", "Back in Balance",
                                  "Calm and alert: the place where clear thinking returns.", HUB, "The Nervous System", bal), encoding="utf-8")
print("built", HUB, *[p[0] for p in PAGES])
