import datetime
from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)

# スレッドとメッセージを保存するデータ構造
threads = [
    {
        "id": 1,
        "title": "最初のスレッド",
        "genre": "雑談",
        "created_at": datetime.datetime.now(datetime.timezone.utc),
        "messages": [
            {
                "id": 1,
                "content": "これは最初のメッセージです。",
                "good": 0,
                "bad": 0,
                "created_at": datetime.datetime.now(datetime.timezone.utc)
            }
        ]
    }
]
next_thread_id = 2
next_message_id = 2

# スレッド一覧ページ
@app.route('/')
def index():
    # ジャンルでフィルタリング
    selected_genre = request.args.get('genre')
    if selected_genre and selected_genre != "all":
        display_threads = [t for t in threads if t['genre'] == selected_genre]
    else:
        display_threads = threads

    # ジャンル一覧を取得
    genres = sorted(list(set(t['genre'] for t in threads)))

    return render_template('index.html', threads=display_threads, genres=genres, selected_genre=selected_genre)

# 新規スレッド作成
@app.route('/thread/create', methods=['GET', 'POST'])
def create_thread():
    if request.method == 'POST':
        global next_thread_id
        title = request.form.get('title')
        genre = request.form.get('genre')
        message = request.form.get('message')

        if title and genre and message:
            new_thread = {
                "id": next_thread_id,
                "title": title,
                "genre": genre,
                "created_at": datetime.datetime.now(datetime.timezone.utc),
                "messages": [
                    {
                        "id": 1,
                        "content": message,
                        "good": 0,
                        "bad": 0,
                        "created_at": datetime.datetime.now(datetime.timezone.utc)
                    }
                ]
            }
            threads.append(new_thread)
            next_thread_id += 1
            return redirect(url_for('thread_detail', thread_id=new_thread['id']))
    
    return render_template('create_thread.html')

# スレッド詳細ページ
@app.route('/thread/<int:thread_id>')
def thread_detail(thread_id):
    thread = next((t for t in threads if t['id'] == thread_id), None)
    if thread:
        return render_template('thread_detail.html', thread=thread)
    return "Thread not found", 404

# スレッドへのメッセージ投稿
@app.route('/thread/<int:thread_id>/post', methods=['POST'])
def post_message(thread_id):
    global next_message_id
    thread = next((t for t in threads if t['id'] == thread_id), None)
    if thread:
        message = request.form.get('message')
        if message:
            new_message = {
                "id": next_message_id,
                "content": message,
                "good": 0,
                "bad": 0,
                "created_at": datetime.datetime.now(datetime.timezone.utc)
            }
            thread['messages'].append(new_message)
            next_message_id += 1
        return redirect(url_for('thread_detail', thread_id=thread_id))
    return "Thread not found", 404

# 評価処理
@app.route('/evaluate/<int:thread_id>/<int:message_id>/<string:evaluation>', methods=['POST'])
def evaluate_message(thread_id, message_id, evaluation):
    thread = next((t for t in threads if t['id'] == thread_id), None)
    if thread:
        message = next((m for m in thread['messages'] if m['id'] == message_id), None)
        if message:
            if evaluation == 'good':
                message['good'] += 1
            elif evaluation == 'bad':
                message['bad'] += 1
            return jsonify({'good': message['good'], 'bad': message['bad']})
    return jsonify({'error': 'Message not found'}), 404

if __name__ == '__main__':
    app.run(debug=True)