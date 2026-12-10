from flask import Blueprint, jsonify, request

# Blueprint для части API, которая работает с лотереями
lottery = Blueprint("lottery", __name__)

# числовые и строковые поля записи
NUMBER_FIELDS = ['draw_number', 'ticket_price', 'tickets_sold', 'prize_fund']
STRING_FIELDS = ['name', 'organizer']
ALL_FIELDS = ['id'] + STRING_FIELDS + NUMBER_FIELDS

# данные храним просто в списке (без базы данных)
lotteries = [
    {'id': 1, 'name': 'Русское лото', 'organizer': 'Столото',
     'draw_number': 1601, 'ticket_price': 150, 'tickets_sold': 520000, 'prize_fund': 39000000},
    {'id': 2, 'name': 'Жилищная лотерея', 'organizer': 'Столото',
     'draw_number': 612, 'ticket_price': 150, 'tickets_sold': 410000, 'prize_fund': 30750000},
    {'id': 3, 'name': 'Гослото 6 из 45', 'organizer': 'Столото',
     'draw_number': 14820, 'ticket_price': 100, 'tickets_sold': 95000, 'prize_fund': 4750000},
    {'id': 4, 'name': 'Мечталлион', 'organizer': 'Спортлото',
     'draw_number': 245, 'ticket_price': 100, 'tickets_sold': 130000, 'prize_fund': 6500000},
    {'id': 5, 'name': 'Золотая подкова', 'organizer': 'Спортлото',
     'draw_number': 498, 'ticket_price': 200, 'tickets_sold': 210000, 'prize_fund': 21000000},
]
# следующий свободный id
next_id = 6


# поиск записи по id
def find_lottery(lottery_id):
    for item in lotteries:
        if item['id'] == lottery_id:
            return item
    return None


# проверка данных, которые прислал пользователь
# full=True - должны быть все поля (для добавления)
# full=False - можно прислать только часть полей (для обновления)
def check_data(data, full):
    if not isinstance(data, dict):
        return 'Нужно передать json объект'
    for field in STRING_FIELDS + NUMBER_FIELDS:
        if field not in data:
            if full:
                return 'Нет поля ' + field
            continue
        if field in STRING_FIELDS and not isinstance(data[field], str):
            return 'Поле ' + field + ' должно быть строкой'
        if field in NUMBER_FIELDS:
            if isinstance(data[field], bool) or not isinstance(data[field], (int, float)):
                return 'Поле ' + field + ' должно быть числом'
    return None


@lottery.route('/', methods=['GET'])
def get_all():
    """Список всех лотерей с сортировкой по любому полю
    ---
    tags:
      - lottery
    parameters:
      - name: sort
        in: query
        type: string
        enum: ['id', 'name', 'organizer', 'draw_number', 'ticket_price', 'tickets_sold', 'prize_fund']
        required: false
        default: id
        description: поле, по которому сортировать
      - name: order
        in: query
        type: string
        enum: ['asc', 'desc']
        required: false
        default: asc
        description: asc - по возрастанию, desc - по убыванию
    definitions:
      Lottery:
        type: object
        properties:
          id:
            type: integer
          name:
            type: string
            description: название лотереи
          organizer:
            type: string
            description: организатор
          draw_number:
            type: integer
            description: номер тиража
          ticket_price:
            type: number
            description: цена билета
          tickets_sold:
            type: integer
            description: продано билетов
          prize_fund:
            type: number
            description: призовой фонд
      LotteryInput:
        type: object
        properties:
          name:
            type: string
            example: Новая лотерея
          organizer:
            type: string
            example: Столото
          draw_number:
            type: integer
            example: 1
          ticket_price:
            type: number
            example: 100
          tickets_sold:
            type: integer
            example: 1000
          prize_fund:
            type: number
            example: 50000
    responses:
      200:
        description: список лотерей
        schema:
          type: array
          items:
            $ref: '#/definitions/Lottery'
      400:
        description: неправильное поле для сортировки
    """
    sort_field = request.args.get('sort', 'id')
    order = request.args.get('order', 'asc')
    if sort_field not in ALL_FIELDS:
        return jsonify({'error': 'Нельзя сортировать по полю ' + sort_field}), 400
    # reverse=True, если сортируем по убыванию
    result = sorted(lotteries, key=lambda x: x[sort_field], reverse=(order == 'desc'))
    return jsonify(result)


