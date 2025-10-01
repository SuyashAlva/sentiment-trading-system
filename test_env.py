import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check each key
print("Checking API Keys...")
print("=" * 50)

news_key = os.getenv('NEWS_API_KEY')
twitter_token = os.getenv('TWITTER_BEARER_TOKEN')
reddit_id = os.getenv('REDDIT_CLIENT_ID')
reddit_secret = os.getenv('REDDIT_CLIENT_SECRET')

# NewsAPI
if news_key and len(news_key) > 10:
    print("✅ NewsAPI Key: Found")
else:
    print("❌ NewsAPI Key: Missing or invalid")

# Twitter (optional)
if twitter_token and len(twitter_token) > 10:
    print("✅ Twitter Token: Found")
else:
    print("⚠️  Twitter Token: Missing (OK if you're skipping Twitter)")

# Reddit
if reddit_id and len(reddit_id) > 5:
    print("✅ Reddit Client ID: Found")
else:
    print("❌ Reddit Client ID: Missing or invalid")

if reddit_secret and len(reddit_secret) > 10:
    print("✅ Reddit Secret: Found")
else:
    print("❌ Reddit Secret: Missing or invalid")

print("=" * 50)
print("\nIf you see ✅ for News and Reddit, you're ready!")