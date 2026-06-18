import feedparser

feed_url = 'https://docs.cloud.google.com/feeds/bigquery-release-notes.xml'
feed = feedparser.parse(feed_url)

print("Status code:", feed.get('status'))
print("Feed title:", feed.channel.get('title') if 'channel' in feed else 'No channel')
print("Entries count:", len(feed.entries))
if feed.entries:
    print("First entry keys:", feed.entries[0].keys())
    print("First entry title:", feed.entries[0].title)
    print("First entry description/summary:", feed.entries[0].get('summary') or feed.entries[0].get('description'))