@lottery.route('/<int:lottery_id>', methods=['GET'])
def get_one(lottery_id):
    """Одна лотерея по id
    ---
    tags:
      - lottery
    parameters:
      - name: lottery_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: найденная лотерея
        schema:
          $ref: '#/definitions/Lottery'
      404:
        description: лотерея не найдена
    """
    item = find_lottery(lottery_id)
    if item is None:
        return jsonify({'error': 'Лотерея не найдена'}), 404
    return jsonify(item)


@lottery.route('/stats/<field>', methods=['GET'])
def stats(field):
    """Среднее, максимальное и минимальное значение по числовому полю
    ---
    tags:
      - lottery
    parameters:
      - name: field
        in: path
        type: string
        enum: ['draw_number', 'ticket_price', 'tickets_sold', 'prize_fund']
        required: true
    responses:
      200:
        description: статистика по полю
        examples:
          result: {"field": "ticket_price", "avg": 140.0, "max": 200, "min": 100}
      400:
        description: поле не числовое
      404:
        description: нет записей
    """
    if field not in NUMBER_FIELDS:
        return jsonify({'error': 'Поле ' + field + ' не числовое'}), 400
    if len(lotteries) == 0:
        return jsonify({'error': 'Нет записей'}), 404
    values = [item[field] for item in lotteries]
    result = {
        'field': field,
        'avg': sum(values) / len(values),
        'max': max(values),
        'min': min(values),
    }
    return jsonify(result)


@lottery.route('/', methods=['POST'])
def add():
    """Добавить лотерею
    ---
    tags:
      - lottery
    parameters:
      - name: body
        in: body
        required: true
        schema:
          $ref: '#/definitions/LotteryInput'
    responses:
      201:
        description: лотерея добавлена
        schema:
          $ref: '#/definitions/Lottery'
      400:
        description: ошибка в данных
    """
    global next_id
    data = request.get_json(silent=True)
    error = check_data(data, True)
    if error:
        return jsonify({'error': error}), 400
    item = {'id': next_id}
    for field in STRING_FIELDS + NUMBER_FIELDS:
        item[field] = data[field]
    next_id = next_id + 1
    lotteries.append(item)
    return jsonify(item), 201


@lottery.route('/<int:lottery_id>', methods=['PUT'])
def update(lottery_id):
    """Обновить лотерею по id (можно передать только те поля, которые меняем)
    ---
    tags:
      - lottery
    parameters:
      - name: lottery_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          $ref: '#/definitions/LotteryInput'
    responses:
      200:
        description: лотерея обновлена
        schema:
          $ref: '#/definitions/Lottery'
      400:
        description: ошибка в данных
      404:
        description: лотерея не найдена
    """
    item = find_lottery(lottery_id)
    if item is None:
        return jsonify({'error': 'Лотерея не найдена'}), 404
    data = request.get_json(silent=True)
    error = check_data(data, False)
    if error:
        return jsonify({'error': error}), 400
    for field in STRING_FIELDS + NUMBER_FIELDS:
        if field in data:
            item[field] = data[field]
    return jsonify(item)


@lottery.route('/<int:lottery_id>', methods=['DELETE'])
def delete(lottery_id):
    """Удалить лотерею по id
    ---
    tags:
      - lottery
    parameters:
      - name: lottery_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: лотерея удалена
      404:
        description: лотерея не найдена
    """
    item = find_lottery(lottery_id)
    if item is None:
        return jsonify({'error': 'Лотерея не найдена'}), 404
    lotteries.remove(item)
    return jsonify({'result': 'Лотерея ' + str(lottery_id) + ' удалена'})
