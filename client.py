import requests

URL = 'http://localhost:5000'


# проверяем код ответа, если не тот - выходим с ошибкой
def check(r, code):
    print(r.request.method, r.url, r.status_code)
    print(r.text)
    if r.status_code != code:
        exit(1)


try:
    # документация
    check(requests.get(URL + '/apidocs/'), 200)
    # примеры из методички
    check(requests.get(URL + '/info/all/'), 200)
    check(requests.get(URL + '/sitepart/colors/all/'), 200)
    # все лотереи, отсортированные по призовому фонду по убыванию
    check(requests.get(URL + '/lottery/?sort=prize_fund&order=desc'), 200)
    # статистика по цене билета
    check(requests.get(URL + '/lottery/stats/ticket_price'), 200)
    # добавляем новую лотерею
    new = {'name': 'Лотерея клиента', 'organizer': 'Клиент', 'draw_number': 1,
           'ticket_price': 300, 'tickets_sold': 500, 'prize_fund': 100000}
    r = requests.post(URL + '/lottery/', json=new)
    check(r, 201)
    new_id = str(r.json()['id'])
    # меняем цену билета
    check(requests.put(URL + '/lottery/' + new_id, json={'ticket_price': 350}), 200)
    # удаляем
    check(requests.delete(URL + '/lottery/' + new_id), 200)
    # после удаления должна быть ошибка 404
    check(requests.get(URL + '/lottery/' + new_id), 404)
except Exception as e:
    print(e)
    exit(1)
