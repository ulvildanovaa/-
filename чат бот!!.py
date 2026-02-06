import telebot
from telebot import types
from requests import get
from bs4 import BeautifulSoup
from lxml import etree


bot = telebot.TeleBot('')

user_counters = {}


def parse_druzhba_camps(): # Создаем функцию для парсинга
    url = 'https://иж-дружба.рф/lager/putevki/'
    try:
        html = get(url).content.decode() # Получаем HTML и декодируем в строку
        xpath = '/html/body/div[1]/div/section/div/table/tbody' # Используем полный путь до таблицы с сайта, т.к. там вся информация

        soup = BeautifulSoup(html, 'html.parser')
        dom = etree.HTML(str(soup))
        tbody = dom.xpath(xpath)[0] # Находим элемент <tbody> таблицы

        result = []
        for i, row in enumerate(tbody):
            if i == 0:
                continue

            cells = row.findall('td')
            if len(cells) >= 4:
                try:
                    name = cells[0].getchildren()[0].text
                except:
                    name = cells[0].text
                start = cells[2].text
                end = cells[3].text
                result.append(f"🏕 {name}\n   📅 {start} - {end}")
                # С помощью цикла for проходим по всем ячейкам таблицы, получаем всю необходимую информацию

        return result # В случае нахождения необходимой информации возвращаем результат для вывода
    except Exception as e:
        return [f"⚠️ Не удалось получить данные. Ошибка: {str(e)}"]
        # В случае отсутствия таблицы или необходимой информации, выводим соответствующий результат


def parse_zarechie_camps():
    url = 'https://lokzarya.ru/vouchers/leto-2026-korona-atelfella/'
    try:
        html = get(url).content.decode()

        xpath = '//table/tbody'

        soup = BeautifulSoup(html, 'html.parser')
        dom = etree.HTML(str(soup))

        tbody_list = dom.xpath(xpath)

        if len(tbody_list) == 0:

            soup = BeautifulSoup(html, 'html.parser')
            tables = soup.find_all('table')

            if not tables:
                return ["⚠️ На странице не найдено таблиц"]

            result = []
            for table in tables:
                rows = table.find_all('tr')
                for i, row in enumerate(rows):
                    if i == 0:
                        continue

                    cells = row.find_all('td')
                    if len(cells) >= 4:
                        name = cells[0].get_text(strip=True)
                        start = cells[2].get_text(strip=True)
                        end = cells[3].get_text(strip=True)

                        result.append(f"🏕 {name}\n   📅 {start} - {end}")

            return result if result else ["⚠️ Не найдено данных о сменах в таблицах"]
        else:
            tbody = tbody_list[0]
            result = []

            for i, row in enumerate(tbody):
                if i == 0:
                    continue

                cells = row.findall('td')
                if len(cells) >= 4:
                    try:
                        if len(cells[0].getchildren()) > 0:
                            name = cells[0].getchildren()[0].text
                        else:
                            name = cells[0].text
                    except:
                        name = cells[0].text if cells[0].text else "Без названия"

                    start = cells[2].text if cells[2].text else "Дата не указана"
                    end = cells[3].text if cells[3].text else "Дата не указана"

                    name = str(name).strip() if name else "Без названия"
                    start = str(start).strip()
                    end = str(end).strip()

                    result.append(f"🏕 {name}\n   📅 {start} - {end}")

            return result if result else ["⚠️ В таблице не найдено данных о сменах"]

    except Exception as e:
        return [f"⚠️ Не удалось получить данные. Ошибка: {str(e)}"]


@bot.message_handler(commands=['start'])
def start(message):   #Функция для старта общения с ботом
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True) #Функция, позволяющая далее создавать кнопки
    btn1 = types.KeyboardButton("Начать")  #Название кнопки
    markup.add(btn1)          # Добавление новой кнопки
    bot.send_message(message.from_user.id,
                     "Привет! Я — твой помощник по поиску лагерей в Удмуртии! Если ты ищешь классное место для летнего отдыха, где можно весело провести время, завести друзей и узнать что-то новое, ты попал по адресу!🌟 Что я могу предложить? • Разнообразие лагерей: спортивные, творческие, образовательные — на любой вкус! • Даты и стоимость: помогу найти подходящие варианты по твоим датам и бюджету. • Местоположение: выбери, где хочешь отдыхать, и я подберу ближайшие лагеря. Если у тебя есть вопросы или нужны советы, просто напиши! Давай сделаем это лето незабываемым! 🌈",
                     reply_markup=markup)   # Сообщение, которое отправляет бот после старта


