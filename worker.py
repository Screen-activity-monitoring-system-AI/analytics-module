# worker.py
import json
import time
import redis
from check import check_policy_simple, update_activity_status
from ml_hybrid import hybrid_classifier

# Конфигурация базы данных (MVP — хардкод под docker-compose)
db_config = {
    'dbname': 'postgres',
    'user': 'postgres',
    'password': 'password',
    'host': 'monitoringdb'
}

# Подключаемся к Redis
r = redis.Redis(host='redis', port=6379, db=0)

print("Worker started. Waiting for tasks...")

while True:
    try:
        # Ждем задачу из очереди
        task_data = r.brpop('activity_queue', timeout=30)

        if task_data:
            _, task_json = task_data

            task = json.loads(task_json)


            print(f"Got task: user={task.get('user_id')}, app={task.get('active_app')}")

            # Проверяем политику для активного приложения и URL
            status = check_policy_simple(
                app_name=task.get('active_app'),
                db_config=db_config
            )
            print(f"Статус: {status}")  # Например: "ALLOWED"

            if status != 'unknown':
                # Обновляем статус активности
                update_activity_status(task.get('time'), task.get('employee_id'), status)
            else:
                # ML классификация
                ml_result = hybrid_classifier.classify(
                    app_name=task.get('active_app'),
                    window_title=task.get('window_title', '')
                )

                ml_type = ml_result['activity_type']
                ml_confidence = ml_result['confidence']

                print(f"🤖 ML: {ml_type} (уверенность: {ml_confidence:.2f})")

                if ml_type != 'unknown':
                    # Обновляем статус в БД
                    update_activity_status(
                        task.get('time'),
                        task.get('employee_id'),
                        ml_type
                    )

                else:
                    print("Ни правила, ни ML не определили активность")

    except KeyboardInterrupt:
        print("\n Worker stopped by user")
        break
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(1)  # Пауза при ошибке
