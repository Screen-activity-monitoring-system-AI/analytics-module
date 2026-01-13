import psycopg2


def check_policy_simple(app_name: str, url: str = None, db_config=None) -> str:
    """
    Простейшая проверка правила для MVP
    Возвращает: 'ALLOWED', 'BLOCKED', 'NEUTRAL' или 'unknown'
    """

    # 1. Подключаемся к БД
    conn = psycopg2.connect(
        dbname=db_config['dbname'],
        user=db_config['user'],
        password=db_config['password'],
        host=db_config['host']
    )

    # 2. Проверяем сначала по имени приложения
    cursor = conn.cursor()
    cursor.execute(
        "SELECT status FROM policies WHERE target_name = %s LIMIT 1",
        (app_name,)  # например: "chrome.exe"
    )
    result = cursor.fetchone()

    if result:
        conn.close()
        return result[0]  # 'ALLOWED', 'BLOCKED' или 'NEUTRAL'

    if url:
        domain = url

        cursor.execute(
            "SELECT status FROM policies WHERE target_name = %s LIMIT 1",
            (domain,) 
        )
        result = cursor.fetchone()

        if result:
            conn.close()
            return result[0]

    conn.close()
    return "unknown"  # Правило не найдено


def update_activity_status(time: str, employee_id: str, new_status: str):
    """
    Обновляет classification_status для конкретной активности
    """
    conn = psycopg2.connect(
        dbname='activity_monitoring',
        user='postgres',
        password='123456',
        host='localhost'
    )

    try:
        cursor = conn.cursor()

        # Обновляем одно поле
        cursor.execute("""
            UPDATE activity_logs
            SET classification_status = %s
            WHERE employee_id = %s AND time = %s
        """, (
            new_status,
            employee_id,
            time
            ))

        # Проверяем, обновилась ли хоть одна строка
        if cursor.rowcount > 0:
            print(f"Обновлено {cursor.rowcount} записей")
            conn.commit()
            return True
        else:
            print("⚠️ Запись не найдена")
            return False

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        conn.rollback()  # Откатываем изменения при ошибке
        return False

    finally:
        cursor.close()
        conn.close()
