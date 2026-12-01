/* Book library data. To add a book, copy one block below and change it.
   asin: the 10-character code from the Amazon address (after /dp/). For most paperbacks it is the ISBN-10.
   topics: one or more topic codes from TOPICS.  for: "counselors", "clients", or "both".
   cover: leave out to use the free Open Library cover; give a file name for Dr. Campbell's own covers. */
var AMAZON_TAG = "beliefcounsel-20";   /* Dr. Campbell's Amazon Associates tracking ID, e.g. "something-20" */
var TOPICS = [
 {id:"campbell",  name:"Dr. Campbell’s Books", color:"#12284c", blurb:"Pearls, Godly Counsel, and Christlike."},
 {id:"belief",    name:"Belief Counseling: Lies We Believe", color:"#8a3b12", blurb:"Books on the false beliefs that hurt us, and the truth that sets us free."},
 {id:"ccbt",      name:"Christian Cognitive-Behavioral Therapy", color:"#1f6f5c", blurb:"Integrating CBT with Christian faith."},
 {id:"cbt",       name:"Cognitive Therapy and CBT", color:"#3b4f8a", blurb:"Clinical references from cognitive-behavioral therapy."},
 {id:"scripture", name:"Scripture and Devotional Resources", color:"#7a5a12", blurb:"Finding God’s Word for life’s struggles."},
 {id:"anxiety",   name:"Anxiety and Worry", color:"#2f6f8f", blurb:"Help for fear, worry, and panic."},
 {id:"depression",name:"Depression", color:"#5b4a8a", blurb:"Hope and help for depression."},
 {id:"grief",     name:"Grief and Loss", color:"#4a5d6b", blurb:"Walking through the death of a loved one."},
 {id:"trauma",    name:"Trauma and Abuse", color:"#7a2f45", blurb:"Healing after trauma and abuse."},
 {id:"marriage",  name:"Marriage and Family", color:"#a0522d", blurb:"Building healthy marriages and families."},
 {id:"addiction", name:"Addiction and Recovery", color:"#2e6b3a", blurb:"Freedom from alcohol, drugs, and other addictions."},
 {id:"suffering", name:"Suffering and Faith", color:"#6b4f2f", blurb:"When pain and God’s goodness seem hard to reconcile."},
 {id:"practice",  name:"Counseling Practice and Ethics", color:"#44505f", blurb:"For the counselor’s own work."}
];
var BOOKS = [
 {title:"Christlike: Walking the Walk", author:"Dr. Brian Campbell, with Rev. Jim Angelakos", asin:"1456309684", topics:["campbell"], for:"both", cover:"../belief-cards/books/christlike-cover.jpg", note:"A picture of the mentally healthy Christian, based on the characteristics of Christ."},
 {title:"Cognitive Therapy of Personality Disorders", author:"Aaron T. Beck, Denise D. Davis, and Arthur Freeman", asin:"1462525814", topics:["cbt"], for:"counselors", note:"A clinical reference on the core beliefs behind personality patterns."},
 {title:"Godly Counsel: Scriptures for Today’s World", author:"Dr. Brian Campbell, with Rev. Jim Angelakos", asin:"1456321552", topics:["campbell","scripture"], for:"both", cover:"../belief-cards/books/godly-counsel-cover.jpg", note:"Scripture lessons on 33 of life’s most common struggles, such as anxiety, depression, anger, and grief."},
 {title:"The Lies We Believe: Renew Your Mind and Transform Your Life", author:"Dr. Chris Thurman", asin:"0785226338", topics:["belief"], for:"both", note:"A classic on the lies we believe about ourselves, others, life, and God, and the truths that replace them."},
 {title:"Pearls: Scriptures to Live By", author:"Dr. Brian Campbell", asin:"0963673025", topics:["campbell","scripture"], for:"both", note:"A mental-health concordance of the Bible: Scriptures organized into 172 topics for the struggles people bring to counseling."},
 {title:"The Problem of Pain", author:"C. S. Lewis", asin:"0060652969", topics:["suffering"], for:"both", note:"A classic Christian answer to why a good and all-powerful God allows pain."},
 {title:"When God Doesn’t Make Sense", author:"Dr. James Dobson", asin:"1414371152", topics:["suffering"], for:"clients", note:"Help for believers whose suffering doesn’t fit what they expected of God."},
 {title:"The Lies We Believe Workbook", author:"Dr. Chris Thurman", asin:"0310112141", topics:["belief"], for:"clients", note:"A 25-lesson workbook based on The Lies We Believe, for recognizing faulty beliefs and replacing them with truth, alone or in a group."},
 {title:"Lies We Believe About God", author:"Wm. Paul Young", asin:"1501128965", topics:["belief"], for:"both", note:"The author of The Shack examines 28 common assumptions about God and asks whether some of them are false."},
 {title:"The Lies Couples Believe: How Living the Truth Transforms Your Marriage", author:"Dr. Chris Thurman", asin:"1434709051", topics:["belief","marriage"], for:"clients", note:"The ten most common lies couples believe, and God\u2019s truths that replace them for a closer marriage."},
 {title:"Lies Women Believe: And the Truth that Sets Them Free", author:"Nancy DeMoss Wolgemuth", asin:"0802425348", topics:["belief"], for:"clients", cover:"https://covers.openlibrary.org/b/id/9206712-M.jpg", note:"A bestselling guide to recognizing the common lies women believe and countering them with God\u2019s truth."},
 {title:"Lies Young Women Believe: And the Truth that Sets Them Free", author:"Nancy DeMoss Wolgemuth and Dannah Gresh", asin:"0802415288", topics:["belief"], for:"clients", note:"The lies teen and young adult women believe, drawn from a nationwide survey, and the truth that answers them."},
 {title:"Lies Young Women Believe Study Guide", author:"Nancy DeMoss Wolgemuth and Dannah Gresh, with Erin Davis", asin:"080241527X", topics:["belief"], for:"clients", note:"A companion study guide with daily readings, reflection questions, and small-group discussion questions."},
 {title:"60 Scriptures You Can Pray: Going to God\u2019s Word for Guidance, Deliverance, Thanksgiving, and More", author:"Danika Cooley", asin:"B0FF1FPGK4", topics:["scripture"], for:"clients", cover:"https://covers.openlibrary.org/b/isbn/9798887696089-M.jpg?default=false", note:"A 60-day devotional that teaches eight kinds of biblical prayer by praying the words of Scripture."},
 {title:"My Utmost for His Highest: Updated Language Edition", author:"Oswald Chambers, edited by James Reimann", asin:"1627078754", topics:["scripture"], for:"both", note:"The classic daily devotional: 365 short readings that call the reader to a deeper walk with the Lord."},
 {title:"Trusting God with Today: A Daily Devotional", author:"Dr. Charles F. Stanley", asin:"1400237904", topics:["scripture"], for:"clients", note:"365 daily devotions, each with a Bible verse, a prayer, and a short teaching on trusting God in hard times."},
 {title:"Breath as Prayer: Calm Your Anxiety, Focus Your Mind, and Renew Your Soul", author:"Jennifer Tucker, foreword by Ann Voskamp", asin:"1400234581", topics:["anxiety","scripture"], for:"clients", note:"More than 80 short Scripture-based breath prayers that pair slow breathing with God\u2019s Word to calm an anxious body and mind."},
 {title:"Anxiety: Knowing God\u2019s Peace (31-Day Devotionals for Life)", author:"Paul Tautges", asin:"1629956228", topics:["anxiety","scripture"], for:"clients", note:"A 31-day devotional by a biblical counselor, with daily readings, reflection questions, and practical steps for fear and worry."},
 {title:"Tame Your Thoughts: Three Tools to Renew Your Mind and Transform Your Life", author:"Max Lucado", asin:"1400256232", topics:["anxiety","belief"], for:"clients", note:"Three biblical, practical tools for taking control of anxious, worried, and guilt-filled thoughts (Romans 12:2)."},
 {title:"The Mindfulness and Acceptance Workbook for Anxiety (Third Edition)", author:"John P. Forsyth and Georg H. Eifert", asin:"1648484476", topics:["anxiety","cbt"], for:"both", note:"A step-by-step workbook using Acceptance and Commitment Therapy (ACT) for worry, fear, phobias, and panic, with downloadable worksheets."},
 {title:"The Love Dare Day by Day: A Year of Devotions for Couples", author:"Stephen Kendrick and Alex Kendrick", asin:"1433681374", topics:["marriage","scripture"], for:"clients", note:"A year of daily devotions, based on The Love Dare, that help husbands and wives understand and practice unconditional love."},
 {title:"Night Light: A Devotional for Couples", author:"Dr. James and Shirley Dobson", asin:"1414317492", topics:["marriage","scripture"], for:"clients", note:"A six-month evening devotional with stories, Scripture, and discussion questions for couples to share together."},
 {title:"The 5 Love Languages: The Secret to Love that Lasts", author:"Dr. Gary Chapman", asin:"080241270X", topics:["marriage"], for:"both", note:"The bestselling classic on how each person gives and receives love differently, and how couples can learn to speak each other\u2019s language."},
 {title:"Loving Your Spouse When You Feel Like Walking Away: Real Help for Desperate Hearts in Difficult Marriages", author:"Dr. Gary Chapman", asin:"0802418104", topics:["marriage"], for:"both", note:"Hope and practical steps for a hard marriage: rejecting myths that hold a spouse captive and taking responsibility for one\u2019s own choices."},
 {title:"The One Year Love Language Minute Devotional", author:"Dr. Gary Chapman", asin:"1496400658", topics:["marriage","scripture"], for:"clients", note:"365 one-minute daily devotions for Christian couples, each with Scripture, a short message on expressing love, and a prayer."}
];
