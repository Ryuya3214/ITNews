# IT & Salesforce Daily News Bot

GitHub Actions を利用して、平日の毎朝 9:30（日本時間）に IT および Salesforce 関連ニュースを収集・要約し、Slack に自動投稿する Bot です（完全無料運用対応）。

## 概要

- **実行スケジュール**: 平日（月曜日〜金曜日） 9:30 JST（UTC 0:30）
- **収集・要約ジャンル**:
  1. ☁️ Salesforce・CRM最新動向
  2. 🤖 AI・先端技術
  3. 🔒 クラウド・セキュリティ・インフラ
- **技術スタック**:
  - Python 3.12
  - GitHub Actions (cron スケジュール実行)
  - feedparser (RSS 収集)
  - Google Gemini API (`gemini-2.5-flash` 無料枠) (AI 要約・分類)
  - Slack Incoming Webhook (Slack 通知)

## セットアップ手順

### 1. Google Gemini API キーの取得（クレジットカード不要・無料）
1. [Google AI Studio](https://aistudio.google.com/) にアクセスし、Google アカウントでログイン
2. **「Get API key」** > **「Create API key」** をクリックしてキーを生成

### 2. GitHub Secrets の登録
リポジトリの **Settings** > **Secrets and variables** > **Actions** に以下の Secret を登録してください。

| Secret 名 | 説明 |
|---|---|
| `SLACK_WEBHOOK_URL` | Slack の Incoming Webhook URL |
| `GEMINI_API_KEY` | Google AI Studio で発行した API キー |
