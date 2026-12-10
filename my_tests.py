from main import app

# тестовый клиент Flask, сервер запускать не нужно
client = app.test_client()


# получение всех записей
def test_get_all():
    r = client.get('/lottery/')
    assert r.status_code == 200
    assert len(r.get_json()) >= 5


# сортировка по цене билета по убыванию
def test_sort():
    r = client.get('/lottery/?sort=ticket_price&order=desc')
    prices = [x['ticket_price'] for x in r.get_json()]
    assert prices == sorted(prices, reverse=True)


# сортировка по строковому полю
def test_sort_name():
    r = client.get('/lottery/?sort=name')
    names = [x['name'] for x in r.get_json()]
    assert names == sorted(names)


# сортировка по несуществующему полю - ошибка
def test_sort_bad():
    r = client.get('/lottery/?sort=abc')
    assert r.status_code == 400


# среднее, максимум и минимум
def test_stats():
    r = client.get('/lottery/stats/ticket_price')
    data = r.get_json()
    assert data['max'] == 200
    assert data['min'] == 100


# статистика по строковому полю - ошибка
def test_stats_bad():
    r = client.get('/lottery/stats/name')
    assert r.status_code == 400


# добавление, обновление и удаление записи
def test_add_update_delete():
    new = {'name': 'Тест', 'organizer': 'Тест', 'draw_number': 1,
           'ticket_price': 50, 'tickets_sold': 10, 'prize_fund': 300}
    r = client.post('/lottery/', json=new)
    assert r.status_code == 201
    new_id = r.get_json()['id']

    r = client.put('/lottery/' + str(new_id), json={'ticket_price': 70})
    assert r.get_json()['ticket_price'] == 70

    r = client.delete('/lottery/' + str(new_id))
    assert r.status_code == 200
    r = client.get('/lottery/' + str(new_id))
    assert r.status_code == 404


# добавление без нужных полей - ошибка
def test_add_bad():
    r = client.post('/lottery/', json={'name': 'Тест'})
    assert r.status_code == 400


# документация swagger открывается
def test_swagger():
    r = client.get('/apispec_1.json')
    assert r.status_code == 200
    assert '/lottery/' in r.get_json()['paths']


# пример из методички: информация о сервисе
def test_info():
    r = client.get('/info/version/')
    assert r.get_json() == {'version': '1.0'}


# пример из методички: палитры цветов (Blueprint sitepart)
def test_colors():
    r = client.get('/sitepart/colors/rgb/')
    assert r.get_json() == {'rgb': ['red', 'green', 'blue']}
