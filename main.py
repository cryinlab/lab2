# Подключение библиотек для работы с Flask и Blueprint
from flask import Flask, jsonify, Blueprint
# Подключение библиотеки для создания автоматической документации API
from flasgger import Swagger
# Подключение частей нашего веб-сервиса (Blueprint)
from sitepart.sitepart import sitepart
from lottery.lottery import lottery

# Приложение Flask
app = Flask(__name__)
# чтобы русские буквы в json выводились нормально, а не Р...
app.json.ensure_ascii = False
# чтобы поля в json шли в нашем порядке, а не по алфавиту
app.json.sort_keys = False
# Инициализация документации Swagger, будет доступна по адресу /apidocs
swagger = Swagger(app, template={
    'info': {
        'title': 'Лотерея API',
        'description': 'Лабораторная работа 2, вариант 20. Веб-сервис для работы с лотереями',
        'version': '1.0',
    }
})

# Создаем основной Blueprint сайта (пример из методички, п. 3.1)
main = Blueprint("main", __name__, template_folder='templates', static_folder='static')


# главная страница со ссылкой на документацию
@main.route('/')
def index():
    return "<html><body><h2>Лотерея API</h2><a href='/apidocs/'>Документация Swagger</a></body></html>"


# Информация, которая будет выдаваться по URL /info/something
# Параметр в <> при вводе URL будет передан в переменную about функции info
@main.route('/info/<about>/')
def info(about):
    """Example endpoint returning about info
    This is using docstrings for specifications.
    ---
    parameters:
      - name: about
        in: path
        type: string
        enum: ['all', 'version', 'author', 'year']
        required: true
        default: all
    definitions:
      About:
        type: string
    responses:
      200:
        description: A string
        schema:
          $ref: '#/definitions/About'
        examples:
          version: '1.0'
    """
    all_info = {
        'all': 'main_author 1.0 2020',
        'version': '1.0',
        'author': 'main_author',
        'year': '2020'
    }
    result = {about: all_info[about]}
    return jsonify(result)


# Регистрируем основной Blueprint и Blueprint других частей сайта
app.register_blueprint(main, url_prefix='/')
# url_prefix указывает URL, в контексте которого будет доступна часть данного Blueprint
app.register_blueprint(sitepart, url_prefix='/sitepart')
# все адреса лотерей будут начинаться с /lottery
app.register_blueprint(lottery, url_prefix='/lottery')

if __name__ == "__main__":
    # Запуск приложения Flask в режиме debug
    app.run(debug=True)
