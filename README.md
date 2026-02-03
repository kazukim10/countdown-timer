# Countdown Timer

シンプルUIのカウントダウンタイマーアプリケーション

## 機能一覧

- Pythonと標準ライブラリ（Tkinter、time、datetime）で構築
- Timezone: 選択可能
- アラーム音: カスタムサウンド対応
- インターフェース: 直感的な無骨デザイン
- 現在の日本時間から対象時間までのカウントダウン表示

## インストール方法

1. リポジトリをクローン

   ```bash
   git clone git@github.com:kazukim10/countdown-timer.git
   cd countdown-timer
   ```

2. Pythonのバージョン確認。（なければインストールする）

   ```bash
   python --version
   ```

   開発環境では Python 3.12 以上を推奨

3. Optional: 仮想環境を構築し、依存パッケージをインストール

   ```bash
   python -m venv venv
   source venv/bin/activate  # Windowsの場合は `venv\Scripts\activate`

   pip install -r requirements.txt
   ```

   基本は標準ライブラリのみなので、依存パッケージはなし。  
   soundplayを利用する場合は、インストールが必要。

4. アプリケーションの起動

   ```bash
   python app.py
   ```
