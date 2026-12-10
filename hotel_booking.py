import datetime
import os
import random
import sqlite3
import string

from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
app.secret_key = "hotel-booking-demo"
DB_PATH = os.path.join(os.path.dirname(__file__), "bookings.db")

HOTELS = [
    {
        "id": "aurora",
        "name": "Aurora Hotel",
        "city": "Helsinki",
        "rating": 4.8,
        "rooms": {
            "Standard": {"price": 92, "capacity": 2, "count": 8},
            "Deluxe": {"price": 148, "capacity": 3, "count": 5},
            "Family": {"price": 210, "capacity": 5, "count": 3},
        },
    },
    {
        "id": "harbor",
        "name": "Harbor House",
        "city": "Helsinki",
        "rating": 4.6,
        "rooms": {
            "Standard": {"price": 76, "capacity": 2, "count": 10},
            "Deluxe": {"price": 125, "capacity": 3, "count": 4},
            "Family": {"price": 185, "capacity": 5, "count": 2},
        },
    },
    {
        "id": "pine",
        "name": "Pine & Lake",
        "city": "Tampere",
        "rating": 4.9,
        "rooms": {
            "Standard": {"price": 83, "capacity": 2, "count": 7},
            "Deluxe": {"price": 139, "capacity": 3, "count": 4},
            "Family": {"price": 198, "capacity": 5, "count": 3},
        },
    },
    {
        "id": "oldtown",
        "name": "Old Town Stay",
        "city": "Turku",
        "rating": 4.5,
        "rooms": {
            "Standard": {"price": 68, "capacity": 2, "count": 9},
            "Deluxe": {"price": 112, "capacity": 3, "count": 4},
            "Family": {"price": 172, "capacity": 5, "count": 2},
        },
    },
]