@bot.message_handler(content_types=['text'])
def get_text_messages(message, markup=None):
    user_id = message.from_user.id
    if user_id not in user_counters:
        user_counters[user_id] = {
            'znaki': 0,
            'chelovek': 0,
            'priroda': 0,
            'technica': 0,
            'obraz': 0
        }
    counters = user_counters[user_id]

    if message.text == 'Начать': #Сообщение, которое приходит от пользователя для запуска этого блока кода
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1) # Вызов функции из библиотеки для возможности создания кнопок
        btn1 = types.KeyboardButton('Я знаю на какое направление хочу')
        markup.row(btn1)#Названия кнопок
        btn2 = types.KeyboardButton('Я хочу поехать в непрофильный лагерь')
        btn3 = types.KeyboardButton('Помоги мне выбрать направление')
        markup.row(btn2, btn3) #Создание конкретных кнопок
        bot.send_message(message.from_user.id, 'Задайте интересующий вас вопрос', reply_markup=markup) #Сообщение, которое отправляет бот

    elif message.text == "Вернуться в главное меню":
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True,
                                           row_width=1)  # Вызов функции из библиотеки для возможности создания кнопок
        btn1 = types.KeyboardButton('Я знаю на какое направление хочу')
        markup.row(btn1)  # Названия кнопок
        btn2 = types.KeyboardButton('Я хочу поехать в непрофильный лагерь')
        btn3 = types.KeyboardButton('Помоги мне выбрать направление')
        markup.row(btn2, btn3)
        bot.send_message(message.chat.id, "Добро пожаловать в главное меню!", reply_markup=markup)

    elif message.text == 'Я знаю на какое направление хочу':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btnnapr1 = types.KeyboardButton('Медиа и Айти')
        btnnapr2 = types.KeyboardButton('Проектная деятельность и создание проектов')
        btnnapr3 = types.KeyboardButton('Творчество')
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(btnnapr1, btnnapr2, btnnapr3, back)
        bot.send_message(message.from_user.id, 'Отлично! Выбери свое направление ниже', reply_markup=markup)

    elif message.text == 'Я хочу поехать в непрофильный лагерь':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btnnapr1 = types.KeyboardButton('Удмуртия')
        btnnapr2 = types.KeyboardButton('ВДЦ')
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(btnnapr1, btnnapr2, back)
        bot.send_message(message.from_user.id,
                         'Отлично! Ты хочешь поехать в лагерь Удмуртии или Всероссийский детский центр?',
                         reply_markup=markup)

    elif message.text == 'Медиа и Айти':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id, 'На данный момент различные организации Удмуртии предлагают несколько вариантов смен,которые ты можешь выбрать:\n\n *Компьютерная академия "Top"* \nПроводит летние смены дневного пребывания летом для детей в возрасте 12-17 лет. \nУзнать подробнее и забронировать место можешь по ссылке: https://msk.top-academy.ru/education/camps \n\n *Учебный центр "Дельфа"* \nПроводит летние смены дневного пребывания летом для детей в возрасте 8-16 лет.\nУзнать подробнее и забронировать место можешь по ссылке: https://izhev.delfa72.ru/leto/', reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Проектная деятельность и создание проектов':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id, 'На данный момент различные организации Удмуртии предлагают несколько вариантов смен,которые ты можешь выбрать:\n\n *Образовательный центр "ТАУ"*\nПроводит профильную смену *"Проектная. Большие вызовы"* \nТакже "ТАУ" организует и другие профильные смены. \nУзнать подробнее и забронировать место можешь по ссылке: https://tau18.ru/events/ ', reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Творчество':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id, 'На данный момент различные организации Удмуртии предлагают несколько вариантов смен,которые ты можешь выбрать:\n\n *Хобби-центр "ЭмодзиЯ"* \nПроводит летние смены дневного пребывания летом для детей в возрасте 5-12 лет. \nУзнать подробнее и забронировать место можешь по ссылке: https://vk.com/kdemoji', reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'ВДЦ':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btnnapr1 = types.KeyboardButton('Артек')
        btnnapr2 = types.KeyboardButton('Орлёнок')
        btnnapr3 = types.KeyboardButton('Смена')
        btnnapr4 = types.KeyboardButton('Океан')
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(btnnapr1, btnnapr2, btnnapr3, btnnapr4, back)
        bot.send_message(message.from_user.id,
                         'Отлично! В России есть четыре всероссийских детских цетра:\n*"Артек"*\n*"Орлёнок"*\n*"Смена"*\n*"Океан"*\nВыбери один из них и я смогу дать тебе более подробную информацию о том, что это за лагерь и как туда попасть.',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Помоги мне выбрать направление':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        start = types.KeyboardButton("Начать тест")
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add( start,back)
        bot.send_message(message.from_user.id, 'Для того, чтобы помочь тебе с выбором направления, предлагаю тебе пройти профориентационный тест, который сможет подсказать тебе подходящее для тебя нарпавление. \n Помни, что это всего лишь рекомендации, и твоя профессия зависит от тебя и твоих интересов. ', reply_markup=markup)

    elif message.text == 'Артек':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id,
                         "*Артек*\n   Всероссийский детский центр «Артек» расположен в *Крыму*.\n   *Возрастные ограничения:* на летние смены (июнь, июль, август) — дети от 8 до 17 лет включительно, в течение учебного года (с сентября по май) — школьники с 5 по 11 класс. Важно, чтобы на момент завершения смены ребёнку не исполнилось 18 лет.\n   *Как попасть:* нужно пройти конкурсный отбор через автоматизированную информационную систему (АИС) «Артек». Система автоматически оценивает достижения ребёнка и присваивает баллы. Учитываются не только победы, но и участие в конкурсах, олимпиадах, спортивных соревнованиях, а также общественная активность.\n   *Альтернативные способы:* тематические партнёры «Артека» регулярно проводят конкурсы для детей, победители получают путёвки вне общего отбора. \n   Ссылка на официальный сайт Артека:\n https://www.artek.org/",
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Орлёнок':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id,
                         "*Орлёнок*\n   Всероссийский детский центр «Орлёнок» расположен между Туапсе и Джубгой, в *посёлке Новомихайловский*.\n   *Возрастные ограничения:* ВДЦ «Орлёнок» принимает детей в возрасте от 7 до 16 лет включительно.\n   *Как попасть:* можно стать победителем конкурсов на сайте центра или пройти отбор от региона, показав достижения: грамоты, участие в олимпиадах, общественную активность. Если ребёнок не подходит под бесплатные категории, можно купить путёвку у коммерческих партнёров «Орлёнка». \n   Ссылка на официальный сайт Орлёнка:\n https://center-orlyonok.ru/",
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Смена':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id,
                         "*Смена*\n   Всероссийский детский центр «Смена» расположен на побережье Чёрного моря, в *посёлке Сукко* Анапского района.\n   *Возрастные ограничения:*на момент участия в образовательной программе дети должны быть в возрасте от 11 до 17 лет включительно.\n   *Как попасть:* попасть в «Смену» можно по итогам конкурсов, проводимых центром или его тематическими партнёрами, а также по региональной квоте или на коммерческой основе. \n    Ссылка на официальный сайт Смены:\n https://смена.дети/",
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Океан':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        bot.send_message(message.from_user.id,
                         " *Океан*\n \n   Всероссийский детский центр «Океан» расположен на берегу моря в *пригороде Владивостока в бухте Емар*.\n   *Возрастные ограничения:*в осенне-зимне-весенний период принимаются дети 5–11 классов, с июня по август — дети с 12 до 17 лет включительно.\n   *Как попасть:*попасть в «Океан» можно через автоматизированную информационную систему (АИС) «Путёвка». Это система рейтингового распределения путёвок, где нужно предоставить грамоты и сертификаты о достижениях. Система автоматически присвоит каждому документу определённое количество баллов, которые позволят детям участвовать в конкурсном отборе. Попасть в Центр можно не чаще раза в год. \n   Ссылка на официальный сайт Океана:\n https://okean.org/putevka/aiskud",
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Удмуртия': # Сообщение, которое приходит от пользователя для запуска этого блока кода
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True) # Вызов оператора, позволяющего создавать кнопки
        lag1 = types.KeyboardButton("Дружба")
        lag2 = types.KeyboardButton("Заря")
        back = types.KeyboardButton("Вернуться в главное меню")  # Название кнопок
        markup.add(lag1, lag2, back) # Создание самих кнопок
        bot.send_message(message.from_user.id,
                         "Отлично! В Удмуртской республике есть много детских лагерей, куда ты можешь поехать в летний период!\n Ты можешь выбрать любой лагерь из предложенных, нажав на кнопку ты сможешь увидеть информацию о его летних сменах. ",
                         reply_markup=markup)  # Сообщение, которое отправляет бот

    elif message.text == 'Начать тест':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("1a")
        bb = types.KeyboardButton("1б")
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(aa, bb, back)
        bot.send_message(message.from_user.id,
                         'Давай начнём наш тест. \n Основным вопросом на протяжении всего теста будет: \n *Предположим, что после соответствующего обучения вы сможете выполнить любую работу. Но если бы вам пришлось выбирать только из двух возможностей, что бы вы предпочли?*\n Итак, приступим к прохождению нашего теста. Первый твой выбор, что бы ты предпочел? \n *1а.* Ухаживать за животными \n *1б.* Обслуживать машины, приборы (следить, регулировать)',
                         reply_markup=markup, parse_mode="Markdown")
    elif message.text == '1a':
        counters['priroda'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("2а")
        bb = types.KeyboardButton("2б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *2а.* Помогать больным \n *2б.*Составлять таблицы, схемы, программы для вычислительных машин',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '1б':
        counters['technica'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("2а")
        bb = types.KeyboardButton("2б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *2а.* Помогать больным \n *2б.*Составлять таблицы, схемы, программы для вычислительных машин',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == "2а":
        counters['chelovek'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("3a")
        bb = types.KeyboardButton("3б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,'Отлично! Твой следующий выбор: \n *За.* Следить за качеством книжных иллюстраций, плакатов, художественных открыток, грампластинок. \n *3б.* Следить за состоянием, развитием растений', reply_markup=markup, parse_mode="Markdown")

    elif message.text == '2б':
        counters['znaki'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("3a")
        bb = types.KeyboardButton("3б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *За.* Следить за качеством книжных иллюстраций, плакатов, художественных открыток, грампластинок. \n *3б.* Следить за состоянием, развитием растений',
                         reply_markup=markup, parse_mode="Markdown")
    elif message.text == '3a':
        counters['obraz'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("4a")
        bb = types.KeyboardButton("4б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *4a.* Обрабатывать материалы (дерево, ткань, металл, пластмассу и т.п.) \n *4б.* Доводить Товары до потребителя, рекламировать, продавать.',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '3б':
        counters['priroda'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("4a")
        bb = types.KeyboardButton("4б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *4a.* Обрабатывать материалы (дерево, ткань, металл, пластмассу и т.п.) \n *4б.* Доводить Товары до потребителя, рекламировать, продавать.',
                         reply_markup=markup, parse_mode="Markdown")
    elif message.text == '4a':
        counters['technica'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("5a")
        bb = types.KeyboardButton("5б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *5а.* Обсуждать научно-популярные книги, статьи \n *5б.* Обсуждать художественные книги (или пьесы, концерты)',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '4б':
        counters['chelovek'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("5a")
        bb = types.KeyboardButton("5б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *5а.* Обсуждать научно-популярные книги, статьи \n *5б.* Обсуждать художественные книги (или пьесы, концерты)',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '5a':
        counters['znaki'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("6a")
        bb = types.KeyboardButton("6б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *6а.* Выращивать молодняк (животных какой-либо породы) \n *6б.* Тренировать товарищей (или младших) в выполнении каких-либо действий (трудовых, учебных, спортивных)',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '5б':
        counters['obraz'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("6a")
        bb = types.KeyboardButton("6б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *6а.* Выращивать молодняк (животных какой-либо породы) \n *6б.* Тренировать товарищей (или младших) в выполнении каких-либо действий (трудовых, учебных, спортивных)',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '6a':
        counters['priroda'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("7a")
        bb = types.KeyboardButton("7б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *7а.* Копировать рисунки, изображения (или настраивать музыкальные инструменты)  \n *7б.* Управлять каким-либо грузовым (подъемным или транспортным) средством – подъемным краном, трактором, тепловозом и др.',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '6б':
        counters['chelovek'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("7a")
        bb = types.KeyboardButton("7б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *7а.* Копировать рисунки, изображения (или настраивать музыкальные инструменты)  \n *7б.* Управлять каким-либо грузовым (подъемным или транспортным) средством – подъемным краном, трактором, тепловозом и др.',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '7a':
        counters['obraz'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("8a")
        bb = types.KeyboardButton("8б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *8а.* Сообщать, разъяснять людям нужные им сведения (в справочном бюро, на экскурсии и т.д.)  \n *8б.* Оформлять выставки, витрины (или участвовать в подготовке пьес, концертов)',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '7б':
        counters['technica'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("8a")
        bb = types.KeyboardButton("8б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *8а.* Сообщать, разъяснять людям нужные им сведения (в справочном бюро, на экскурсии и т.д.)  \n *8б.* Оформлять выставки, витрины (или участвовать в подготовке пьес, концертов)',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '8a':
        counters['chelovek'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("9a")
        bb = types.KeyboardButton("9б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *9а.* Ремонтировать вещи, изделия (одежду, технику), жилище  \n *9б.* Искать и исправлять ошибки в текстах, таблицах, рисунках',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '8б':
        counters['obraz'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("9a")
        bb = types.KeyboardButton("9б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *9а.* Ремонтировать вещи, изделия (одежду, технику), жилище  \n *9б.* Искать и исправлять ошибки в текстах, таблицах, рисунках',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '9a':
        counters['technica'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("10a")
        bb = types.KeyboardButton("10б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n *10а.* Лечить животных  \n *10б.* Выполнять вычисления, расчеты',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '9б':
        counters['znaki'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("10a")
        bb = types.KeyboardButton("10б")
        markup.add(aa, bb)
        bot.send_message(message.from_user.id,
                         'Отлично! Твой следующий выбор: \n  *10а.* Лечить животных  \n *10б.* Выполнять вычисления, расчеты',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '10a':
        counters['priroda'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("Завершить тест")
        markup.add(aa)
        bot.send_message(message.from_user.id,
                         'Молодец! Ты ответил на все вопросы. *Нажми на кнопку, чтобы узнать результат.* ',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == '10б':
        counters['znaki'] += 1
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        aa = types.KeyboardButton("Завершить тест")
        markup.add(aa)
        bot.send_message(message.from_user.id,
                         'Молодец! Ты ответил на все вопросы. /Нажми на кнопку, чтобы узнать результат./ ',
                         reply_markup=markup, parse_mode="Markdown")

    elif message.text == 'Завершить тест':
        znaki_val = counters['znaki']
        chelovek_val = counters['chelovek']
        priroda_val = counters['priroda']
        technica_val = counters['technica']
        obraz_val = counters['obraz']

        print(
            f"User {user_id}: znaki={znaki_val}, chelovek={chelovek_val}, priroda={priroda_val}, technica={technica_val}, obraz={obraz_val}")

        max_value = max(znaki_val, chelovek_val, priroda_val, technica_val, obraz_val)
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)
        if max_value==priroda_val:
            bot.send_message(message.from_user.id,'Твой результат:\n *Человек — природа*\n Тебе больше всего подойдут профессии, связанные с живой и неживой природой. Специалисты этого типа изучают, анализируют и используют природные ресурсы, ухаживают за животными и растениями.\n Профессии, подходящие именно тебе:\n Агроном, ветеринар, эколог, лесник, метеоролог, геолог, зоотехник, овощевод, микробиолог и многие другие интересные профессии. \n Помни, что это лишь примерный результат, многие интересные профессии находятся на стыке разных сфер, ты можешь выбирать то что тебе по душе.', reply_markup=markup, parse_mode="Markdown")
        elif max_value==technica_val:
            bot.send_message(message.from_user.id,'Твой результат:\n *Человек — техника*\n Тебе больше всего подойдут профессии, ориентированные на работу с машинами, механизмами и техническими устройствами. Здесь важно умение управлять техникой, разбираться в её устройстве и принципах работы.\n Профессии, подходящие именно тебе:\n Пилот, водитель, строитель, инженер-механик, столяр, монтажник, сварщик, инженер-конструктор и многие другие интересные профессии. \n Помни, что это лишь примерный результат, многие интересные профессии находятся на стыке разных сфер, ты можешь выбирать то что тебе по душе.', reply_markup=markup, parse_mode="Markdown")
        elif max_value==chelovek_val:
            bot.send_message(message.from_user.id,'Твой результат:\n *Человек — человек*\n Тебе больше всего подойдут профессии, предполагающие активное взаимодействие с другими людьми. Основной задачей специалистов является общение, помощь, обучение или управление.\n Профессии, подходящие именно тебе:\n Преподаватель, учитель, репетитор, врач, медсестра, директор, управляющий, психолог, гид, библиотекарь, журналист, продюсер, менеджер по продажам, hr-специалист, профориентолог и многие другие интересные профессии. \n Помни, что это лишь примерный результат, многие интересные профессии находятся на стыке разных сфер, ты можешь выбирать то что тебе по душе.', reply_markup=markup, parse_mode="Markdown")
        elif  max_value==znaki_val:
            bot.send_message(message.from_user.id,'Твой результат:\n *Человек — знаковая система*\n Тебе больше всего подойдут профессии, где основной объект труда — это информация, знаковые системы, коды и тексты. Работники этого типа должны обладать хорошей памятью, логическим мышлением и вниманием к деталям.\n Профессии, подходящие именно тебе:\n Программист, бухгалтер, экономист, переводчик, аналитик, математик, специалист по финансам, лингвист и многие другие интересные профессии. \n Помни, что это лишь примерный результат, многие интересные профессии находятся на стыке разных сфер, ты можешь выбирать то что тебе по душе.', reply_markup=markup, parse_mode="Markdown")
        elif  max_value==obraz_val:
            bot.send_message(message.from_user.id,'Твой результат:\n *Человек — художественный образ*\n Тебе больше всего подойдут профессии, связанные с творчеством и созданием произведений искусства. Важным качеством здесь являются воображение, креативность и эстетический вкус.\n Профессии, подходящие именно тебе:\n Художник, музыкант, актёр, архитектор, фотограф, дизайнер, ювелир, художник-декоратор и многие другие интересные профессии. \n Помни, что это лишь примерный результат, многие интересные профессии находятся на стыке разных сфер, ты можешь выбирать то что тебе по душе.', reply_markup=markup, parse_mode="Markdown")


    elif message.text == 'Дружба':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)


        camps_data = parse_druzhba_camps()

        if camps_data and not camps_data[0].startswith("⚠️"):
            response = "🏕 *Актуальные смены в лагере Дружба:*\n\n"
            for camp_info in camps_data:
                response += camp_info + "\n\n"
            response += "ℹ️ *Информация взята с официального сайта лагеря* \n https://xn----8sbclick1e1a.xn--p1ai/lager/putevki/"
        else:
            response = "❌ Не удалось получить информацию о сменах лагеря Дружба.\n\n"
            if camps_data:
                response += f"Причина: {camps_data[0]}"
            else:
                response += "Попробуйте позже."

        bot.send_message(message.from_user.id, response, reply_markup=markup, parse_mode='Markdown')

    elif message.text == 'Заря':
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back = types.KeyboardButton("Вернуться в главное меню")
        markup.add(back)

        camps_data = parse_zarechie_camps()

        if camps_data and not camps_data[0].startswith("⚠️"):
            response = "🏕 *Актуальные смены в Заре :*\n\n"
            for camp_info in camps_data:
                response += camp_info + "\n\n"
            response += "ℹ️ *Информация взята с официального сайта лагеря* \n https://lokzarya.ru/vouchers/leto-2026-korona-atelfella/"
        else:
            response = "❌ Не удалось получить информацию о сменах в Заре.\n\n"
            if camps_data:
                response += f"Причина: {camps_data[0]}"
            else:
                response += "Попробуйте позже."

        bot.send_message(message.from_user.id, response, reply_markup=markup, parse_mode='Markdown')


bot.polling(none_stop=True, interval=0)
