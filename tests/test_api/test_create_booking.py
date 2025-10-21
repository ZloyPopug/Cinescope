import requests

from conftest import update_booking_data
from constants import BASE_URL


class TestBookings:
    def test_create_booking(self, auth_session, booking_data, update_booking_data, patrial_update_booking_data):
        # Создаём бронирование
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_data)
        assert create_booking.status_code == 200, "Ошибка при создании брони"

        booking_id = create_booking.json().get("bookingid")
        assert booking_id is not None, "Идентификатор брони не найден в ответе"
        assert create_booking.json()["booking"]["firstname"] == booking_data["firstname"], "Заданное имя не совпадает"
        assert create_booking.json()["booking"]["totalprice"] == booking_data["totalprice"], "Заданная стоимость не совпадает"

        # Проверяем, что бронирование можно получить по ID
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 200, "Бронь не найдена"
        assert get_booking.json()["lastname"] == booking_data["lastname"], "Заданная фамилия не совпадает"

        update_booking = auth_session.put(f"{BASE_URL}/booking/{booking_id}", json=update_booking_data)
        assert update_booking.status_code == 200, "Ошибка при обновлении брони"
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 200, "Бронь не найдена"
        assert get_booking.json()["firstname"] != booking_data["firstname"],"Обновленное имя совпадает"
        assert get_booking.json()["lastname"] != booking_data["lastname"], "Обновленная фамилия совпадает"
        assert get_booking.json()["totalprice"] != booking_data["totalprice"], "Обновленная сумма совпадает"

        patrial_update_booking = auth_session.patch(f"{BASE_URL}/booking/{booking_id}", json=patrial_update_booking_data)
        assert patrial_update_booking.status_code == 200, "Ошибка при обновлении брони"
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 200
        assert get_booking.json()["firstname"] != update_booking_data["firstname"], "Обновленное имя совпадает"
        assert get_booking.json()["lastname"] == update_booking_data["lastname"], "Не обновленная фамилия не совпадает"
        assert get_booking.json()["totalprice"] == update_booking_data["totalprice"], "Не Обновленная сумма не совпадает"

        # Удаляем бронирование
        deleted_booking = auth_session.delete(f"{BASE_URL}/booking/{booking_id}")
        assert deleted_booking.status_code == 201, "Бронь не удалилась"

        # Проверяем, что бронирование больше недоступно
        get_booking = auth_session.get(f"{BASE_URL}/booking/{booking_id}")
        assert get_booking.status_code == 404, "Бронь не удалилась"

#1 создать бронирование с неккоректными данными, проверка на 404?
    def test_negative_booking(self, auth_session, booking_data, negative_not_complete_booking, negative_incorrect_parameter_booking, get_all_bookings):
        create_booking_negative_not_complete = auth_session.post(f"{BASE_URL}/booking", json=negative_not_complete_booking)
        assert create_booking_negative_not_complete.status_code == 500
        create_booking_negative_incorrect_parameter = auth_session.post(f"{BASE_URL}/booking", json=negative_incorrect_parameter_booking)
        assert create_booking_negative_incorrect_parameter.status_code == 500
        update_booking_negative_non_existent = auth_session.put(f"{BASE_URL}/booking/{get_all_bookings}", json=booking_data)
        assert update_booking_negative_non_existent.status_code in (404,405)
        create_booking = auth_session.post(f"{BASE_URL}/booking", json=booking_data)
        assert create_booking.status_code == 200, "Ошибка при создании брони"
        booking_id = create_booking.json().get("bookingid")
        update_booking_negative_incorrect_parameter = auth_session.put(f'{BASE_URL}/booking/{booking_id}', json=negative_not_complete_booking)
        assert update_booking_negative_incorrect_parameter.status_code == 400
        patrial_update_booking_negative_non_existent = auth_session.patch(f"{BASE_URL}/booking/{get_all_bookings}", json=booking_data)
        assert patrial_update_booking_negative_non_existent.status_code in (404, 405)
        patrial_update_negative_not_auth = requests.patch(f"{BASE_URL}/booking/{booking_id}", json=negative_incorrect_parameter_booking)
        assert patrial_update_negative_not_auth.status_code == 403
        deleted_booking_not_auth = requests.delete(f"{BASE_URL}/booking/{booking_id}")
        assert deleted_booking_not_auth.status_code == 403
        deleted_booking_non_existent = auth_session.delete(f"{BASE_URL}/booking/{get_all_bookings}")
        assert deleted_booking_non_existent.status_code == 405