PAGE = """
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Stayfinder — отели и номера</title>
  <style>
    :root { color-scheme: light; font-family: Inter, Arial, sans-serif; color: #17231d; }
    body { margin: 0; background: #f3f6f2; }
    header { padding: 22px max(calc((100vw - 1060px) / 2), 24px); background: #153b2b; color: white; }
    header strong { font-size: 23px; letter-spacing: -.5px; }
    main { max-width: 1060px; margin: 34px auto; padding: 0 24px; }
    h1 { margin-bottom: 8px; font-size: 34px; }
    .intro, .muted { color: #64736a; }
    .search, .hotel, .confirmation { background: white; border: 1px solid #e0e8e1; border-radius: 14px; }
    .search { display: flex; flex-wrap: wrap; gap: 12px; align-items: end; padding: 18px; margin: 26px 0; }
    label { display: grid; gap: 6px; color: #4e5e53; font-size: 13px; font-weight: 600; }
    input, select { box-sizing: border-box; min-height: 42px; padding: 9px 11px; border: 1px solid #d4ddd5; border-radius: 8px; font: inherit; }
    button { min-height: 42px; border: 0; border-radius: 8px; padding: 0 18px; background: #1b6844; color: white; font: inherit; font-weight: 700; cursor: pointer; }
    .hotel { padding: 21px; margin: 14px 0; }
    .hotel-top, .room { display: flex; justify-content: space-between; gap: 18px; align-items: center; }
    .hotel h2 { margin: 0 0 5px; }
    .badge { color: #835800; background: #fff3cc; padding: 6px 10px; border-radius: 18px; white-space: nowrap; }
    .room { border-top: 1px solid #edf0ed; padding: 14px 0 0; margin-top: 15px; }
    .room-info { flex: 1; }
    .price { font-size: 20px; font-weight: 750; white-space: nowrap; }
    .book { display: flex; flex-wrap: wrap; gap: 8px; align-items: end; }
    .book label { font-size: 11px; }
    .book input { width: 145px; }
    .book input[type=number] { width: 78px; }
    .notice { padding: 12px 15px; border-radius: 8px; margin: 16px 0; }
    .ok { color: #155734; background: #e0f3e7; }
    .error { color: #842626; background: #fde7e5; }
    .confirmation { padding: 24px; margin: 28px 0; }
    @media (max-width: 700px) { .room, .hotel-top { align-items: flex-start; flex-direction: column; } main { margin-top: 24px; } }
  </style>
</head>
<body>
  <header><strong>Stayfinder</strong></header>
  <main>
    <h1>Найдите место для отдыха</h1>
    <p class="intro">Отели, в которые хочется возвращаться. Бронируйте напрямую.</p>
    {% if message %}<div class="notice {{ 'ok' if success else 'error' }}" role="status">{{ message }}</div>{% endif %}
    {% if booking %}
      <section class="confirmation" aria-label="Подтверждение бронирования">
        <h2>Бронирование подтверждено</h2>
        <p>{{ booking['guest_name'] }}, номер {{ booking['code'] }} ждёт вас в {{ booking['hotel_name'] }}.</p>
        <p>{{ booking['room_type'] }} · {{ booking['check_in'] }} — {{ booking['check_out'] }} · {{ booking['guests'] }} гостей</p>
        <p><strong>Итого: €{{ "%.2f"|format(booking['total']) }}</strong></p>
        <a href="{{ url_for('home') }}">К списку отелей</a>
      </section>
    {% endif %}
    <form class="search" method="get" action="/">
      <label>Город
        <select name="city"><option value="">Все города</option>
          {% for city in cities %}<option value="{{ city }}" {% if city == selected_city %}selected{% endif %}>{{ city }}</option>{% endfor %}
        </select>
      </label>
      <label>Заезд<input name="check_in" type="date" value="{{ check_in }}"></label>
      <label>Выезд<input name="check_out" type="date" value="{{ check_out }}"></label>
      <label>Гости<input name="guests" type="number" min="1" max="10" value="{{ guests }}"></label>
      <button type="submit">Найти отель</button>
    </form>
    {% for hotel in hotels %}
      <article class="hotel">
        <div class="hotel-top">
          <div><h2>{{ hotel['name'] }}</h2><span class="muted">{{ hotel['city'] }} · рейтинг {{ hotel['rating'] }}</span></div>
          <span class="badge">Проверенный отель</span>
        </div>
        {% for room in hotel['room_list'] %}
          <div class="room">
            <div class="room-info"><strong>{{ room['name'] }}</strong><br><span class="muted">До {{ room['capacity'] }} гостей · {{ room['available'] }} свободно</span></div>
            <div class="price">€{{ room['price'] }} <span class="muted">/ ночь</span></div>
            <form class="book" method="post" action="/">
              <input type="hidden" name="hotel_id" value="{{ hotel['id'] }}">
              <input type="hidden" name="room_type" value="{{ room['name'] }}">
              <input type="hidden" name="check_in" value="{{ check_in }}">
              <input type="hidden" name="check_out" value="{{ check_out }}">
              <label>Ваше имя<input name="guest_name" required maxlength="80" placeholder="Алексей"></label>
              <label>Email<input name="email" type="email" required maxlength="120" placeholder="name@example.com"></label>
              <label>Гостей<input name="guests" type="number" min="1" max="{{ room['capacity'] }}" value="{{ guests }}" required></label>
              <button type="submit">Забронировать</button>
            </form>
          </div>
        {% endfor %}
      </article>
    {% else %}
      <p>Подходящих отелей пока нет. Попробуйте выбрать другой город.</p>
    {% endfor %}
    <p class="muted">Цены указаны за ночь. При проживании от 7 ночей действует скидка 10%.</p>
  </main>
</body>
</html>
"""


