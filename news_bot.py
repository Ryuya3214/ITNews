import os
import sys
from google import genai
import feedparser
import requests

# 環境変数の読み込み
SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# 収集対象のRSSフィード一覧
RSS_FEEDS = [
    # Salesforce 関連
    "https://prtimes.jp/company_archive.php?company_id=41804.rss",  # Salesforce Japan プレスリリース
    "https://www.salesforce.com/news/stories/feed/",               # Salesforce Global Newsroom
    # IT 総合・技術
    "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml",           # ITmedia 総合
    "https://feeds.feedburner.com/hatena/b/hotentry/it",           # はてなブックマーク(テクノロジー)
]


def fetch_recent_articles(max_articles_per_feed: int = 5) -> list[dict]:
    """RSSフィードから最新記事のタイトル・URL・概要を取得"""
    articles = []
    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:max_articles_per_feed]:
                summary = entry.get("summary", entry.get("description", ""))
                articles.append({
                    "title": entry.title,
                    "link": entry.link,
                    "summary": summary[:200]
                })
        except Exception as e:
            print(f"Feed取得エラー ({feed_url}): {e}", file=sys.stderr)
    return articles


def summarize_with_ai(articles: list[dict]) -> str:
    """Google Gemini API (完全無料枠) を利用して記事を3カテゴリに選定・要約"""
    client = genai.Client(api_key=GEMINI_API_KEY)

    articles_text = "\n".join(
        [f"- タイトル: {a['title']}\n  URL: {a['link']}\n  概要: {a['summary']}" for a in articles]
    )

    prompt = f"""あなたはITおよびSalesforce専門のニュースキュレーターです。
以下のニュース記事一覧から注目記事を選定し、指定の3ジャンルに分類して日本語で要約を作成してください。

【分類ジャンル】
1. ☁️ Salesforce・CRM最新動向
2. 🤖 AI・先端技術
3. 🔒 クラウド・セキュリティ・インフラ

【出力ルール】
- 1つ目のジャンルにはSalesforceやCRM関連のアップデート・プレスリリースを最優先で選定してください（英語記事の場合は日本語に訳して要約）。
- 各ジャンルにつき 1〜2 件の重要トピックを選定してください。
- 各トピックは以下のフォーマットで出力してください：
  *【記事タイトル】*
  ・要点1
  ・要点2
  URL: <記事URL>
- 該当する記事がないジャンルは「本日の注目トピックなし」と記載してください。

【元記事一覧】
{articles_text}
"""

    # 利用可能なモデルを探索して使用（gemini-3.8-flash, gemini-2.5-flash, 等）
    target_models = ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
    
    # 利用可能なモデル一覧を取得
    available_models = []
    try:
        for m in client.models.list():
            model_id = getattr(m, "name", "").replace("models/", "")
            if "flash" in model_id.lower() or "gemini" in model_id.lower():
                available_models.append(model_id)
        print(f"利用可能モデル: {available_models[:5]}")
    except Exception as e:
        print(f"モデル一覧取得スキップ: {e}", file=sys.stderr)

    # 優先順位順、または一覧で見つかったモデルで実行
    candidate_models = [m for m in target_models if m in available_models] + available_models + target_models
    # 重複排除
    seen = set()
    unique_candidates = [x for x in candidate_models if not (x in seen or seen.add(x))]

    for model_name in unique_candidates:
        try:
            print(f"モデル '{model_name}' で要約を試行中...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            print(f"モデル '{model_name}' で失敗: {e}", file=sys.stderr)

    raise RuntimeError("利用可能な Gemini モデルが見つかりませんでした。")


def post_to_slack(summary_text: str) -> None:
    """Slack ワークフロービルダーの Webhook に投稿"""
    if not SLACK_WEBHOOK_URL:
        print("ERROR: SLACK_WEBHOOK_URL が設定されていません。", file=sys.stderr)
        sys.exit(1)

    payload = {
        "message": f"📰 *本日の朝刊 IT & Salesforce ニュース (9:30 JST)*\n\n{summary_text}"
    }
    resp = requests.post(
        SLACK_WEBHOOK_URL,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=15,
    )
    resp.raise_for_status()


def main():
    if not GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY が設定されていません。", file=sys.stderr)
        sys.exit(1)

    print("記事を取得中...")
    articles = fetch_recent_articles()
    if not articles:
        print("記事が取得できませんでした。終了します。")
        return

    print(f"取得記事数: {len(articles)} 件。Geminiによる分類・要約中...")
    summary = summarize_with_ai(articles)

    print("Slackへ投稿中...")
    post_to_slack(summary)
    print("Slackへの投稿が完了しました。")


if __name__ == "__main__":
    main()
