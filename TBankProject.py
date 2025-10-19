import sqlite3
import random
from sqlite3 import IntegrityError


def create_database():
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fio TEXT,
        phone TEXT,
        has_debt BOOLEAN NOT NULL CHECK (has_debt IN (0, 1)),
        debt_amount REAL DEFAULT 0 CHECK (debt_amount >= 0),
        last_login_days INTEGER DEFAULT 999
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        task_id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER,
        fio TEXT,
        phone TEXT,
        debt_amount REAL,
        task_type TEXT,
        status TEXT DEFAULT 'Ожидание'
    )
    """)
    conn.commit()
    conn.close()
    print(" Таблицы clients и tasks созданы/обновлены.")

# Автозаполнение 50 клиентов.
def autofill_clients(force_fill=False):
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    if force_fill:
        cursor.execute("DELETE FROM clients")
        cursor.execute("DELETE FROM tasks")
        conn.commit()
    cursor.execute("SELECT COUNT(*) FROM clients")
    count = cursor.fetchone()[0]
    if count == 0:
        first_names = ["Иван", "Пётр", "Анна", "Алексей", "Мария", "Сергей", "Елена", "Дмитрий", "Ольга", "Никита"]
        last_names = ["Иванов", "Петров", "Сидоров", "Кузнецов", "Смирнова", "Попов", "Лебедев", "Морозова", "Волков", "Зайцева"]
        clients = []
        for i in range(50):
            fio = f"{random.choice(last_names)} {random.choice(first_names)} {random.choice(first_names)}ович" if random.random() > 0.3 else ""
            phone = f"89{random.randint(100000000, 999999999)}" if random.random() > 0.3 else ""
            has_debt = random.choice([0,1])
            debt_amount = round(random.uniform(100,5000),2) if has_debt else 0.0
            last_login_days = random.choice([1,2,999])
            clients.append((fio, phone, has_debt, debt_amount, last_login_days))
        cursor.executemany("""
        INSERT INTO clients (fio, phone, has_debt, debt_amount, last_login_days)
        VALUES (?, ?, ?, ?, ?)
        """, clients)
        conn.commit()
        print(" Автозаполнение базы 50 тестовыми клиентами выполнено.")
    conn.close()

# Панель задач.
def show_tasks_panel():
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT task_id, fio, phone, debt_amount, task_type, status FROM tasks")
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        print(" Нет активных задач для отдела.")
        return
    print("\n ПАНЕЛЬ УПРАВЛЕНИЯ (задачи для отдела):")
    print("-"*80)
    for task_id, fio, phone, debt_amount, task_type, status in rows:
        print(f"{task_id}. {task_type} | {fio if fio else '(ФИО не указано)'} | Телефон: {phone if phone else '(не указан)'} | Долг: {debt_amount} руб. | Статус: {status}")
    print("-"*80)

# Данные клиентов.
def show_all_clients():
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clients")
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        print(" Клиентов в базе пока нет.")
        return
    print("\n Список клиентов:")
    print("-"*80)
    for row in rows:
        id, fio, phone, has_debt, debt_amount, last_login_days = row
        debt_status = "Да" if has_debt else "Нет"
        print(f"{id}. {fio if fio else '(ФИО не указано)'} | {phone if phone else '(Телефон не указан)'} | Долг: {debt_status} ({debt_amount} руб.) | Последний вход: {last_login_days} дн.")
    print("-"*80)

def show_debtors():
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT fio, phone, debt_amount FROM clients WHERE has_debt = 1")
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        print(" Должников нет.")
        return
    print("\n Клиенты с задолженностью:")
    print("-"*50)
    for fio, phone, amount in rows:
        print(f"{fio if fio else '(ФИО не указано)'} | {phone if phone else '(Телефон не указан)'} | сумма долга: {amount} руб.")
    print("-"*50)

def clear_debt():
    try:
        client_id = int(input("Введите ID клиента, который погасил долг: ").strip())
    except ValueError:
        print(" ID должен быть числом.")
        return
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT fio FROM clients WHERE id = ?", (client_id,))
    client = cursor.fetchone()
    if not client:
        print("️ Клиент с таким ID не найден.")
        conn.close()
        return
    cursor.execute("UPDATE clients SET has_debt=0, debt_amount=0 WHERE id=?", (client_id,))
    conn.commit()
    conn.close()
    print(f" Долг клиента '{client[0] if client[0] else '(ФИО не указано)'}' успешно погашен.")

def delete_client():
    try:
        client_id = int(input("Введите ID клиента для удаления: ").strip())
    except ValueError:
        print(" ID должен быть числом.")
        return
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clients WHERE id=?", (client_id,))
    conn.commit()
    conn.close()
    print(f"🗑 Клиент с ID {client_id} удалён.")

def add_client():
    fio = input("Введите ФИО клиента: ").strip()
    phone = input("Введите номер телефона: ").strip()
    has_debt_input = input("Есть ли задолженность? (да/нет): ").strip().lower()
    has_debt = has_debt_input in ("да","yes","y","true","1")
    debt_amount = 0.0
    if has_debt:
        try:
            debt_amount = float(input("Введите сумму долга: ").strip())
        except ValueError:
            print(" Сумма долга должна быть числом.")
            return
    last_login_days = random.choice([1,2,999])
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO clients (fio, phone, has_debt, debt_amount, last_login_days) VALUES (?,?,?,?,?)",
                       (fio, phone, has_debt, debt_amount, last_login_days))
        conn.commit()
        print(f" Клиент {fio if fio else '(ФИО не указано)'} успешно добавлен.")
    except IntegrityError as e:
        print(f" Ошибка добавления: {e}")
    finally:
        conn.close()

#Проверка и уведомление данных.
def check_clients_missing_data():
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id,fio,phone FROM clients WHERE fio='' OR fio IS NULL OR phone='' OR phone IS NULL")
    rows = cursor.fetchall()
    conn.close()
    if not rows:
        print(" Все клиенты имеют заполненные данные.")
        return
    print("\n⚠ Клиенты с отсутствующими данными:")
    print("-"*50)
    for client_id,fio,phone in rows:
        print(f"ID {client_id} | ФИО: {fio if fio else '(не указано)'} | Телефон: {phone if phone else '(не указан)'}")
    print("-"*50)

def send_notifications_missing_data():
    import random
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id,fio,phone,last_login_days FROM clients WHERE fio='' OR fio IS NULL OR phone='' OR phone IS NULL")
    rows = cursor.fetchall()
    if not rows:
        print(" Все клиенты имеют актуальные данные. Уведомлений не требуется.")
        conn.close()
        return
    print("\n Отправка уведомлений клиентам о неполных данных:")
    print("-"*50)
    for client_id,fio,phone,last_login_days in rows:
        notified = False
        if last_login_days==1 and random.choice([True,False]):
            print(f" Push-уведомление клиенту ID {client_id}: «Уважаемый клиент, просим направить актуальные документы.»")
            notified = True
        if not notified and last_login_days==2 and phone and random.choice([True,False]):
            print(f" SMS клиенту ID {client_id}: «Уважаемый клиент, просим направить актуальные документы.»")
            notified = True
        if not notified:
            cursor.execute("INSERT INTO tasks (client_id,fio,phone,debt_amount,task_type) VALUES (?,?,?,?,?)",
                           (client_id,fio,phone,0,"Обновление данных"))
            conn.commit()
            print(f" Не удалось уведомить клиента ID {client_id}. Создана задача для отдела.")
    conn.close()
    show_tasks_panel()

# Оповещение о долге.
def send_debt_notifications():
    import random
    conn = sqlite3.connect("tbank.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id,fio,phone,debt_amount,last_login_days FROM clients WHERE has_debt=1")
    rows = cursor.fetchall()
    if not rows:
        print(" Должников нет. Уведомления не требуется.")
        conn.close()
        return
    print("\n Отправка уведомлений клиентам с задолженностью:")
    print("-"*50)
    for client_id,fio,phone,debt_amount,last_login_days in rows:
        notified=False
        if last_login_days==1:
            if random.choice([True,False]):
                print(f" Push-уведомление клиенту ID {client_id}: «У вас задолженность {debt_amount} руб.»")
                notified=True
            if not notified and phone:
                print(f" SMS клиенту ID {client_id}: «У вас задолженность {debt_amount} руб.»")
                notified=True
        elif last_login_days==2:
            if phone and random.choice([True,False]):
                print(f" SMS клиенту ID {client_id}: «У вас задолженность {debt_amount} руб.»")
                notified=True
            if not notified:
                print(f" Push-уведомление клиенту ID {client_id}: «У вас задолженность {debt_amount} руб.»")
                notified=True
        if not notified:
            cursor.execute("INSERT INTO tasks (client_id,fio,phone,debt_amount,task_type) VALUES (?,?,?,?,?)",
                           (client_id,fio,phone,debt_amount,"Задолженность"))
            conn.commit()
            print(f" Не удалось уведомить клиента ID {client_id}. Создана задача для отдела.")
    conn.close()
    show_tasks_panel()

# Панель управления.
def main_menu():
    create_database()
    autofill_clients(force_fill=True)
    while True:
        print("\nВы в работе!")
        print("1 — Добавить клиента")
        print("2 — Показать всех клиентов")
        print("3 — Показать клиентов с задолженностью")
        print("4 — Долг оплачен")
        print("5 — Удалить клиента")
        print("6 — Проверка клиентов с отсутствующими данными")
        print("7 — Отправка уведомлений клиентам о необходимости обновить данные")
        print("8 — Отправка уведомлений клиентам с задолженностью")
        print("0 — Выход")
        choice = input("Выберите действие: ").strip()
        if choice=="1": add_client()
        elif choice=="2": show_all_clients()
        elif choice=="3": show_debtors()
        elif choice=="4": clear_debt()
        elif choice=="5": delete_client()
        elif choice=="6": check_clients_missing_data()
        elif choice=="7": send_notifications_missing_data()
        elif choice=="8": send_debt_notifications()
        elif choice=="0": break
        else: print(" Неверный ввод. Повторите попытку.")

if __name__=="__main__":
    main_menu()