def setup_database():
    if not os.path.exists(os.path.dirname(DB_PATH)):
        os.makedirs(os.path.dirname(DB_PATH))
    connection = sqlite3.connect(DB_PATH)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            hotel_id TEXT,
            hotel_name TEXT,
            room_type TEXT,
            check_in TEXT,
            check_out TEXT,
            guests INTEGER,
            guest_name TEXT,
            email TEXT,
            total REAL
        )"""
    )
    connection.commit()
    connection.close()


def find_hotel(hotel_id):
    for hotel in HOTELS:
        if hotel["id"] == hotel_id:
            return hotel
    return None


def available_rooms(hotel_id, room_type, check_in, check_out):
    hotel = find_hotel(hotel_id)
    room = hotel["rooms"][room_type]
    connection = sqlite3.connect(DB_PATH)
    booked = connection.execute(
        """SELECT COUNT(*) FROM bookings
        WHERE hotel_id = ? AND room_type = ?
        AND check_in < ? AND check_out > ?""",
        (hotel_id, room_type, check_out, check_in),
    ).fetchone()[0]
    connection.close()
    return room["count"] - booked


def calculate_total(price, check_in, check_out):
    nights = (datetime.datetime.strptime(check_out, "%Y-%m-%d") -
              datetime.datetime.strptime(check_in, "%Y-%m-%d")).days
    total = price * nights
    if nights >= 7:
        total = total * 0.9
    if nights >= 14:
        total = total * 0.95
    return round(total, 2)


def make_code():
    return "".join(random.choice(string.ascii_uppercase + string.digits) for unused in range(8))


def get_booking(code):
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    booking = connection.execute("SELECT * FROM bookings WHERE code = ?", (code,)).fetchone()
    connection.close()
    return booking


@app.route("/", methods=["GET", "POST"])
def home():
    setup_database()
    message = ""
    success = False
    selected_city = request.values.get("city", "")
    check_in = request.values.get("check_in", (datetime.date.today() + datetime.timedelta(days=7)).isoformat())
    check_out = request.values.get("check_out", (datetime.date.today() + datetime.timedelta(days=9)).isoformat())
    guests = request.values.get("guests", "2")
    booking = None
    code = request.args.get("booking")
    if code:
        booking = get_booking(code)
        if booking:
            return render_template_string(PAGE, booking=booking, message="", success=True,
                cities=sorted(set(h["city"] for h in HOTELS)), hotels=HOTELS,
                selected_city=selected_city, check_in=check_in, check_out=check_out, guests=guests)
    if request.method == "POST":
        hotel_id = request.form.get("hotel_id", "")
        room_type = request.form.get("room_type", "")
        guest_name = request.form.get("guest_name", "").strip()
        email = request.form.get("email", "").strip()
        try:
            guests = int(request.form.get("guests", "0"))
            start = datetime.datetime.strptime(request.form.get("check_in", ""), "%Y-%m-%d").date()
            end = datetime.datetime.strptime(request.form.get("check_out", ""), "%Y-%m-%d").date()
            today = datetime.date.today()
            if not guest_name or "@" not in email:
                message = "Укажите имя и корректный email."
            elif start < today or end <= start:
                message = "Выберите корректные даты заезда и выезда."
            else:
                hotel = find_hotel(hotel_id)
                room = hotel["rooms"][room_type]
                if guests < 1 or guests > room["capacity"]:
                    message = "Количество гостей не подходит для этого номера."
                elif available_rooms(hotel_id, room_type, start.isoformat(), end.isoformat()) < 1:
                    message = "На выбранные даты свободных номеров нет."
                else:
                    total = calculate_total(room["price"], start.isoformat(), end.isoformat())
                    code = make_code()
                    connection = sqlite3.connect(DB_PATH)
                    connection.execute(
                        """INSERT INTO bookings
                        (code, hotel_id, hotel_name, room_type, check_in, check_out,
                        guests, guest_name, email, total)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (code, hotel_id, hotel["name"], room_type, start.isoformat(),
                         end.isoformat(), guests, guest_name, email, total),
                    )
                    connection.commit()
                    connection.close()
                    return redirect(url_for("home", booking=code))
        except:
            message = "Не удалось создать бронирование. Проверьте введённые данные."
    if request.method == "GET":
        try:
            if datetime.date.fromisoformat(check_out) <= datetime.date.fromisoformat(check_in):
                message = "Дата выезда должна быть позже даты заезда."
        except:
            message = "Проверьте даты заезда и выезда."
    result = []
    for hotel in HOTELS:
        if selected_city and hotel["city"] != selected_city:
            continue
        room_list = []
        for room_name, room in hotel["rooms"].items():
            if int(guests) > room["capacity"]:
                continue
            available = available_rooms(hotel["id"], room_name, check_in, check_out)
            if available > 0:
                room_list.append({"name": room_name, "capacity": room["capacity"],
                    "price": room["price"], "available": available})
        if room_list:
            hotel_copy = hotel.copy()
            hotel_copy["room_list"] = room_list
            result.append(hotel_copy)
    return render_template_string(PAGE, booking=None, message=message, success=success,
        cities=sorted(set(h["city"] for h in HOTELS)), hotels=result,
        selected_city=selected_city, check_in=check_in, check_out=check_out, guests=guests)


if __name__ == "__main__":
    setup_database()
    app.run(debug=True, port=5000)
