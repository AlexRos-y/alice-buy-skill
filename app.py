from flask import Flask, request, jsonify
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
sessionStorage = {}


@app.route('/post', methods=['POST'])
def main():
    logging.info(f'Получен запрос: {request.json!r}')
    response = {
        'session': request.json['session'],
        'version': request.json['version'],
        'response': {
            'end_session': False
        }
    }
    handle_dialog(request.json, response)
    logging.info(f'Отправляем ответ: {response!r}')
    return jsonify(response)


def handle_dialog(req, res):
    user_id = req['session']['user_id']
    if req['session']['new']:
        sessionStorage[user_id] = {
            'suggests': ["Не хочу.", "Не буду.", "Отстань!"],
            'stage': 'elephant'
        }
        res['response']['text'] = 'Привет! Купи слона!'
        res['response']['buttons'] = get_suggests(user_id)
        return
    user_text = req['request']['original_utterance'].lower().strip()
    logging.info(f'Пользователь {user_id} сказал: {user_text}')
    session = sessionStorage.get(user_id, {'stage': 'elephant', 'suggests': ["Не хочу.", "Не буду.", "Отстань!"]})
    current_stage = session.get('stage', 'elephant')
    if current_stage == 'elephant':
        positive_phrases = ['ладно', 'куплю', 'покупаю', 'хорошо', 'да', 'ага', 'ок']
        is_positive = any(phrase in user_text for phrase in positive_phrases)
        if is_positive:
            session['stage'] = 'rabbit'
            session['suggests'] = ["Не хочу.", "Не буду.", "Отстань!"]
            sessionStorage[user_id] = session
            res['response']['text'] = 'Слона можно найти на Яндекс.Маркете! А теперь купи кролика!'
            res['response']['buttons'] = get_suggests(user_id)
            return
        else:
            res['response']['text'] = f"Все говорят '{user_text}', а ты купи слона!"
            res['response']['buttons'] = get_suggests(user_id)
            return
    elif current_stage == 'rabbit':
        positive_phrases = ['ладно', 'куплю', 'покупаю', 'хорошо', 'да', 'ага', 'ок']
        is_positive = any(phrase in user_text for phrase in positive_phrases)
        if is_positive:
            res['response']['text'] = 'Кролика можно найти на Яндекс.Маркете!'
            res['response']['end_session'] = True
            if user_id in sessionStorage:
                del sessionStorage[user_id]
            return
        else:
            res['response']['text'] = f"Все говорят '{user_text}', а ты купи кролика!"
            res['response']['buttons'] = get_suggests(user_id)
            return


def get_suggests(user_id):
    session = sessionStorage.get(user_id)
    if not session:
        return []
    suggests = [
        {'title': suggest, 'hide': True}
        for suggest in session['suggests'][:2]
    ]
    session['suggests'] = session['suggests'][2:]
    if len(suggests) < 2:
        suggests.append({
            "title": "Ладно, куплю",
            "url": "https://market.yandex.ru/search?text=кролик" if session.get('stage') == 'rabbit' else "https://market.yandex.ru/search?text=слон",
            "hide": True
        })
    if not suggests:
        suggests.append({
            "title": "Куплю",
            "hide": True
        })
    sessionStorage[user_id] = session
    return suggests


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)