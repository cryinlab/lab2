# Подключение библиотек для работы с Flask
from flask import Flask
# Подключение библиотеки для создания автоматической документации API
from flasgger import Swagger
# Подключение части веб-сервиса с лотереями (Blueprint)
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


# главная страница со ссылкой на документацию
@app.route('/')
def index():
    return "<html><body><h2>Лотерея API</h2><a href='/apidocs/'>Документация Swagger</a></body></html>"


# Регистрируем Blueprint, все адреса будут начинаться с /lottery
app.register_blueprint(lottery, url_prefix='/lottery')

if __name__ == "__main__":
    # Запуск приложения Flask в режиме debug
    app.run(debug=True)
